#!/home/hatch/workspace/whop-clipping/venv/bin/python
"""
Viral moment scorer (skill #2) — ranks candidate clip windows by viral potential.

Two paths:
  llm      — one OpenAI-compatible chat-completions pass per video (pass 1:
             per-window scoring on five axes + pass 2: completeness/truthfulness
             verification), with mandatory verbatim evidence_quote per pick and
             exact-match verification against the transcript (anti-fake-hook).
  fallback — pure stdlib+numpy, deterministic, zero network (speech density +
             energy delta + question/number bonus + filler/dead-air penalties +
             novelty proxy). Used when no LLM key is configured.

Usage as CLI:
  python3 score_moments.py --src <video> --windows <moments.json>
      --mode {llm,fallback,auto,multimodal,multimodal-lite}
      [--visual-jsonl <scores.jsonl>] [--content-type {talking_head,gameplay,auto}]
      [--fuse] [--out <ranked.json>]

v2 multimodal (WHOP_MOMENTS_V2=1): --mode multimodal adds script-side audio
delivery scoring (L1) + worker/ffmpeg visual scoring (L3/L2) with late
fusion into fused_total (primary rank key); --mode multimodal-lite is
L1+L2 only. --fuse fuses an already-scored ranked.json (cron §5).
WHOP_MOMENTS_V2=0 forces legacy v1 behavior byte-identically.

Usage as library (batch_clip.py plug-in point #1):
  from score_moments import score_windows
  ranked = score_windows(src, windows, mode="auto", outdir=a.out)

Output: ranked JSON list of
  {start, end, scores{}, total, reason, evidence_quote,
   suggested_hook_line, moment_source}

Config comes ONLY from env vars (never committed, never logged):
  WHOP_MOMENTS_LLM_BASE_URL   OpenAI-compatible base URL
  WHOP_MOMENTS_LLM_MODEL      default: Qwen3-8B (7B-class instruct)
  WHOP_MOMENTS_LLM_KEY        absent => silent downgrade to fallback
  WHOP_MOMENTS_LLM_TIMEOUT    seconds per request, default 120
"""
import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
import time
import urllib.error
import urllib.request

# Make sibling factory modules importable regardless of cwd.
_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

import numpy as np
# Reuse: audio_rms + the no_proxy sanitization both live in find_moments
# (importing it runs the sanitization at module level). Do NOT re-implement.
from find_moments import audio_rms


# ---------------------------------------------------------------------------
# config (env only)
# ---------------------------------------------------------------------------
def _llm_config():
    """Read LLM config from env. Returns (base_url, model, key, timeout).
    The key is never logged or written anywhere."""
    base = os.environ.get("WHOP_MOMENTS_LLM_BASE_URL", "").strip()
    model = os.environ.get("WHOP_MOMENTS_LLM_MODEL", "").strip() or "Qwen3-8B"
    key = os.environ.get("WHOP_MOMENTS_LLM_KEY", "").strip()
    try:
        timeout = int(os.environ.get("WHOP_MOMENTS_LLM_TIMEOUT", "120") or 120)
    except ValueError:
        timeout = 120
    return base, model, key, max(timeout, 10)


# ---------------------------------------------------------------------------
# transcription: one faster-whisper pass per source, cached
# ---------------------------------------------------------------------------
def _ensure_av_compat():
    """Same av 19.x compat shim as find_moments.speech_moments: faster-whisper
    1.2.1 passes metadata_errors= to av.open(), which av 19.x rejects."""
    import av as _av
    _orig_open = _av.open

    def _open_compat(file, *a, **k):
        k.pop("metadata_errors", None)
        return _orig_open(file, *a, **k)

    _av.open = _open_compat


def transcribe_full(src, strict=False):
    """One faster-whisper pass over the whole source.
    Returns [{start, end, text, avg_logprob, no_speech_prob}] segments;
    raises on unreadable input.

    Hygiene (M3): segments the decoder itself flags as low-confidence are
    dropped via log_prob_threshold / no_speech_threshold, and a post-hoc
    belt-and-suspenders filter drops any survivors (hallucinated speech
    from game SFX / music). strict=True (gameplay lane) tightens every
    threshold. All thresholds are env-tunable; defaults reproduce the
    historical (v2) behavior byte-for-byte when strict=False.
    """
    _ensure_av_compat()
    from faster_whisper import WhisperModel
    model = WhisperModel("tiny", device="cpu", compute_type="int8")
    vad_params = {
        "threshold": _env_float("WHOP_MOMENTS_VAD_THRESHOLD", 0.5),
        "min_speech_duration_ms": _env_int(
            "WHOP_MOMENTS_VAD_MIN_SPEECH_MS", 0),
        "max_speech_duration_s": float("inf"),
        "min_silence_duration_ms": _env_int(
            "WHOP_MOMENTS_VAD_MIN_SILENCE_MS", 2000),
        "speech_pad_ms": _env_int("WHOP_MOMENTS_VAD_SPEECH_PAD_MS", 400),
    }
    if strict:
        log_prob_thr = _env_float("WHOP_MOMENTS_STRICT_LOG_PROB", -0.8)
        no_speech_thr = _env_float("WHOP_MOMENTS_STRICT_NO_SPEECH", 0.5)
        hal_sil = _env_float("WHOP_MOMENTS_STRICT_HAL_SILENCE", 2.0)
    else:
        log_prob_thr = _env_float("WHOP_MOMENTS_LOG_PROB_THRESHOLD", -1.0)
        no_speech_thr = _env_float("WHOP_MOMENTS_NO_SPEECH_THRESHOLD", 0.6)
        hal_sil = None
        hse = os.environ.get("WHOP_MOMENTS_HAL_SILENCE")
        if hse not in (None, ""):
            try:
                hal_sil = float(hse)
            except (TypeError, ValueError):
                hal_sil = None
    segs, _info = model.transcribe(
        src, vad_filter=True, vad_parameters=vad_params,
        log_prob_threshold=log_prob_thr,
        no_speech_threshold=no_speech_thr,
        hallucination_silence_threshold=hal_sil)
    out = []
    for s in segs:
        t = s.text.strip()
        if not t:
            continue
        try:
            lp = float(getattr(s, "avg_logprob", 0.0) or 0.0)
        except (TypeError, ValueError):
            lp = 0.0
        try:
            nsp = float(getattr(s, "no_speech_prob", 0.0) or 0.0)
        except (TypeError, ValueError):
            nsp = 0.0
        if lp < log_prob_thr or nsp > no_speech_thr:
            continue  # hallucinated speech from SFX/music
        out.append({"start": float(s.start), "end": float(s.end), "text": t,
                    "avg_logprob": round(lp, 3),
                    "no_speech_prob": round(nsp, 3)})
    return out


def _cache_path(src, outdir=None, strict=False):
    """Cache file keyed on source size+mtime (+ strict flag; strict mode
    transcribes with tighter hygiene thresholds, so it must not share a
    cache with the default pass)."""
    st = os.stat(src)
    h = hashlib.md5(
        f"{st.st_size}:{st.st_mtime}:strict={int(bool(strict))}"
        .encode()).hexdigest()[:12]
    d = outdir or "/tmp"
    os.makedirs(d, exist_ok=True)
    return os.path.join(d, f"transcript-cache-{h}.json")


def load_or_transcribe(src, outdir=None, cache_path=None, strict=False):
    """Return (segments, cache_path). None segments => source untranscribable.
    Old caches (no avg_logprob/no_speech_prob fields) still load; missing
    confidence fields are treated as confident (backward compatible)."""
    cp = cache_path or _cache_path(src, outdir, strict=strict)
    if os.path.exists(cp):
        try:
            with open(cp, encoding="utf-8") as f:
                segs = json.load(f)
            if isinstance(segs, list):
                return segs, cp
        except Exception:
            pass  # corrupt cache -> re-transcribe below
    try:
        segs = transcribe_full(src, strict=strict)
    except Exception as e:
        print(f"[score_moments] transcription failed for {src}: {e}",
              file=sys.stderr)
        return None, cp
    try:  # cache write is best-effort; scoring must not depend on it
        with open(cp, "w", encoding="utf-8") as f:
            json.dump(segs, f)
    except Exception:
        pass
    return segs, cp


def window_transcript(segs, start, end):
    """Slice full window transcript from cached segments.

    Fallback per plan: include whole overlapping segments (whisper-tiny has no
    word timestamps unless word_timestamps=True, which we skip for speed).
    Returns (text, aligned_start, aligned_end) where the bounds are snapped to
    whisper segment boundaries (hard sentence-boundary gate from SOTA).
    """
    parts, bstart, bend = [], None, None
    for s in segs:
        if s["end"] < start or s["start"] > end:
            continue
        parts.append(s["text"])
        bstart = s["start"] if bstart is None else min(bstart, s["start"])
        bend = s["end"] if bend is None else max(bend, s["end"])
    if not parts:
        return "", start, end
    return " ".join(parts), bstart, bend


# ---------------------------------------------------------------------------
# LLM path
# ---------------------------------------------------------------------------
_WEIGHTS = {"hook": 0.25, "containment": 0.20, "novelty": 0.20,
            "payoff": 0.20, "share": 0.15}

_STOPWORDS = frozenset(
    "a an the and or but if then of to in on for with as at by from is are was "
    "were be been it its this that these those you your we our they them he she "
    "his her my me do does did not no yes so just like than too very can will "
    "would should could what when where who how why i".split())

