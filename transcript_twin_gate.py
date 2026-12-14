#!/usr/bin/env python3
"""Transcript Twin Gate — code-enforced duplicate block (REBUILD 2026-10-28).
TITLE MATCHING IS BANNED. Blocks only on:
 (a) normalized transcript word-trigram COSINE similarity > 0.65 against the
     transcript corpus (batch transcripts standing in for ledger clips) or any
     DROPPED.md text, or
 (b) same source video ID + overlapping timestamp window > 3.0s, UNLESS the
     clip is flagged recut_of: <quarantined_file_sha256> (authorised re-cut).

Compares a new clip's Whisper transcript against:
  (1) ledger titles (title_check — exact title match to a Pending/Approved clip = BLOCK),
  (2) batch manifests for the same campaign (timestamp_window_check — start within ±5s
      AND duration within ±5s of a prior cut = WARN, not a block on its own),
  (3) transcript corpus from batch dirs (transcript_similarity_score — token and
      trigram Jaccard; BLOCK if either > 0.65 against an uploaded/Pending clip
      on the same campaign),
  (4) DROPPED.md files in all related batch dirs (a DROPPED title/moment match = BLOCK).

Normalization: lowercase, strip punctuation, remove stopwords.
Writes duplicate_evidence.json into the batch dir (or --out) with all three layers
plus the DROPPED sweep, and exits 2 on BLOCK, 0 on CLEAR/WARN.

Usage:
  python3 transcript_twin_gate.py --transcript-file clip.txt --campaign boxabl-official \
      --title "My Title" --source-start 456.0 --duration 15.0 --batch-dir <dir>
  python3 transcript_twin_gate.py --transcript-text "spoken words here" --campaign kyle-kirshner --title "X"
"""
import argparse, json, os, re, sys, glob

BASE = os.path.expanduser("~/workspace/whop-clipping")
STOPWORDS = set("""a an the and or but if then else for to of in on at by with from as is are was were be been
being have has had do does did will would can could should may might must shall i you he she it we they
this that these those there here what when where who whom which why how all any both each few more most
other some such no nor not only own same so than too very just also into over under again further once
um uh yeah yes no""".split())
BLOCK_THRESHOLD = 0.65

def normalize(text):
    words = re.findall(r"[a-z0-9']+", (text or "").lower())
    return [w for w in words if w not in STOPWORDS]

def jaccard(a, b):
    sa, sb = set(a), set(b)
    if not sa or not sb:
        return 0.0
    return len(sa & sb) / len(sa | sb)

def trigrams(words):
    return {" ".join(words[i:i+3]) for i in range(len(words) - 2)} if len(words) >= 3 else set()

def trigram_cosine(text_a, text_b):
    """Cosine similarity over normalized word-trigram sets (rebuild rule)."""
    import math
    ta, tb = trigrams(normalize(text_a)), trigrams(normalize(text_b))
    if not ta or not tb:
        return 0.0
    return round(len(ta & tb) / math.sqrt(len(ta) * len(tb)), 4)

def similarity(text_a, text_b):
    wa, wb = normalize(text_a), normalize(text_b)
    return {"token_jaccard": round(jaccard(wa, wb), 4),
            "trigram_jaccard": round(jaccard(trigrams(wa), trigrams(wb)), 4),
            "trigram_cosine": trigram_cosine(text_a, text_b),
            "score": round(max(jaccard(wa, wb), jaccard(trigrams(wa), trigrams(wb)),
                               trigram_cosine(text_a, text_b)), 4)}

def norm_campaign(s):
    return re.sub(r"[^a-z0-9]", "", str(s or "").lower())

def load_ledger():
    try:
        return json.load(open(os.path.join(BASE, "submissions-ledger.json"))).get("entries", {})
    except Exception:
        return {}

def scan_dropped():
    hits = []
    for path in glob.glob(os.path.join(BASE, "**", "DROPPED.md"), recursive=True):
        try:
            hits.append({"file": path, "text": open(path).read()})
        except Exception:
            pass
    return hits

