#!/usr/bin/env python3
"""Patch 2 (2026-10-28 rebuild): twin gate + moment_check title-ban."""
import shutil, sys
from pathlib import Path
BASE = Path.home() / "workspace" / "whop-clipping"

def backup(p):
    b = p.with_name(p.name + ".bak-20261028-rebuild")
    if not b.exists():
        shutil.copy2(p, b)

def replace(p, old, new, must=True):
    t = p.read_text()
    if old not in t:
        if must:
            print(f"FAIL {p.name}: {old[:100]!r}"); sys.exit(1)
        print(f"skip {p.name}: {old[:60]!r}"); return
    p.write_text(t.replace(old, new, 1)); print(f"patched {p.name}")

# ---- transcript_twin_gate.py ----
p = BASE / "transcript_twin_gate.py"; backup(p)
replace(p, '"""Transcript Twin Gate — code-enforced duplicate block (2026-10-28 Retention-First).',
'''"""Transcript Twin Gate — code-enforced duplicate block (REBUILD 2026-10-28).
TITLE MATCHING IS BANNED. Blocks only on:
 (a) normalized transcript word-trigram COSINE similarity > 0.65 against the
     transcript corpus (batch transcripts standing in for ledger clips) or any
     DROPPED.md text, or
 (b) same source video ID + overlapping timestamp window > 3.0s, UNLESS the
     clip is flagged recut_of: <quarantined_file_sha256> (authorised re-cut).''')
replace(p, '''def similarity(text_a, text_b):
    wa, wb = normalize(text_a), normalize(text_b)
    return {"token_jaccard": round(jaccard(wa, wb), 4),
            "trigram_jaccard": round(jaccard(trigrams(wa), trigrams(wb)), 4),
            "score": round(max(jaccard(wa, wb), jaccard(trigrams(wa), trigrams(wb))), 4)}''',
'''def trigram_cosine(text_a, text_b):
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
                               trigram_cosine(text_a, text_b)), 4)}''')
replace(p, '''    ap.add_argument("--batch-dir", default="")
    ap.add_argument("--out", default="")''',
'''    ap.add_argument("--batch-dir", default="")
    ap.add_argument("--out", default="")
    ap.add_argument("--source-id", default="", help="source video ID for overlap check")
    ap.add_argument("--source-end", type=float, default=None, help="source end seconds")
    ap.add_argument("--recut-of", default="", help="sha256 of quarantined file this clip re-cuts")''')
# title check -> disabled
replace(p, '''    # 1. Title check vs ledger (Pending/Approved only count as a block)
    title_norm = re.sub(r"\\s+", " ", a.title.strip().lower())
    for vid, e in load_ledger().items():
        if re.sub(r"\\s+", " ", str(e.get("title") or "").strip().lower()) == title_norm and title_norm:
            if str(e.get("status") or "") in ("Pending", "Approved"):
                evidence["title_check"] = {"match": vid, "status": e.get("status"), "verdict": "BLOCK"}
                break''',
'''    # 1. TITLE CHECK DISABLED — title matching banned by the 2026-10-28 rebuild.
    # Ledger is still consulted, but only via transcript corpus / source overlap below.
    title_norm = re.sub(r"\\s+", " ", a.title.strip().lower())
    evidence["title_check"] = {"verdict": "DISABLED", "reason": "title matching banned 2026-10-28 rebuild"}''')
# timestamp window -> source overlap BLOCK
replace(p, '''    # 2. Timestamp window vs batch manifests (same campaign, ±5s start and duration)
    if a.source_start is not None and a.duration is not None:
        for path in glob.glob(os.path.join(BASE, "**", "manifest.json"), recursive=True):
            try:
                rows = json.load(open(path))
            except Exception:
                continue
            if not isinstance(rows, list):
                continue
            for row in rows:
                try:
                    if abs(float(row.get("start", row.get("source_start", 0))) - a.source_start) <= 5 and \\
                       abs(float(row.get("duration", 0)) - a.duration) <= 5:
                        evidence["timestamp_window_check"] = {"match": row.get("file", path), "verdict": "WARN"}
                except Exception:
                    pass''',
'''    # 2. Source-overlap check: same source ID + >3.0s overlap = BLOCK, unless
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
                    pass''')
# transcript verdict: cosine is the governing score
replace(p, '''    if best:
        evidence["transcript_similarity_score"]["best"] = best
        if best["score"] > BLOCK_THRESHOLD:
            evidence["transcript_similarity_score"]["verdict"] = "BLOCK"''',
'''    if best:
        evidence["transcript_similarity_score"]["best"] = best
        # Governing rule: trigram COSINE > 0.65 blocks (Jaccard kept for info).
        if best.get("trigram_cosine", 0) > BLOCK_THRESHOLD:
            evidence["transcript_similarity_score"]["verdict"] = "BLOCK"''')
# DROPPED sweep: trigram cosine, not title substring
replace(p, '''    # 4. DROPPED sweep (title substring in any DROPPED.md)
    for d in scan_dropped():
        if title_norm and title_norm in d["text"].lower():
            evidence["dropped_check"] = {"match": d["file"], "verdict": "BLOCK"}
            break''',
'''    # 4. DROPPED sweep: trigram cosine vs DROPPED.md text > 0.65 = BLOCK
    # (title-substring matching banned by the rebuild).
    for d in scan_dropped():
        if trigram_cosine(text, d["text"]) > BLOCK_THRESHOLD:
            evidence["dropped_check"] = {"match": d["file"], "trigram_cosine": trigram_cosine(text, d["text"]), "verdict": "BLOCK"}
            break''')
print("TWIN PATCH OK")

# ---- moment_check.py: ban title matching ----
p = BASE / "moment_check.py"; backup(p)
t = p.read_text()
# Replace the matching description and title-based logic conservatively:
# 1. Header: title no longer a match key.
t = t.replace(
    "  QUARANTINE — this moment (same title, or same source start+duration) matches",
    "  QUARANTINE — this moment (same source video ID + overlapping window >3.0s, or\n    trigram-cosine >0.65) matches")
t = t.replace(
    """Matching:
  * title: normalized (lowercase, collapsed whitespace).
  * moment: |start diff| <= 5s AND |duration diff| <= 5s, same campaign family""",
    """Matching (REBUILD 2026-10-28 — title matching BANNED):
  * source overlap: same source video ID + overlap > 3.0s, same campaign family
    (inferred from the batch dir name). A clip flagged recut_of: <quarantined
    sha256> is an authorised re-cut, not a twin.
  * transcript trigram cosine > 0.65 (via transcript_twin_gate.py) is the other
    block signal; moment_check itself reports source-overlap only.""")
p.write_text(t); print("moment_check header patched")
print("PATCH2 DONE")