_PASS1_SYSTEM = """You are a viral short-form clip scout. You rank candidate video moments
for YouTube Shorts / IG Reels / TikTok repurposing. Return JSON ONLY — no prose.

PLATFORM REALITY (Oct 2026): hooks decide survival (~80% 3s-retention cutline; the
hook must land in the first 2s). IG sends are worth 3-5x likes for non-follower reach.
Shorts are 15-55s, 1080x1920, under 60s.

Score EACH candidate 0-10 on five axes:
1. HOOK (0.25): does the first 1-2s of transcript deliver a value promise? Curiosity gap,
   bold claim, number+benefit, "stop doing X", contradiction. Penalize greetings, intros,
   filler setup. 0 = pure greeting, 10 = unignorable claim.
2. SELF-CONTAINMENT (0.20): full hook->build->payoff arc inside the window. No mid-thought
   cut, no "remember last time" dependency. 0 = trails off mid-sentence, 10 = complete
   mini-story.
3. SURPRISE/NOVELTY (0.20): counter-intuitive claim, surprising fact, "I didn't know
   that" moment. 0 = common knowledge, 10 = genuinely surprising.
4. EMOTIONAL PAYOFF (0.20): detectable spike — shock, laughter, disbelief, awe.
   0 = flat delivery, 10 = peak reaction.
5. SHAREABILITY (0.15): would a stranger DM this to a friend? Hot take, relatable truth,
   surprising fact, funny moment. 0 = nobody shares this, 10 = send-worthy.

total = round(0.25*hook + 0.20*containment + 0.20*novelty + 0.20*payoff + 0.15*share, 2)

RULES:
- Never invent facts. Every pick MUST include "evidence_quote": a VERBATIM substring copied
  exactly from that window's transcript. Quote, don't paraphrase.
- "suggested_hook_line": a fresh hook in DIFFERENT words from any spoken line, <=10 words,
  that truthfully describes the moment. Its core claim words must appear in the transcript.
- Window boundaries must sit on sentence boundaries; keep them 15-55s.
- You may OMIT worthless candidates. Rank by total descending.

JSON schema (exact):
{"windows": [{"id": <candidate id>, "start": <float>, "end": <float>,
"scores": {"hook": <0-10>, "containment": <0-10>, "novelty": <0-10>,
"payoff": <0-10>, "share": <0-10>}, "total": <float>,
"reason": "<one-sentence editorial justification>",
"evidence_quote": "<verbatim transcript excerpt>",
"suggested_hook_line": "<=10 words, different words from any spoken line>"}]}"""

_PASS2_SYSTEM = """You are a truthfulness verifier for short-form clips. For each pick you get
{id, start, end, transcript, evidence_quote, suggested_hook_line}. The transcript is the
verbatim speech in the window. Answer three yes/no gates per pick. Return JSON ONLY.

1. COMPLETENESS: does the window END on a completed thought (not trail off mid-sentence
   or mid-setup)? If false, set adjusted_end to the timestamp (seconds) of the next
   sentence boundary inside the transcript, else null.
2. TRUTHFULNESS: does suggested_hook_line describe what actually happens in the
   transcript? Clickbait that mismatches the footage fails.
3. SELF-CONTAINMENT: is the moment understandable without the rest of the video?

JSON schema (exact):
{"picks": [{"id": <id>, "complete": true|false, "truthful": true|false,
"self_contained": true|false, "adjusted_end": <float|null>}]}"""


def _chat(base, model, key, timeout, system, user, max_tokens=4096):
    """One OpenAI-compatible chat-completions call with 3 attempts,
    exponential backoff 2s->4s->8s on 429/5xx only. Returns content str or None."""
    url = base.rstrip("/") + "/chat/completions"
    body = json.dumps({
        "model": model,
        "messages": [{"role": "system", "content": system},
                     {"role": "user", "content": user}],
        "temperature": 0.2,
        "max_tokens": max_tokens,
        "response_format": {"type": "json_object"},
    }).encode("utf-8")
    last_err = "unknown"
    for attempt in range(3):
        try:
            req = urllib.request.Request(
                url, data=body,
                headers={"Content-Type": "application/json",
                         "Authorization": f"Bearer {key}"})
            with urllib.request.urlopen(req, timeout=timeout) as r:
                payload = json.load(r)
            return payload["choices"][0]["message"]["content"]
        except urllib.error.HTTPError as e:
            last_err = f"HTTP {e.code}"
            if e.code in (429, 500, 502, 503, 504) and attempt < 2:
                time.sleep(2 ** (attempt + 1))
                continue
            print(f"[score_moments] LLM pass failed: HTTP {e.code} "
                  f"(no retry)" if e.code not in (429, 500, 502, 503, 504)
                  else f"[score_moments] LLM pass failed after retries: {last_err}",
                  file=sys.stderr)
            return None
        except (urllib.error.URLError, TimeoutError, OSError) as e:
            last_err = str(e)
            print(f"[score_moments] LLM request error: {e} (no retry — "
                  f"falling back)", file=sys.stderr)
            return None
        except Exception as e:  # malformed response etc.
            last_err = str(e)
            print(f"[score_moments] LLM response error: {e}", file=sys.stderr)
            return None
    print(f"[score_moments] LLM pass failed after retries: {last_err}",
          file=sys.stderr)
    return None


def _pass1(windows_t, base, model, key, timeout):
    """windows_t: list of {id, start, end, text}. Returns raw parsed picks."""
    lines = []
    for w in windows_t:
        dur = w["end"] - w["start"]
        lines.append(f"[id={w['id']}] {w['start']:.1f}s -> {w['end']:.1f}s "
                     f"({dur:.1f}s):\n{w['text']}")
    user = ("Score and rank these candidate moments. Return JSON only.\n\n"
            "CANDIDATES:\n" + "\n\n".join(lines))
    content = _chat(base, model, key, timeout, _PASS1_SYSTEM, user)
    if not content:
        return None
    try:
        data = json.loads(content)
        picks = data.get("windows", [])
        return picks if isinstance(picks, list) else None
    except Exception as e:
        print(f"[score_moments] pass-1 JSON parse failed: {e}", file=sys.stderr)
        return None


def _pass2(picks_t, base, model, key, timeout):
    """picks_t: list of {id, start, end, text, evidence_quote, suggested_hook_line}.
    Returns dict id -> verdict or None on failure."""
    lines = []
    for p in picks_t:
        lines.append(
            f"[id={p['id']}] {p['start']:.1f}s -> {p['end']:.1f}s\n"
            f"transcript: {p['text']}\nevidence_quote: {p['evidence_quote']}\n"
            f"suggested_hook_line: {p['suggested_hook_line']}")
    user = ("Verify these picks. Return JSON only.\n\nPICKS:\n"
            + "\n\n".join(lines))
    content = _chat(base, model, key, timeout, _PASS2_SYSTEM, user,
                    max_tokens=2048)
    if not content:
        return None
    try:
        data = json.loads(content)
        verdicts = data.get("picks", [])
        return {v["id"]: v for v in verdicts
                if isinstance(v, dict) and "id" in v}
    except Exception as e:
        print(f"[score_moments] pass-2 JSON parse failed: {e}", file=sys.stderr)
        return None


def _claim_words_ok(hook, transcript, need_frac=0.6):
    """The hook's core claim words (non-stopwords, len>2) must mostly appear
    verbatim in the transcript — the code-side exact-match claim check."""
    if not hook:
        return True
    claim = [w.strip(".,!?;:\"'()").lower() for w in hook.split()]
    claim = [w for w in claim if len(w) > 2 and w not in _STOPWORDS]
    if not claim:
        return True
    t = transcript.lower()
    hits = sum(1 for w in claim if w in t)
    return hits / len(claim) >= need_frac


def _overlap_frac(a_start, a_end, b_start, b_end):
    inter = max(0.0, min(a_end, b_end) - max(a_start, b_start))
    shorter = min(a_end - a_start, b_end - b_start)
    return inter / shorter if shorter > 0 else 0.0


def _llm_score(windows_t, segs, base, model, key, timeout):
    """Full LLM pipeline: pass 1 -> evidence exact-match -> pass 2 -> dedupe.
    windows_t: [{id, start, end, text}] with sentence-aligned bounds.
    segs: full cached transcript segments (for boundary snapping).
    Returns ranked picks or None (None => caller falls back to rules scorer)."""
    raw = _pass1(windows_t, base, model, key, timeout)
    if raw is None:
        return None
    by_id = {w["id"]: w for w in windows_t}
    verified = []
    for p in raw:
        try:
            wid = p.get("id")
            w = by_id.get(wid)
            if w is None:
                print(f"[score_moments] pass-1 pick id={wid} not in "
                      f"candidates — rejected", file=sys.stderr)
                continue
            quote = (p.get("evidence_quote") or "").strip()
            # Anti-fake-hook: exact substring match against the window transcript
            if not quote or quote not in w["text"]:
                print(f"[score_moments] pass-1 pick id={wid}: evidence_quote "
                      f"not verbatim in transcript — rejected", file=sys.stderr)
                continue
            scores = p.get("scores") or {}
            sc = {k: max(0.0, min(10.0, float(scores.get(k, 0))))
                  for k in ("hook", "containment", "novelty", "payoff", "share")}
            total = round(sum(sc[k] * _WEIGHTS[k] for k in sc), 2)
            hook_line = (p.get("suggested_hook_line") or "").strip() or None
            if hook_line and not _claim_words_ok(hook_line, w["text"]):
                print(f"[score_moments] pass-1 pick id={wid}: hook claim not "
                      f"supported by transcript — hook dropped", file=sys.stderr)
                hook_line = None
            # Sentence-align any LLM-adjusted boundaries to whisper segments
            # (hard gate from SOTA: never cut mid-thought).
            st = float(p.get("start", w["start"]))
            en = float(p.get("end", w["end"]))
            if en > st:
                _, st, en = window_transcript(segs, st, en)
            if en <= st:
                st, en = w["start"], w["end"]
            verified.append({
                "id": wid, "start": st, "end": en,
                "scores": sc, "total": total,
                "reason": str(p.get("reason", ""))[:300],
                "evidence_quote": quote,
                "suggested_hook_line": hook_line,
                "moment_source": "llm",
            })
        except Exception as e:
            print(f"[score_moments] pass-1 pick skipped ({e})", file=sys.stderr)
            continue
    if not verified:
        print("[score_moments] pass-1 produced no verifiable picks",
              file=sys.stderr)
        return None
    # Pass 2 — completeness / truthfulness / self-containment
    picks_t = [{"id": v["id"], "start": v["start"], "end": v["end"],
                "text": by_id[v["id"]]["text"],
                "evidence_quote": v["evidence_quote"],
                "suggested_hook_line": v["suggested_hook_line"] or ""}
               for v in verified]
    verdicts = _pass2(picks_t, base, model, key, timeout)
    final = []
    for v in verified:
        if verdicts is None:
            break  # pass-2 failed outright -> whole LLM path fails
        vd = verdicts.get(v["id"])
        if vd is None:
            print(f"[score_moments] pass-2: no verdict for id={v['id']} — "
                  f"rejected", file=sys.stderr)
            continue
        if not vd.get("truthful", False):
            # Hook rejected, window may still survive without the hook line
            v["suggested_hook_line"] = None
        if not vd.get("self_contained", False):
            print(f"[score_moments] pass-2: id={v['id']} not self-contained — "
                  f"rejected", file=sys.stderr)
            continue
        if not vd.get("complete", False):
            adj = vd.get("adjusted_end")
            if adj and float(adj) > v["end"]:
                # Extend to the next whisper sentence boundary.
                _, _, adj2 = window_transcript(segs, v["start"], float(adj))
                v["end"] = adj2 if adj2 > v["end"] else float(adj)
            else:
                print(f"[score_moments] pass-2: id={v['id']} incomplete, no "
                      f"adjustment — rejected", file=sys.stderr)
                continue
        final.append(v)
    if verdicts is None or not final:
        print("[score_moments] pass-2 produced no surviving picks",
              file=sys.stderr)
        return None
    # Dedupe by retained footage: overlap >50% of shorter window -> keep higher total
    final.sort(key=lambda v: (-v["total"], v["start"]))
    kept = []
    for v in final:
        if any(_overlap_frac(v["start"], v["end"], k["start"], k["end"]) > 0.5
               for k in kept):
            continue
        kept.append(v)
    return kept