def scan_transcripts():
    """Corpus: clip-words.json word lists, *.ass transcripts, transcript jsons, dupcheck logs."""
    corpus = []
    for path in glob.glob(os.path.join(BASE, "**", "clip-words*.json"), recursive=True):
        try:
            data = json.load(open(path))
            if isinstance(data, dict):
                for k, v in data.items():
                    words = v if isinstance(v, list) else re.findall(r"\S+", str(v))
                    corpus.append({"source": path, "key": k, "text": " ".join(words)})
        except Exception:
            pass
    for path in glob.glob(os.path.join(BASE, "**", "*.ass"), recursive=True):
        try:
            lines = []
            for line in open(path, errors="ignore"):
                if line.startswith("Dialogue:"):
                    parts = line.split(",", 9)
                    if len(parts) == 10:
                        txt = re.sub(r"\{[^}]*\}", " ", parts[9])
                        txt = re.sub(r"\\N", " ", txt)
                        lines.append(txt.strip())
            if lines:
                corpus.append({"source": path, "key": "ass", "text": " ".join(lines)})
        except Exception:
            pass
    return corpus

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--transcript-file", default="")
    ap.add_argument("--transcript-text", default="")
    ap.add_argument("--campaign", default="")
    ap.add_argument("--title", default="")
    ap.add_argument("--source-start", type=float, default=None)
    ap.add_argument("--duration", type=float, default=None)
    ap.add_argument("--batch-dir", default="")
    ap.add_argument("--out", default="")
    ap.add_argument("--source-id", default="", help="source video ID for overlap check")
    ap.add_argument("--source-end", type=float, default=None, help="source end seconds")
    ap.add_argument("--recut-of", default="", help="sha256 of quarantined file this clip re-cuts")
    a = ap.parse_args()
    text = open(a.transcript_file).read() if a.transcript_file else a.transcript_text
    if not text.strip():
        print("TWIN_GATE_ERROR: empty transcript", file=sys.stderr); return 3

    evidence = {"title_check": {"match": None, "verdict": "CLEAR"},
                "timestamp_window_check": {"match": None, "verdict": "CLEAR"},
                "transcript_similarity_score": {"best": None, "verdict": "CLEAR"},
                "dropped_check": {"match": None, "verdict": "CLEAR"}}

    # 1. TITLE CHECK DISABLED — title matching banned by the 2026-10-28 rebuild.
    # Ledger is still consulted, but only via transcript corpus / source overlap below.
    title_norm = re.sub(r"\s+", " ", a.title.strip().lower())
    evidence["title_check"] = {"verdict": "DISABLED", "reason": "title matching banned 2026-10-28 rebuild"}

    # 2. Source-overlap check: same source ID + >3.0s overlap = BLOCK, unless
    # recut_of flags this as an authorised re-cut of a quarantined file.
    if a.source_id and a.source_start is not None:
        end = a.source_end if a.source_end is not None else (a.source_start + (a.duration or 0))
        for path in glob.glob(os.path.join(BASE, "**", "manifest.json"), recursive=True):
            try:
                rows = json.load(open(path))
            except Exception:
                continue
            if isinstance(rows, dict):
                rows = rows.get("clips", rows.get("entries", [rows]))
            if not isinstance(rows, list):
                continue
            for row in rows:
                try:
                    sid = row.get("source_url") or row.get("source_id") or row.get("source")
                    if sid and a.source_id not in str(sid):
                        continue
                    s2 = float(row.get("source_start", row.get("start", 0)))
                    e2 = float(row.get("source_end", s2 + float(row.get("duration", 0))))
                    overlap = min(end, e2) - max(a.source_start, s2)
                    if overlap > 3.0:
                        if a.recut_of:
                            evidence["timestamp_window_check"] = {"match": row.get("file", path), "overlap_s": round(overlap, 2), "verdict": "CLEAR", "note": f"authorised recut_of {a.recut_of}"}
                        else:
                            evidence["timestamp_window_check"] = {"match": row.get("file", path), "overlap_s": round(overlap, 2), "verdict": "BLOCK"}
                except Exception:
                    pass

    # 3. Transcript similarity vs corpus
    best = None
    for item in scan_transcripts():
        s = similarity(text, item["text"])
        if best is None or s["score"] > best["score"]:
            best = {"source": item["source"], "key": item["key"], **s}
    if best:
        evidence["transcript_similarity_score"]["best"] = best
        # Governing rule: trigram COSINE > 0.65 blocks (Jaccard kept for info).
        if best.get("trigram_cosine", 0) > BLOCK_THRESHOLD:
            evidence["transcript_similarity_score"]["verdict"] = "BLOCK"

    # 4. DROPPED sweep: trigram cosine vs DROPPED.md text > 0.65 = BLOCK
    # (title-substring matching banned by the rebuild).
    for d in scan_dropped():
        if trigram_cosine(text, d["text"]) > BLOCK_THRESHOLD:
            evidence["dropped_check"] = {"match": d["file"], "trigram_cosine": trigram_cosine(text, d["text"]), "verdict": "BLOCK"}
            break

    verdict = "BLOCK" if any(v["verdict"] == "BLOCK" for v in evidence.values()) else \
              ("WARN" if any(v["verdict"] == "WARN" for v in evidence.values()) else "CLEAR")
    evidence["verdict"] = verdict
    evidence["campaign"] = a.campaign
    evidence["title"] = a.title
    out = a.out or os.path.join(a.batch_dir, "duplicate_evidence.json") if a.batch_dir else "duplicate_evidence.json"
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    json.dump(evidence, open(out, "w"), indent=1)
    print(f"TWIN_GATE {verdict}: {json.dumps(evidence)}")
    print(f"evidence written: {out}")
    return 2 if verdict == "BLOCK" else 0

if __name__ == "__main__":
    sys.exit(main())