# ---------------------------------------------------------------------------
# rules fallback (zero network, deterministic)
# ---------------------------------------------------------------------------
_TRIGGER_RE = re.compile(
    r"\b(never|secret|stop|nobody|always|wrong|free|million|billion|mistake|"
    r"rich|broke|scam|truth|lies?|shocking|crazy|insane|impossible|warning)\b",
    re.IGNORECASE)
_FILLER_RES = [
    re.compile(r"\b(um+|uh+|hmm+|er+|ah+)\b", re.IGNORECASE),
    re.compile(r"\byou know\b", re.IGNORECASE),
    re.compile(r"\bso basically\b", re.IGNORECASE),
    re.compile(r"\bbasically\b", re.IGNORECASE),
    re.compile(r"\blike\b", re.IGNORECASE),
]
_SENT_END_RE = re.compile(r"[^.!?]*[.!?]")


def _first_sentence(text):
    """First complete sentence; fallback to a 140-char head if none ends."""
    m = _SENT_END_RE.search(text.strip())
    if m:
        return m.group(0).strip()
    return text.strip()[:140]


def _fallback_score(windows_t, segs, src):
    """Pure local scoring. Deterministic: seeded, no wall-clock, stable sorts."""
    np.random.seed(42)
    # per-video word rarity for the novelty proxy
    vocab = {}
    for s in segs:
        for w in re.findall(r"[a-z']+", s["text"].lower()):
            vocab[w] = vocab.get(w, 0) + 1
    # novelty proxy: fraction of words rarer than the video median.
    # Rarity = 1/freq; singletons (the bulk of a small video's vocabulary)
    # sit AT the median, so >= keeps them: windows dominated by repeated
    # filler words ("the", "you know") score low, rare-vocabulary windows high.
    if vocab:
        inv = sorted(1.0 / f for f in vocab.values())
        med_rarity = inv[len(inv) // 2]
    else:
        med_rarity = float("inf")
    # audio RMS for the energy-delta signal (reuses find_moments.audio_rms)
    try:
        rms = np.asarray(audio_rms(src), dtype=float)
        vid_mean = float(rms.mean()) if rms.size else 0.0
        vid_std = float(rms.std()) if rms.size else 0.0
    except Exception:
        rms, vid_mean, vid_std = np.array([]), 0.0, 0.0

    scored = []
    for w in windows_t:
        text = w["text"]
        dur = max(w["end"] - w["start"], 0.5)
        words = re.findall(r"[a-z']+", text.lower())
        n_words = len(words)
        # speech density, normalized 0-10 by per-video max (two-pass below)
        density = n_words / dur
        # energy delta: window mean RMS vs video mean, in std units, clip 0-10
        energy10 = 0.0
        if rms.size and vid_std > 1e-9:
            i0 = max(0, int(w["start"] / 0.5))
            i1 = max(i0 + 1, int(w["end"] / 0.5))
            wmean = float(rms[i0:i1].mean()) if i1 <= rms.size else vid_mean
            energy10 = float(np.clip((wmean - vid_mean) / vid_std, 0.0, 10.0))
        # question / number / bold-word bonus, capped +3
        q = text.count("?")
        nums = len(re.findall(r"\d+", text))
        trig = len(_TRIGGER_RE.findall(text))
        bonus = min(3, q + nums + trig)
        # filler penalty magnitude, capped 3
        filler = 0.0
        for frx in _FILLER_RES:
            filler += len(frx.findall(text))
        filler_pen = min(3.0, 0.5 * filler)
        # dead-air penalty: first speech >1.5s after window start
        dead_air = 0.0
        first_speech = None
        for s in segs:
            if s["end"] >= w["start"] and s["start"] <= w["end"]:
                first_speech = s["start"]
                break
        if first_speech is not None and first_speech - w["start"] > 1.5:
            dead_air = 2.0
        # novelty proxy: fraction of words rarer than the video median
        novelty10 = 0.0
        if n_words and vocab:
            rare = sum(1 for x in words
                       if (1.0 / vocab.get(x, 1)) >= med_rarity)
            novelty10 = 10.0 * rare / n_words
        scored.append({
            "w": w, "density": density, "energy10": energy10,
            "bonus": float(bonus), "filler_pen": filler_pen,
            "dead_air": dead_air, "novelty10": novelty10,
        })
    max_density = max((s["density"] for s in scored), default=0.0)
    picks = []
    for s in scored:
        w = s["w"]
        density10 = 10.0 * s["density"] / max_density if max_density > 0 else 0.0
        total = (0.3 * density10 + 0.3 * s["energy10"] + 0.15 * s["bonus"]
                 + 0.15 * s["novelty10"] + 0.1 * (10.0 - s["filler_pen"])
                 - s["dead_air"])
        total = round(float(np.clip(total, 0.0, 10.0)), 2)
        quote = _first_sentence(w["text"])
        reason = (
            f"density {s['density']:.1f} w/s ({density10:.1f}/10), "
            f"energy +{s['energy10']:.1f}/10, "
            f"{int(s['bonus'])} question/number/trigger hit(s), "
            f"novelty {s['novelty10']:.1f}/10"
            + (", filler-heavy" if s["filler_pen"] >= 1.5 else "")
            + (", leading dead air" if s["dead_air"] else "")
            + (", no speech detected" if not w["text"] else "")
            + ".")
        picks.append({
            # Unrounded: boundaries are snapped to whisper segment bounds
            # (sentence-alignment gate); rounding would nudge them off.
            "start": w["start"], "end": w["end"],
            "scores": {
                "density": round(density10, 2),
                "energy_delta": round(s["energy10"], 2),
                "question_bonus": round(s["bonus"], 2),
                "novelty": round(s["novelty10"], 2),
                "clarity": round(10.0 - s["filler_pen"], 2),
            },
            "total": total,
            "reason": reason,
            "evidence_quote": quote,
            "suggested_hook_line": None,  # pool only on the fallback path
            "moment_source": "fallback",
        })
    # Ranked, stable and deterministic (totals pre-rounded).
    picks.sort(key=lambda p: (-p["total"], p["start"]))
    return picks


def _detector_order(windows):
    """Last-resort degradation: original order, no scores (plan: total null)."""
    out = []
    for w in windows:
        out.append({
            "start": w.get("start"), "end": w.get("end"),
            "scores": {}, "total": None,
            "reason": "scorer degraded — detector order preserved",
            "evidence_quote": "", "suggested_hook_line": None,
            "moment_source": "detector",
        })
    return out


# ---------------------------------------------------------------------------
# v2 multimodal (visual + audio) — gated by WHOP_MOMENTS_V2=1
# ---------------------------------------------------------------------------
# Late-fusion upgrade over the v1 transcript scorer. Three independent
# 0-100 scores (transcript x10, visual, audio) are fused with tunable
# policy weights + an audiovisual-congruence bonus.
#
# Fusion weights are TUNABLE POLICY, not a predictor (research finding:
# treat every fused rank as a ranking heuristic until the retention
# backtest lands — never present fused_total as a view prediction).
# Every threshold below is read from env with the research value as
# default; nothing is hardcoded. No secrets: all new vars are plain
# numbers/flags — the key rules from v1 apply (never logged, never
# written to disk).
#
# Fallback ladder (auto-degradation, never crash):
#   L0  v1 transcript-only            (WHOP_MOMENTS_V2=0, or forced)
#   L1  + script audio heuristics     (no key needed)
#   L2  + script visual heuristics    (ffmpeg only: no cv2/OCR/faces)
#   L3  + worker-agent vision         (visual JSONL from frame reads)
#   L4  vision-LLM API                (spec'd only: WHOP_MOMENTS_VISION_*,
#                                      NOT implemented)
#
# Axis-nulling rule: criteria with no script-side proxy (V1 face, V2
# emotion, V5 hook text) are recorded as null and EXCLUDED from the
# visual mean — never zeroed. A5 (crowd energy) is null outside the
# gameplay lane and excluded from the audio mean.
#
# New env vars (WHOP_MOMENTS_* convention kept):
#   WHOP_MOMENTS_V2=0                  master flag (1 = enable v2)
#   WHOP_MOMENTS_CONTENT_TYPE=auto     talking_head | gameplay | auto
#   WHOP_MOMENTS_W_TALKING="0.45,0.30,0.25"   w_t,w_v,w_a talking-head
#   WHOP_MOMENTS_W_GAMEPLAY="0.35,0.35,0.30"  w_t,w_v,w_a gameplay
#   WHOP_MOMENTS_VIS_WEIGHTS="1,1,1,1,1,1,1"  V1..V7 per-axis weights
#   WHOP_MOMENTS_CONGRUENCE=1          1 = congruence bonus on, 0 = off
#   WHOP_MOMENTS_FRAMES_PER_WINDOW=4   frames extracted per window (L3)
#   WHOP_MOMENTS_VISION_MAX_WINDOWS=20 worker-vision cap per video
#   Thresholds (research defaults): WHOP_MOMENTS_SCENE_CUT=0.4,
#   WHOP_MOMENTS_CUT_LO=2.5, WHOP_MOMENTS_CUT_HI=5.0,
#   WHOP_MOMENTS_CUT_ZERO=10.0, WHOP_MOMENTS_PAUSE_MIN=0.4,
#   WHOP_MOMENTS_PAUSE_MAX=1.0, WHOP_MOMENTS_DEAD_AIR=2.0,
#   WHOP_MOMENTS_WPS_MIN=4.0, WHOP_MOMENTS_WPS_MAX=5.0,
#   WHOP_MOMENTS_SPIKE_SIGMA=3.0, WHOP_MOMENTS_A6_WINDOW=1.5,
#   WHOP_MOMENTS_LUM_MIN=0.25, WHOP_MOMENTS_LUM_MAX=0.85,
#   WHOP_MOMENTS_FLAT_PCT=25.0, WHOP_MOMENTS_FLAT_CAP=3.0,
#   WHOP_MOMENTS_PCT_LO=10.0, WHOP_MOMENTS_PCT_HI=90.0.

CT_TALKING_HEAD = "talking_head"
CT_GAMEPLAY = "gameplay"
_MULTIMODAL_MODES = ("multimodal", "multimodal-lite")

# Research fusion weights (w_t, w_v, w_a) — defaults; env-overridable.
_V2_W_TALKING_DEFAULT = (0.45, 0.30, 0.25)
_V2_W_GAMEPLAY_DEFAULT = (0.35, 0.35, 0.30)

_V2_VIS_AXES = ("V1", "V2", "V3", "V4", "V5", "V6", "V7")
_V2_AUDIO_AXES = ("A1", "A2", "A3", "A4", "A5", "A6")

# Whole-video RMS contours, memoized per process (pure function of the
# source file; deterministic).
_RMS_CACHE = {}


def _env_float(name, default):
    try:
        return float(os.environ.get(name, default))
    except (TypeError, ValueError):
        return float(default)


def _env_int(name, default):
    try:
        return int(float(os.environ.get(name, default)))
    except (TypeError, ValueError):
        return int(default)


def _env_str(name, default):
    v = os.environ.get(name, "")
    return v.strip() or default


def _v2_enabled():
    return _env_str("WHOP_MOMENTS_V2", "0") == "1"


def _parse_weights(s, default):
    """Parse 'a,b,c' triple; fall back to default on any problem."""
    try:
        parts = [float(x) for x in s.split(",")]
        if len(parts) == 3 and all(p >= 0 for p in parts) and sum(parts) > 0:
            return tuple(parts)
    except (TypeError, ValueError, AttributeError):
        pass
    return default


def _fusion_weights(content_type):
    """(w_t, w_v, w_a) for the content type; env-overridable policy."""
    if content_type == CT_GAMEPLAY:
        return _parse_weights(_env_str("WHOP_MOMENTS_W_GAMEPLAY", ""),
                              _V2_W_GAMEPLAY_DEFAULT)
    return _parse_weights(_env_str("WHOP_MOMENTS_W_TALKING", ""),
                          _V2_W_TALKING_DEFAULT)


def _vis_axis_weights():
    """Per-axis V1..V7 weights, normalized to sum 1 (default equal)."""
    raw = _env_str("WHOP_MOMENTS_VIS_WEIGHTS", "1,1,1,1,1,1,1")
    try:
        parts = [float(x) for x in raw.split(",")]
        if len(parts) == 7 and all(p >= 0 for p in parts) \
                and sum(parts) > 0:
            tot = sum(parts)
            return {ax: p / tot for ax, p in zip(_V2_VIS_AXES, parts)}
    except (TypeError, ValueError, AttributeError):
        pass
    return {ax: 1.0 / 7 for ax in _V2_VIS_AXES}


def _weighted_axis_mean(scored):
    """Weighted mean of {axis: value} over the scored (non-null) axes only;
    weights renormalized over the scored subset. Returns 0-100 or None."""
    w = _vis_axis_weights()
    items = [(w.get(ax, 0.0), v) for ax, v in scored.items() if v is not None]
    if not items:
        return None
    wsum = sum(x[0] for x in items)
    if wsum <= 0:
        return round(10.0 * sum(x[1] for x in items) / len(items), 2)
    return round(10.0 * sum(x[0] * x[1] for x in items) / wsum, 2)


def _resolve_content_type(ct):
    """talking_head | gameplay. 'auto' -> env -> default talking_head."""
    c = (ct or "auto").strip().lower()
    if c in (CT_TALKING_HEAD, CT_GAMEPLAY):
        return c
    e = _env_str("WHOP_MOMENTS_CONTENT_TYPE", "auto").lower()
    if e in (CT_TALKING_HEAD, CT_GAMEPLAY):
        return e
    return CT_TALKING_HEAD  # plan default


def _win_key(start, end):
    return (round(float(start), 2), round(float(end), 2))


# ---------------------------------------------------------------------------
# v2: frame extraction (L3 worker-vision input)
# ---------------------------------------------------------------------------
def extract_window_frames(src, start, end, outdir, n=5):
    """Extract n JPEG frames spread across [start, end] (start/middle/end).

    Fractions 0.02..0.92 of the window duration (plan cron procedure).
    Deterministic naming: <outdir>/vis/w_<startms>_<endms>_<i>.jpg.
    Returns absolute paths of frames actually written (may be fewer than
    n on ffmpeg failure). n=None -> WHOP_MOMENTS_FRAMES_PER_WINDOW.
    Never raises.
    """
    try:
        if n is None:
            n = _env_int("WHOP_MOMENTS_FRAMES_PER_WINDOW", 5)
        visdir = os.path.join(outdir, "vis")
        os.makedirs(visdir, exist_ok=True)
        dur = max(float(end) - float(start), 0.1)
        n = max(1, int(n))
        fracs = [0.5] if n == 1 else \
            [0.02 + 0.90 * i / (n - 1) for i in range(n)]
        tag = (f"{int(round(float(start) * 1000)):08d}_"
               f"{int(round(float(end) * 1000)):08d}")
        paths = []
        for i, fr in enumerate(fracs):
            t = float(start) + dur * fr
            out = os.path.abspath(os.path.join(visdir, f"w_{tag}_{i}.jpg"))
            cmd = ["ffmpeg", "-y", "-v", "error", "-ss", f"{t:.3f}",
                   "-i", src, "-vframes", "1", "-q:v", "2", out]
            try:
                subprocess.run(cmd, capture_output=True, timeout=60)
                if os.path.isfile(out) and os.path.getsize(out) > 0:
                    paths.append(out)
            except Exception:
                continue
        return paths
    except Exception:
        return []


# ---------------------------------------------------------------------------
# v2: script-side ffmpeg probes (L2 visual + A6 audio)
# ---------------------------------------------------------------------------
def _scene_cuts(src, start, end, pad=0.0):
    """Scene-cut timestamps in [start-pad, end+pad] via ffmpeg select filter.
    Sorted absolute timestamps; [] on any failure. Deterministic."""
    thr = _env_float("WHOP_MOMENTS_SCENE_CUT", 0.4)
    s = max(0.0, float(start) - pad)
    d = max(0.5, (float(end) + pad) - s)
    # NB: showinfo logs at info level, so -v error would swallow the cut
    # timestamps — use -v info and regex-parse.
    cmd = ["ffmpeg", "-v", "info", "-ss", f"{s:.3f}", "-t", f"{d:.3f}",
           "-i", src, "-vf", f"select='gt(scene,{thr})',showinfo",
           "-f", "null", "-"]
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=180)
        cuts = [s + float(m.group(1)) for m in
                re.finditer(r"pts_time:([0-9.]+)", p.stderr)]
        return sorted(cuts)
    except Exception:
        return []


def _motion_energy(src, start, end):
    """Mean YAVG of tblend difference frames over the window (0 = static).
    cv2-free per the verify doc. Returns float >= 0; -1.0 on failure."""
    s = max(0.0, float(start))
    d = max(0.5, float(end) - s)
    # Downscale first: 4x fewer pixels, negligible signal loss for a
    # motion proxy, large speedup on long windows.
    vf = ("scale=320:-2,tblend=all_mode=difference,signalstats,"
          "metadata=print:key=lavfi.signalstats.YAVG")
    # NB: metadata=print logs at info level — -v error would swallow it.
    cmd = ["ffmpeg", "-v", "info", "-ss", f"{s:.3f}", "-t", f"{d:.3f}",
           "-i", src, "-vf", vf, "-f", "null", "-"]
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=240)
        blob = (p.stderr or "") + (p.stdout or "")
        vals = [float(m.group(1)) for m in
                re.finditer(r"YAVG=([0-9.]+)", blob)]
        if not vals:
            return -1.0
        return float(np.mean(vals))
    except Exception:
        return -1.0


def _frame_stats(src, t, t_fallback=None):
    """Mean luminance (0-1) and mean saturation (0-1) of one frame, via
    rawvideo pipes (no PIL/cv2). Returns (lum, sat); None entries on
    failure. If the seek lands on no frame (degenerate 1fps sources),
    retries once at t_fallback."""
    def grab(tt, pix_fmt, size):
        p = subprocess.run(
            ["ffmpeg", "-v", "error", "-ss", f"{float(tt):.3f}", "-i", src,
             "-vframes", "1", "-s", size, "-f", "rawvideo",
             "-pix_fmt", pix_fmt, "-"],
            capture_output=True, timeout=60)
        return p.stdout
    lum, sat = None, None
    for tt in (t,) + ((t_fallback,) if t_fallback is not None else ()):
        try:
            a = np.frombuffer(grab(tt, "gray", "64x64"), dtype=np.uint8)
            if a.size:
                lum = float(a.mean()) / 255.0
                break
        except Exception:
            continue
    for tt in (t,) + ((t_fallback,) if t_fallback is not None else ()):
        try:
            b = np.frombuffer(grab(tt, "rgb24", "32x32"), dtype=np.uint8)
            if b.size and b.size % 3 == 0:
                px = b.reshape(-1, 3).astype(float)
                mx, mn = px.max(axis=1), px.min(axis=1)
                sat = float(np.mean((mx - mn) / np.maximum(mx, 1.0)))
                break
        except Exception:
            continue
    return lum, sat


def _band_score(x, lo, hi):
    """10 inside [lo, hi]; linear falloff to 0 at 0 and 1. None -> None."""
    if x is None:
        return None
    if lo <= x <= hi:
        return 10.0
    if x < lo:
        return 10.0 * x / lo if lo > 0 else 0.0
    return 10.0 * (1.0 - x) / (1.0 - hi) if hi < 1 else 0.0


# ---------------------------------------------------------------------------
# v2: audio delivery scoring (L1 — script-side, zero network)
# ---------------------------------------------------------------------------
# Axes (0-10 each), mapped to A1-A6 of the research sub-rubric:
#   A1 vocal energy dynamics  = std of 0.5s-window RMS (top SHAP factor)
#   A2 pitch variance proxy   = std of RMS first-difference. DOCUMENTED
#        PROXY, not real F0: without librosa/pyin, shouting and enthusiasm
#        may score identically. Real pitch tracking is an L4 improvement.
#   A3 pause placement        = absolute: any 0.4-1.0s whisper gap -> 10;
#        >2s dead air (and no good pause) -> 0; else 5.
#   A4 speech rate            = absolute inverted-U around 4-5 wps
#        (research finding 2) + up to +1.5 for window-internal rate
#        variance. DEVIATION from plan §2: not percentile-mapped —
#        percentile mapping would reward machine-gun delivery and invert
#        the research finding.
#   A5 crowd/event energy     = RMS spikes >3σ above video mean (YAMNet
#        substitute, labeled heuristic; thin outside esports). Gameplay
#        lane only; null + excluded for talking-head.
#   A6 BGM alignment          = script-side: energy spike within ±1.5s of
#        a scene cut -> 5 + 0.5*congruence10 (5..10); spike w/o nearby
#        cut -> 3; no spike -> 1.
# Normalization: A1/A2 raw -> 0-10 by per-video percentiles (10th->0,
# 90th->10, linear) across the candidate windows; flat-delivery cap —
# window RMS-std below the video 25th pct -> A1,A2 capped at 3/10
# (inverted-U enforcement without real F0).
def _video_rms(src):
    """0.5s-resolution RMS contour for the whole source (reuses
    find_moments.audio_rms), memoized per process. Raises on failure."""
    if src not in _RMS_CACHE:
        _RMS_CACHE[src] = np.asarray(audio_rms(src), dtype=float)
    return _RMS_CACHE[src]


def _speech_density(segs, start, end):
    """Fraction of [start, end] covered by speech segments (0-1).
    Segments from transcribe_full are already confidence-filtered; legacy
    cache entries without confidence fields count as speech (backward
    compatible). Never raises."""
    try:
        start, end = float(start), float(end)
        dur = max(end - start, 0.1)
        cov = 0.0
        for s in segs or []:
            try:
                a = max(float(s["start"]), start)
                b = min(float(s["end"]), end)
            except (KeyError, TypeError, ValueError):
                continue
            if b > a:
                cov += b - a
        return round(float(np.clip(cov / dur, 0.0, 1.0)), 4)
    except Exception:
        return 0.0


def _audio_raw(rms, start, end, segs, vid_mean, vid_std, cuts):
    """Raw audio signals for one window. cuts = scene-cut timestamps in
    [start-A6_WINDOW, end+A6_WINDOW]. Returns dict or None on failure."""
    try:
        start, end = float(start), float(end)
        dur = max(end - start, 0.5)
        i0 = max(0, int(start / 0.5))
        i1 = max(i0 + 1, int(end / 0.5))
        wrms = rms[i0:min(i1, rms.size)] if rms.size else np.array([])
        wmean = float(wrms.mean()) if wrms.size else 0.0

        a1_raw = float(wrms.std()) if wrms.size > 1 else 0.0
        a2_raw = float(np.diff(wrms).std()) if wrms.size > 2 else 0.0

        # A3: pause placement from whisper segment boundaries in the window
        pmin = _env_float("WHOP_MOMENTS_PAUSE_MIN", 0.4)
        pmax = _env_float("WHOP_MOMENTS_PAUSE_MAX", 1.0)
        dead_thr = _env_float("WHOP_MOMENTS_DEAD_AIR", 2.0)
        oseg = sorted(
            (s for s in segs if s["end"] >= start and s["start"] <= end),
            key=lambda s: s["start"])
        gaps = [b["start"] - a["end"] for a, b in zip(oseg, oseg[1:])
                if b["start"] - a["end"] > 0]
        if any(pmin <= g <= pmax for g in gaps):
            a3 = 10.0
        elif any(g > dead_thr for g in gaps):
            a3 = 0.0
        else:
            a3 = 5.0

        # A4: speech rate, absolute inverted-U + internal variance reward.
        # M3: gated on speech density — the inverted-U assumes continuous
        # speech; with sparse commentary (gameplay) wps≈0 would score ~0
        # and punish the window for not talking. Below the density floor
        # the axis is nulled (excluded from the audio mean), not zeroed.
        density = _speech_density(segs, start, end)
        a4_floor = _env_float("WHOP_MOMENTS_SPEECH_DENSITY_FLOOR", 0.15)
        words = sum(len(re.findall(r"[a-z']+", s["text"].lower()))
                    for s in oseg)
        wps = words / dur
        wmin = _env_float("WHOP_MOMENTS_WPS_MIN", 4.0)
        wmax = _env_float("WHOP_MOMENTS_WPS_MAX", 5.0)
        if density < a4_floor:
            a4 = None
        elif wps <= 0:
            a4 = 0.0
        elif wps < 1.0:
            a4 = 2.0 * wps
        elif wps < wmin:
            a4 = 2.0 + (wps - 1.0) * (8.0 / (wmin - 1.0))
        elif wps <= wmax:
            a4 = 10.0
        elif wps <= 8.0:
            a4 = 10.0 - (wps - wmax) * (10.0 / (8.0 - wmax))
        else:
            a4 = 0.0
        seg_rates = [len(re.findall(r"[a-z']+", s["text"].lower())) /
                     max(s["end"] - s["start"], 0.5)
                     for s in oseg if s["end"] > s["start"]]
        if a4 is not None and len(seg_rates) > 1 \
                and float(np.std(seg_rates)) >= 1.0:
            a4 = min(10.0, a4 + 1.5)  # intentional rate changes, not drone

        # A5/A6: energy spikes vs the video-wide 3σ threshold
        sigma = _env_float("WHOP_MOMENTS_SPIKE_SIGMA", 3.0)
        thr = vid_mean + sigma * vid_std
        spike_idx = [i for i in range(wrms.size) if wrms[i] > thr]
        n_spikes = len(spike_idx)
        if n_spikes >= 2:
            a5 = 10.0
        elif n_spikes == 1:
            a5 = 5.0
        else:
            a5 = 2.0

        # A6: spike within ±A6_WINDOW of a scene cut
        a6_win = _env_float("WHOP_MOMENTS_A6_WINDOW", 1.5)
        spike_times = [start + (i + 0.5) * 0.5 for i in spike_idx]
        near_cut = bool(spike_times) and bool(cuts) and any(
            min(abs(t - c) for c in cuts) <= a6_win for t in spike_times)
        incuts = [c for c in (cuts or []) if start <= c <= end]
        c10 = len(incuts) / (dur / 10.0)
        an = float(np.clip((wmean - vid_mean) / (3.0 * vid_std), 0.0, 1.0)) \
            if vid_std > 1e-9 else 0.5
        vn = float(np.clip(c10 / 10.0, 0.0, 1.0))
        congruence10 = (1.0 - abs(an - vn)) * 10.0
        if near_cut:
            a6 = min(10.0, 5.0 + 0.5 * congruence10)
        elif spike_times:
            a6 = 3.0
        else:
            a6 = 1.0

        return {"a1_raw": a1_raw, "a2_raw": a2_raw, "A3": a3, "A4": a4,
                "A5": a5, "A6": a6, "n_spikes": n_spikes,
                "wmean": wmean, "a_norm": an, "v_norm": vn,
                "cuts_per_10s": c10, "speech_density": density}
    except Exception:
        return None


def _audio_refs(raws):
    """Per-video percentile references across the candidate windows."""
    def pct(vals, q):
        return float(np.percentile(vals, q)) if vals else 0.0
    a1 = [r["a1_raw"] for r in raws]
    a2 = [r["a2_raw"] for r in raws]
    lo = _env_float("WHOP_MOMENTS_PCT_LO", 10.0)
    hi = _env_float("WHOP_MOMENTS_PCT_HI", 90.0)
    return {"A1": (pct(a1, lo), pct(a1, hi)),
            "A2": (pct(a2, lo), pct(a2, hi)),
            "A1_p25": pct(a1, _env_float("WHOP_MOMENTS_FLAT_PCT", 25.0))}


def _pct_map(raw, p10, p90):
    """Linear 10th->0 / 90th->10 map, clipped. Degenerate band -> 5.0."""
    if p90 - p10 < 1e-12:
        return 5.0
    return float(np.clip(10.0 * (raw - p10) / (p90 - p10), 0.0, 10.0))


def _audio_finalize(raw, refs, content_type, spikes_present=True):
    """Map raw signals to 0-10 axes + 0-100 audio_total. Null axes (A5 on
    talking-head; A4 when speech is sparse; A5 on ANY lane when no 3σ spike
    fires anywhere in the video — a constant 2.0 across all windows carries
    no signal) are EXCLUDED from the mean, never zeroed."""
    if raw is None:
        return {"audio_scores": {a: None for a in _V2_AUDIO_AXES},
                "audio_total": None}
    cap = _env_float("WHOP_MOMENTS_FLAT_CAP", 3.0)
    a1 = _pct_map(raw["a1_raw"], *refs["A1"])
    a2 = _pct_map(raw["a2_raw"], *refs["A2"])
    if raw["a1_raw"] < refs["A1_p25"]:
        # Flat delivery: cap A1+A2 (inverted-U enforcement without real F0)
        a1, a2 = min(a1, cap), min(a2, cap)
    a4 = raw.get("A4")
    if content_type == CT_TALKING_HEAD or not spikes_present:
        a5 = None
    else:
        a5 = round(raw["A5"], 2)
    scores = {"A1": round(a1, 2), "A2": round(a2, 2),
              "A3": round(raw["A3"], 2),
              "A4": None if a4 is None else round(a4, 2),
              "A5": a5,
              "A6": round(raw["A6"], 2)}
    vals = [v for v in scores.values() if v is not None]
    total = round(10.0 * sum(vals) / len(vals), 2) if vals else None
    return {"audio_scores": scores, "audio_total": total}


def compute_audio_scores(src, start, end, whisper_segments, rms=None,
                         refs=None, content_type=CT_TALKING_HEAD, cuts=None,
                         spikes_present=None):
    """L1 audio delivery scoring for one window. Pure numpy/ffmpeg, zero
    network. Returns {"audio_scores": {A1..A6 (0-10, A5 may be null)},
    "audio_total": 0-100|None}.

    rms/refs/cuts are optional precomputed inputs (the batch path passes
    them to avoid re-decoding per window); when absent they are computed
    from src (single-window refs -> neutral 5.0 on A1/A2). spikes_present
    (video-level: does any 3σ spike fire anywhere in the source?) defaults
    to computed-from-rms; when False, A5 is nulled (M3). Never raises.
    """
    try:
        rms = _video_rms(src) if rms is None else np.asarray(rms, dtype=float)
        vid_mean = float(rms.mean()) if rms.size else 0.0
        vid_std = float(rms.std()) if rms.size else 0.0
        if cuts is None:
            cuts = _scene_cuts(src, start, end,
                               pad=_env_float("WHOP_MOMENTS_A6_WINDOW", 1.5))
        raw = _audio_raw(rms, start, end, whisper_segments or [],
                         vid_mean, vid_std, cuts)
        if raw is None:
            raise ValueError("audio raw computation failed")
        if spikes_present is None:
            sigma = _env_float("WHOP_MOMENTS_SPIKE_SIGMA", 3.0)
            spikes_present = bool(rms.size and np.any(
                rms > vid_mean + sigma * vid_std))
        if refs is None:
            refs = _audio_refs([raw])  # standalone: degenerate -> neutral
        return _audio_finalize(raw, refs, content_type,
                               spikes_present=spikes_present)
    except Exception as e:
        print(f"[score_moments] audio scoring failed ({e}) — axis null",
              file=sys.stderr)
        return {"audio_scores": {a: None for a in _V2_AUDIO_AXES},
                "audio_total": None}


# ---------------------------------------------------------------------------
# v2: visual scoring — L2 script heuristics + L3 worker vision
# ---------------------------------------------------------------------------
# L2 (ffmpeg only; cv2 NOT installed — no face detection, no OCR):
#   V3 <- motion energy YAVG normalized 0-10 by per-video max
#   V4 <- scene cuts per 10s: 2.5-5 -> 10, linear falloff to 0 at 0 or >=10
#   V6/V7 <- mean luminance in [0.25,0.85] -> 10, falloff outside;
#            V7 blends in mean saturation.
# V1 (face), V2 (emotion), V5 (hook text) have no script-side proxy ->
# null and EXCLUDED from the visual mean (axis-nulling rule).
def compute_visual_heuristics(src, start, end, motion_max=None, cuts=None):
    """L2 ffmpeg visual proxies for one window. Returns
    {"visual_scores": {V1..V7 (0-10 or null)}, "visual_total": 0-100|None,
     "visual_mode": "heuristics", "visual_axes_scored": [...],
     "motion_raw": float, "cuts_per_10s": float}.
    motion_max = per-video motion-energy max for V3 normalization; when
    None, V3 is null (excluded, not zeroed). Never raises."""
    null_out = {"visual_scores": {a: None for a in _V2_VIS_AXES},
                "visual_total": None, "visual_mode": "heuristics",
                "visual_axes_scored": [], "motion_raw": -1.0,
                "cuts_per_10s": 0.0}
    try:
        start, end = float(start), float(end)
        dur = max(end - start, 0.5)
        scores = {a: None for a in _V2_VIS_AXES}
        scored = []

        # V4: cut/pacing density
        if cuts is None:
            cuts = _scene_cuts(src, start, end)
        incuts = [c for c in cuts if start <= c <= end]
        c10 = len(incuts) / (dur / 10.0)
        cut_lo = _env_float("WHOP_MOMENTS_CUT_LO", 2.5)
        cut_hi = _env_float("WHOP_MOMENTS_CUT_HI", 5.0)
        cut_zero = _env_float("WHOP_MOMENTS_CUT_ZERO", 10.0)
        if c10 <= 0 or c10 >= cut_zero:
            v4 = 0.0
        elif cut_lo <= c10 <= cut_hi:
            v4 = 10.0
        elif c10 < cut_lo:
            v4 = 10.0 * c10 / cut_lo
        else:
            v4 = 10.0 * (cut_zero - c10) / (cut_zero - cut_hi)
        scores["V4"] = round(v4, 2)
        scored.append("V4")

        # V3: motion density (needs the per-video max from the batch pass)
        motion = _motion_energy(src, start, end)
        if motion >= 0 and motion_max and motion_max > 0:
            scores["V3"] = round(float(np.clip(10.0 * motion / motion_max,
                                               0.0, 10.0)), 2)
            scored.append("V3")

        # V6/V7: first-frame luminance + saturation
        lmin = _env_float("WHOP_MOMENTS_LUM_MIN", 0.25)
        lmax = _env_float("WHOP_MOMENTS_LUM_MAX", 0.85)
        lum, sat = _frame_stats(src, start + 0.1, t_fallback=start)
        v6 = _band_score(lum, lmin, lmax)
        if v6 is not None:
            scores["V6"] = round(v6, 2)
            scored.append("V6")
            v7_sat = _band_score(sat, 0.15, 0.75)
            if v7_sat is not None:
                scores["V7"] = round(0.6 * v6 + 0.4 * v7_sat, 2)
            else:
                scores["V7"] = round(v6, 2)
            scored.append("V7")

        # V1/V2/V5 stay null: no script-side proxy (axis-nulling rule).
        return {"visual_scores": scores,
                "visual_total": _weighted_axis_mean(
                    {a: scores[a] for a in scored}),
                "visual_mode": "heuristics",
                "visual_axes_scored": scored,
                "motion_raw": motion,
                "cuts_per_10s": round(c10, 2)}
    except Exception as e:
        print(f"[score_moments] visual heuristics failed ({e}) — null",
              file=sys.stderr)
        return null_out


def load_worker_visual_scores(jsonl_path):
    """Read per-window visual scores produced by a worker agent viewing
    frames (plan §5 schema: {window_id, start, end, visual_mode, visual_scores
    {V1..V7 0-10 or null}, visual_total 0-100, visual_notes}).
    Returns {(start, end) rounded to 2dp: record}. Never raises; {}
    on missing/unreadable file."""
    out = {}
    if not jsonl_path:
        return out
    try:
        with open(jsonl_path, encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                try:
                    rec = json.loads(line)
                    st, en = float(rec["start"]), float(rec["end"])
                except (ValueError, KeyError, TypeError):
                    continue
                vscores = rec.get("visual_scores") or {}
                norm, scored = {}, []
                for ax in _V2_VIS_AXES:
                    v = vscores.get(ax)
                    if v is None:
                        norm[ax] = None
                    else:
                        try:
                            norm[ax] = round(float(np.clip(float(v), 0, 10)),
                                             2)
                            scored.append(ax)
                        except (TypeError, ValueError):
                            norm[ax] = None
                # Recompute the total from the scored axes (weighted mean)
                # so a worker's arithmetic slip can't skew fusion.
                vtotal = _weighted_axis_mean({a: norm[a] for a in scored})
                out[_win_key(st, en)] = {
                    "visual_scores": norm,
                    "visual_total": vtotal,
                    "visual_mode": "worker",
                    "visual_axes_scored": scored,
                    "visual_notes": str(rec.get("visual_notes", ""))[:300],
                }
    except FileNotFoundError:
        return {}
    except Exception as e:
        print(f"[score_moments] visual JSONL unreadable ({e}) — degrading",
              file=sys.stderr)
        return {}
    return out


# ---------------------------------------------------------------------------
# v2: late fusion
# ---------------------------------------------------------------------------
def fuse_scores(transcript_total, visual, audio, content_type=CT_TALKING_HEAD,
                congruence=None, speech_density=None):
    """Late fusion: fused = w_t*transcript + w_v*visual + w_a*audio
    (all 0-100) + optional congruence bonus, capped at 100.

    transcript_total: v1 0-10 total (None ok). visual/audio: dicts carrying
    'visual_total'/'audio_total' 0-100 (None ok). congruence: optional
    (a_norm, v_norm) in [0,1]; bonus = (1-|a-v|)*10.
    speech_density: optional fraction of the window covered by confident
    speech (M3). Below WHOP_MOMENTS_SPEECH_DENSITY_FLOOR (default 0.15) the
    transcript WEIGHT scales toward 0 (linear ramp) — a window with almost
    no real speech (e.g. whisper hallucinating on game SFX) should not be
    decided by its transcript score. At density 0 the transcript modality
    is excluded entirely.
    Null modalities are EXCLUDED and weights renormalized over what's
    present. Returns a details dict; fused_total None when every modality
    is missing. Never raises.
    """
    try:
        wt, wv, wa = _fusion_weights(content_type)
        t100 = None if transcript_total is None \
            else round(float(transcript_total) * 10.0, 2)
        v100 = (visual or {}).get("visual_total")
        a100 = (audio or {}).get("audio_total")
        t_scaled = False
        if speech_density is not None and t100 is not None:
            try:
                d = max(0.0, float(speech_density))
                floor = _env_float("WHOP_MOMENTS_SPEECH_DENSITY_FLOOR",
                                   0.15)
                if floor > 0 and d < floor:
                    wt = wt * (d / floor)
                    t_scaled = True
            except (TypeError, ValueError):
                pass
        parts = []
        if t100 is not None and wt > 0:
            parts.append((wt, t100))
        if v100 is not None:
            parts.append((wv, v100))
        if a100 is not None:
            parts.append((wa, a100))
        bonus = 0.0
        if not parts:
            return {"fused_total": None, "transcript_total100": t100,
                    "visual_total": v100, "audio_total": a100,
                    "weights": {"w_t": wt, "w_v": wv, "w_a": wa},
                    "congruence_bonus": 0.0, "content_type": content_type,
                    "speech_density": speech_density,
                    "transcript_weight_scaled": t_scaled}
        wsum = sum(w for w, _ in parts)
        fused = sum(w * s for w, s in parts) / wsum
        if _env_str("WHOP_MOMENTS_CONGRUENCE", "1") == "1" \
                and congruence is not None:
            an, vn = congruence
            bonus = (1.0 - abs(float(an) - float(vn))) * 10.0
            fused = min(100.0, fused + bonus)
        return {"fused_total": round(float(np.clip(fused, 0.0, 100.0)), 2),
                "transcript_total100": t100,
                "visual_total": v100, "audio_total": a100,
                "weights": {"w_t": wt, "w_v": wv, "w_a": wa},
                "congruence_bonus": round(bonus, 2),
                "content_type": content_type,
                "speech_density": speech_density,
                "transcript_weight_scaled": t_scaled}
    except Exception as e:
        print(f"[score_moments] fusion failed ({e})", file=sys.stderr)
        return {"fused_total": None, "transcript_total100": None,
                "visual_total": None, "audio_total": None,
                "weights": {"w_t": 0.45, "w_v": 0.30, "w_a": 0.25},
                "congruence_bonus": 0.0, "content_type": content_type,
                "speech_density": speech_density,
                "transcript_weight_scaled": False}


def _v2_null_visual():
    return {"visual_scores": {a: None for a in _V2_VIS_AXES},
            "visual_total": None, "visual_mode": "none",
            "visual_axes_scored": [], "visual_notes": ""}


def _v2_null_audio():
    return {"audio_scores": {a: None for a in _V2_AUDIO_AXES},
            "audio_total": None}


def _attach_v2_nulls(pick, ctype):
    """Attach the extended v2 schema with null modality scores."""
    pick["visual_scores"] = {a: None for a in _V2_VIS_AXES}
    pick["visual_total"] = None
    pick["visual_mode"] = "none"
    pick["visual_axes_scored"] = []
    pick["visual_notes"] = ""
    pick["audio_scores"] = {a: None for a in _V2_AUDIO_AXES}
    pick["audio_total"] = None
    pick["fused_total"] = None
    pick["congruence_bonus"] = 0.0
    pick["content_type"] = ctype
    return pick


def _v2_detector_rows(wins, ctype):
    """Detector-order degradation with the v2 schema attached (nulls)."""
    return [_attach_v2_nulls(r, ctype) for r in _detector_order(wins)]


def _silent_transcript_picks(wins):
    """Minimal transcript picks for a source with no confident speech
    (M3): total floored at the v1 floor (1.0/10). The speech-density gate
    in fuse_scores scales the transcript weight to 0 anyway, so the
    visual+audio axes decide the ranking instead of abandoning them."""
    out = []
    for w in wins:
        out.append({"id": w["id"], "start": w["start"], "end": w["end"],
                    "scores": {}, "total": 1.0,
                    "reason": "no confident speech detected",
                    "evidence_quote": "",
                    "suggested_hook_line": "",
                    "moment_source": "fallback"})
    return out


def _v1_transcript_picks(src, wins, outdir, cache_path, strict=False):
    """v1 transcript scoring with auto semantics (llm iff key+base set).
    Returns (picks, segs); picks None => untranscribable source;
    picks "silent" => no speech (detector order preserved).
    strict=True applies the gameplay-lane transcription hygiene (M3)."""
    base, model, key, timeout = _llm_config()
    segs, _cp = load_or_transcribe(src, outdir=outdir, cache_path=cache_path,
                                   strict=strict)
    if segs is None:
        return None, None
    if not segs:
        print("[score_moments] no speech detected — detector order "
              "preserved", file=sys.stderr)
        return "silent", segs
    windows_t = []
    for w in wins:
        text, ast, aen = window_transcript(segs, w["start"], w["end"])
        windows_t.append({"id": w["id"], "start": ast, "end": aen,
                          "text": text})
    if key and base:
        picks = _llm_score(windows_t, segs, base, model, key, timeout)
        if picks is not None:
            print(f"[score_moments] v2 transcript path (llm): {len(picks)} "
                  f"verified picks", file=sys.stderr)
            return picks, segs
        print("[score_moments] LLM path failed — falling back to rules "
              "scorer", file=sys.stderr)
    picks = _fallback_score(windows_t, segs, src)
    print(f"[score_moments] v2 transcript path (fallback): {len(picks)} "
          f"windows ranked", file=sys.stderr)
    return picks, segs


def _multimodal_body(src, picks, segs, mode, visual_jsonl, ctype, outdir):
    """L1 audio + L2/L3 visual + late fusion over transcript picks.
    Each modality scorer is wrapped: a failure nulls that modality, never
    the run. Re-ranks by fused_total (None sorts last, stable)."""
    a6_win = _env_float("WHOP_MOMENTS_A6_WINDOW", 1.5)

    # ---- L1: audio (two-pass: raw signals, then percentile normalize) ----
    try:
        rms = _video_rms(src)
    except Exception as e:
        print(f"[score_moments] RMS contour failed ({e}) — audio null",
              file=sys.stderr)
        rms = np.array([])
    vid_mean = float(rms.mean()) if rms.size else 0.0
    vid_std = float(rms.std()) if rms.size else 0.0
    raws, cuts_map = [], {}
    for p in picks:
        st, en = float(p["start"]), float(p["end"])
        try:
            cuts = _scene_cuts(src, st, en, pad=a6_win)
        except Exception:
            cuts = []
        cuts_map[(st, en)] = cuts
        raws.append(_audio_raw(rms, st, en, segs, vid_mean, vid_std, cuts))
    refs = _audio_refs([r for r in raws if r])
    # M3: video-level A5 gate — if no 3σ spike fires anywhere in the source,
    # A5 is a constant across all windows and carries no signal -> null it.
    _sig = _env_float("WHOP_MOMENTS_SPIKE_SIGMA", 3.0)
    video_has_spikes = bool(rms.size and np.any(
        rms > vid_mean + _sig * vid_std))
    if not video_has_spikes:
        print("[score_moments] no 3σ energy spike in source — A5 nulled "
              "(M3)", file=sys.stderr)
    audios = [_audio_finalize(r, refs, ctype,
                              spikes_present=video_has_spikes)
              for r in raws]

    # ---- L2 motion pre-pass (per-video max for V3 normalization) ----
    motions = []
    for p in picks:
        try:
            motions.append(_motion_energy(src, p["start"], p["end"]))
        except Exception:
            motions.append(-1.0)
    motion_max = max([m for m in motions if m >= 0], default=0.0) or None

    # ---- L3: worker visual scores (auto-degrade to L2) ----
    worker = {}
    if mode == "multimodal" and visual_jsonl:
        worker = load_worker_visual_scores(visual_jsonl)
        if not worker:
            print("[score_moments] L3 worker visual scores unavailable — "
                  "degrading to L2 heuristics (one warning)",
                  file=sys.stderr)
    max_vis = _env_int("WHOP_MOMENTS_VISION_MAX_WINDOWS", 20)

    for idx, p in enumerate(picks):
        st, en = float(p["start"]), float(p["end"])
        audio = audios[idx]
        raw = raws[idx]

        # visual: L3 worker hit (within the cap) else L2 heuristics
        wrec = worker.get(_win_key(st, en)) if idx < max_vis else None
        if wrec:
            visual = wrec
        else:
            try:
                visual = compute_visual_heuristics(
                    src, st, en, motion_max=motion_max,
                    cuts=cuts_map.get((st, en)))
            except Exception:
                visual = _v2_null_visual()

        # congruence norms (a/v in [0,1]); None when inputs missing
        congruence = None
        if raw is not None and visual.get("visual_mode") != "none":
            congruence = (raw["a_norm"], raw["v_norm"])

        fused = fuse_scores(p.get("total"), visual, audio, ctype,
                            congruence=congruence,
                            speech_density=raw.get("speech_density")
                            if raw else None)

        p["visual_scores"] = visual["visual_scores"]
        p["visual_total"] = visual["visual_total"]
        p["visual_mode"] = visual["visual_mode"]
        p["visual_axes_scored"] = visual["visual_axes_scored"]
        p["visual_notes"] = visual.get("visual_notes", "")
        p["audio_scores"] = audio["audio_scores"]
        p["audio_total"] = audio["audio_total"]
        p["fused_total"] = fused["fused_total"]
        p["congruence_bonus"] = fused["congruence_bonus"]
        p["content_type"] = ctype
        p["speech_density"] = raw.get("speech_density") if raw else None
        p["transcript_weight_scaled"] = fused["transcript_weight_scaled"]

    # fused_total is the primary rank key when V2 is enabled; stable sort
    # keeps the transcript order among None totals.
    picks.sort(key=lambda p: (-(p["fused_total"]
                                if p["fused_total"] is not None else -1),
                              p["start"]))
    lvl = "L3" if worker else "L2"
    print(f"[score_moments] v2 ({mode}, {lvl}): {len(picks)} windows fused",
          file=sys.stderr)
    return picks


def _fuse_only(src, windows, mode, visual_jsonl, ctype, outdir, cache_path,
               strict=False):
    """--fuse CLI path: windows JSON is an already-scored ranked.json
    (v1 fields incl. total 0-10). Skips transcript scoring; runs L1-L3 +
    fusion. Used by the cron worker-vision procedure (plan §5).
    strict=True applies the gameplay-lane transcription hygiene (M3)."""
    picks = []
    for w in windows:
        try:
            st, en = float(w["start"]), float(w["end"])
        except (KeyError, TypeError, ValueError):
            continue
        if en <= st:
            continue
        row = dict(w)  # keep all v1 fields
        row["start"], row["end"] = st, en
        picks.append(row)
    if not picks:
        return []
    segs, _cp = load_or_transcribe(src, outdir=outdir, cache_path=cache_path,
                                   strict=strict)
    if segs is None:
        print("[score_moments] --fuse: transcription failed",
              file=sys.stderr)
        return []
    return _multimodal_body(src, picks, segs or [], mode, visual_jsonl,
                            ctype, outdir)


# ---------------------------------------------------------------------------
# main entry: score_windows (library) + CLI
# ---------------------------------------------------------------------------
def _normalize_windows(windows):
    norm = []
    for i, w in enumerate(windows or []):
        try:
            st, en = float(w["start"]), float(w["end"])
        except (KeyError, TypeError, ValueError):
            continue
        if en <= st:
            continue
        norm.append({"id": i, "start": st, "end": en,
                     "detector_score": w.get("detector_score",
                                             w.get("score"))})
    return norm


def score_windows(src, windows, mode="auto", outdir=None, cache_path=None,
                  visual_jsonl=None, content_type="auto"):
    """Score candidate windows for a source video. Never raises into the caller.

    src      — path to the source video
    windows  — list of {start, end, ...} (find_moments output or random picks)
    mode     — "llm" | "fallback" | "auto" (auto = llm iff a key is configured)
               "multimodal"      = v2 L3 target (worker vision via
                                   visual_jsonl, auto-degrades to L2)
               "multimodal-lite" = v2 L1+L2 only (no worker vision)
               WHOP_MOMENTS_V2=0 forces any multimodal mode to L0
               (legacy v1 behavior, byte-identical).
    outdir   — where transcript-cache.json lives (default /tmp)
    visual_jsonl — worker visual-scores JSONL (L3); None => L2 heuristics
    content_type — "talking_head" | "gameplay" | "auto"
    Returns ranked list of {start, end, scores, total, reason, evidence_quote,
    suggested_hook_line, moment_source} (+ v2 keys when multimodal & V2=1).
    """
    try:
        return _score_windows_inner(src, windows, mode, outdir, cache_path,
                                    visual_jsonl, content_type)
    except Exception as e:
        print(f"[score_moments] scorer failed ({e}); degrading to detector "
              f"order", file=sys.stderr)
        wins = _normalize_windows(windows)
        if mode in _MULTIMODAL_MODES and _v2_enabled():
            return _v2_detector_rows(wins, _resolve_content_type(content_type))
        return _detector_order(wins)


def _score_windows_inner(src, windows, mode, outdir, cache_path,
                         visual_jsonl=None, content_type="auto"):
    wins = _normalize_windows(windows)
    if not wins:
        return []
    if not os.path.isfile(src):
        print(f"[score_moments] source not found: {src}", file=sys.stderr)
        return []

    if mode in _MULTIMODAL_MODES:
        if not _v2_enabled():
            # L0: master flag off forces legacy v1 behavior, byte-identical.
            print("[score_moments] WHOP_MOMENTS_V2=0 — multimodal "
                  "requested, forcing L0 (v1 behavior)", file=sys.stderr)
            mode = "auto"
        else:
            ctype = _resolve_content_type(content_type)
            # M3: gameplay lane gets the strict (hygiene) transcription pass
            # so whisper hallucinations on game SFX don't become evidence.
            strict = (ctype == CT_GAMEPLAY)
            picks, segs = _v1_transcript_picks(src, wins, outdir, cache_path,
                                               strict=strict)
            if picks is None:
                return []  # corrupt/unreadable source -> graceful empty
            if picks == "silent":
                # M3: no confident speech — don't abandon the visual/audio
                # axes (the old "detector order" degradation). Score on
                # L1/L2 with the transcript weight gated to 0 by density.
                picks, segs = _silent_transcript_picks(wins), []
            return _multimodal_body(src, picks, segs, mode, visual_jsonl,
                                    ctype, outdir)

    base, model, key, timeout = _llm_config()
    want_llm = (mode == "llm") or (mode == "auto" and key and base)
    if mode == "llm" and not (key and base):
        # Silent downgrade per plan: one warning line, never a crash.
        print("[score_moments] no LLM key/base configured — downgrading to "
              "fallback scorer", file=sys.stderr)
        want_llm = False

    segs, _cp = load_or_transcribe(src, outdir=outdir, cache_path=cache_path)
    if segs is None:
        return []  # corrupt/unreadable source -> graceful empty result
    if not segs:
        # Silent video: nothing to score from — preserve detector order.
        print("[score_moments] no speech detected — detector order preserved",
              file=sys.stderr)
        return _detector_order(wins)

    # One cache, full transcripts per window (fixes the 200-char stub gap).
    windows_t = []
    for w in wins:
        text, ast, aen = window_transcript(segs, w["start"], w["end"])
        windows_t.append({"id": w["id"], "start": ast, "end": aen,
                          "text": text})

    if want_llm:
        picks = _llm_score(windows_t, segs, base, model, key, timeout)
        if picks is not None:
            print(f"[score_moments] llm path: {len(picks)} verified picks "
                  f"from {len(windows_t)} windows", file=sys.stderr)
            return picks
        print("[score_moments] LLM path failed — falling back to rules "
              "scorer", file=sys.stderr)
    picks = _fallback_score(windows_t, segs, src)
    print(f"[score_moments] fallback path: {len(picks)} windows ranked",
          file=sys.stderr)
    return picks


# ---------------------------------------------------------------------------
# v2: two-stage shortlist (M2 mitigation for mixed-mode fusion)
# ---------------------------------------------------------------------------
def _select_shortlist(ranked, k=None):
    """Two-stage shortlist selection (M2).

    Stage 1 (multimodal-lite) scored ALL candidate windows. This selects
    the shortlist the worker views frames for:
      - top min(K, N) windows by fused_total (None sorts last), plus
      - the visual quota: top Q windows by visual_total not already
        selected (WHOP_MOMENTS_SHORTLIST_VIS_QUOTA, default 2), so a great
        visual moment with weak transcript/audio isn't cut before the
        worker ever sees it.
    When N <= K the shortlist is everything (degenerates to all-windows
    L3). Deterministic, stable, never raises. Returns the selected rows
    (full dicts, original field order preserved).
    """
    try:
        if k is None:
            k = _env_int("WHOP_MOMENTS_SHORTLIST_K", 10)
        k = max(0, int(k))
        q = max(0, _env_int("WHOP_MOMENTS_SHORTLIST_VIS_QUOTA", 2))
        rows = [r for r in (ranked or []) if isinstance(r, dict)
                and r.get("start") is not None and r.get("end") is not None]

        def _key(getter):
            def keyfn(r):
                v = getter(r)
                try:
                    fv = float(v)
                except (TypeError, ValueError):
                    return (0, 0.0, 0.0)
                try:
                    st = -float(r.get("start", 0))
                except (TypeError, ValueError):
                    st = 0.0
                return (1, fv, st)
            return keyfn

        cap = min(k, len(rows))
        sel, seen = [], set()
        for r in sorted(rows, key=_key(lambda r: r.get("fused_total")),
                        reverse=True):
            wk = _win_key(r.get("start"), r.get("end"))
            if wk in seen:
                continue
            seen.add(wk)
            sel.append(r)
            if len(sel) >= cap:
                break
        for r in sorted(rows, key=_key(lambda r: r.get("visual_total")),
                        reverse=True):
            if len(sel) >= cap + q:
                break
            wk = _win_key(r.get("start"), r.get("end"))
            if wk not in seen:
                seen.add(wk)
                sel.append(r)
        return sel
    except Exception as e:
        print(f"[score_moments] shortlist failed ({e}) — returning input",
              file=sys.stderr)
        try:
            return list(ranked or [])
        except Exception:
            return []


def main(argv=None):
    ap = argparse.ArgumentParser(
        description="Score viral-moment candidate windows for a source video.")
    ap.add_argument("--src", required=True, help="source video path")
    ap.add_argument("--windows", dest="windows",
                    help="JSON file with candidate windows [{start,end,...}]")
    ap.add_argument("--moments-json", dest="moments_json", default=None,
                    help="alias for --windows (plan input contract)")
    ap.add_argument("--mode", default="auto",
                    choices=["llm", "fallback", "auto",
                             "multimodal", "multimodal-lite"],
                    help="llm/fallback/auto = v1 transcript-only; "
                         "multimodal = v2 L3 target (worker vision via "
                         "--visual-jsonl, auto-degrades to L2); "
                         "multimodal-lite = v2 L1+L2 only. Multimodal modes "
                         "require WHOP_MOMENTS_V2=1 (else L0 v1 behavior).")
    ap.add_argument("--visual-jsonl", dest="visual_jsonl", default=None,
                    help="L3 worker visual-scores JSONL path")
    ap.add_argument("--content-type", dest="content_type", default="auto",
                    choices=["talking_head", "gameplay", "auto"],
                    help="fusion weight lane (auto = talking_head default)")
    ap.add_argument("--fuse", action="store_true",
                    help="fuse-only: --windows is an already-scored "
                         "ranked.json (v1 fields); skip transcript scoring, "
                         "run L1-L3 + fusion (plan §5 cron procedure)")
    ap.add_argument("--shortlist", type=int, default=None, metavar="K",
                    help="two-stage shortlist (M2): read --windows as an "
                         "already-scored ranked.json (fused_total + "
                         "visual_total), select top min(K, N) by fused_total "
                         "plus the visual quota "
                         "(WHOP_MOMENTS_SHORTLIST_VIS_QUOTA, default 2) of "
                         "top visual_total windows not already selected, "
                         "and write [{start,end,...}] rows. K defaults to "
                         "WHOP_MOMENTS_SHORTLIST_K (10). No scoring, no V2 "
                         "flag needed.")
    ap.add_argument("--out", default=None,
                    help="optional output JSON path (also printed to stdout)")
    ap.add_argument("--cache", default=None,
                    help="optional explicit transcript-cache.json path")
    args = ap.parse_args(argv)

    wpath = args.windows or args.moments_json
    if not wpath:
        ap.error("--windows (or --moments-json) is required")
    with open(wpath, encoding="utf-8") as f:
        windows = json.load(f)
    if isinstance(windows, dict):  # tolerate {"windows": [...]} wrappers
        windows = windows.get("windows", [])

    outdir = os.path.dirname(os.path.abspath(args.out)) if args.out else None
    ctype = _resolve_content_type(args.content_type)
    if args.shortlist is not None:
        # M2 two-stage: pure selection, no scoring, no V2 flag needed.
        ranked = _select_shortlist(windows, args.shortlist)
    elif args.fuse:
        fuse_mode = args.mode if args.mode in _MULTIMODAL_MODES \
            else "multimodal"
        if not _v2_enabled():
            print("[score_moments] WHOP_MOMENTS_V2=0 — --fuse needs v2; "
                  "refusing", file=sys.stderr)
            return 2
        ranked = _fuse_only(args.src, windows, fuse_mode, args.visual_jsonl,
                            ctype, outdir, args.cache,
                            strict=(ctype == CT_GAMEPLAY))
    else:
        ranked = score_windows(args.src, windows, mode=args.mode,
                               outdir=outdir, cache_path=args.cache,
                               visual_jsonl=args.visual_jsonl,
                               content_type=args.content_type)
    payload = json.dumps(ranked, indent=1)
    if args.out:
        os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
        with open(args.out, "w", encoding="utf-8") as f:
            f.write(payload)
    print(payload)
    return 0


if __name__ == "__main__":
    sys.exit(main())
