#!/home/hatch/workspace/whop-clipping/venv/bin/python
"""
Find high-value moments in a source video instead of cutting randomly.

Modes:
  action  — audio-energy peaks (gunfire/crowd spikes). For gameplay (CS2).
  speech  — faster-whisper segments, ranked by density. For talking-head
            (founder/tech) clips.

Outputs JSON list of {"start","end"} windows, min_dur..max_dur seconds.
"""
import json, subprocess, sys, os
import numpy as np

# Sandbox no_proxy contains bracketed IPv6 entries (e.g. [fd8b:...:1]) that
# httpx2 (used by huggingface_hub) fails to parse -> InvalidURL. Strip them
# so faster-whisper model download works through the egress proxy.
for _k in ("no_proxy", "NO_PROXY"):
    _v = os.environ.get(_k, "")
    if _v:
        os.environ[_k] = ",".join(
            p for p in _v.split(",")
            if not (p.count(":") >= 2 or (p.startswith("[") and p.endswith("]"))))

def audio_rms(path, win=0.5, sr=16000):
    cmd = ["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar", str(sr),
           "-f", "f32le", "-"]
    raw = subprocess.run(cmd, capture_output=True).stdout
    a = np.frombuffer(raw, dtype=np.float32)
    n = int(win * sr)
    if len(a) < n:
        return np.array([np.sqrt(np.mean(a ** 2))])
    a = a[:len(a) // n * n].reshape(-1, n)
    return np.sqrt((a ** 2).mean(axis=1))

def action_moments(path, min_dur=20, max_dur=55, n=10):
    rms = audio_rms(path)
    thr = rms.mean() + 1.2 * rms.std()
    peaks = np.where(rms > thr)[0]
    if len(peaks) == 0:
        return []
    # merge peaks within 10s into clusters
    clusters, cur = [], [peaks[0]]
    for p in peaks[1:]:
        if (p - cur[-1]) * 0.5 <= 10:
            cur.append(p)
        else:
            clusters.append(cur); cur = [p]
    clusters.append(cur)
    # rank clusters by total energy
    scored = sorted(clusters, key=lambda c: -rms[c].sum())
    wins, used = [], []
    for c in scored:
        center = float(np.median(c)) * 0.5
        st = max(0.0, center - max_dur / 2)
        en = st + max_dur
        if any(not (en < u[0] or st > u[1]) for u in used):
            continue
        used.append((st, en))
        wins.append({"start": round(st, 1), "end": round(en, 1),
                     "score": round(float(rms[c].sum()), 1)})
        if len(wins) >= n:
            break
    return wins

def speech_moments(path, min_dur=20, max_dur=55, n=10):
    from faster_whisper import WhisperModel
    # faster-whisper 1.2.1 passes metadata_errors= to av.open(), which the
    # installed av 19.x (Cython builtin) rejects. Strip the kwarg.
    import av as _av
    _orig_open = _av.open
    def _open_compat(file, *a, **k):
        k.pop("metadata_errors", None)
        return _orig_open(file, *a, **k)
    _av.open = _open_compat
    model = WhisperModel("tiny", device="cpu", compute_type="int8")
    segs, _ = model.transcribe(path, vad_filter=True)
    segs = [(s.start, s.end, s.text.strip()) for s in segs if s.text.strip()]
    if not segs:
        return []
    # sliding windows over segments, score by word density
    wins = []
    for i in range(len(segs)):
        st = segs[i][0]
        words, j = 0, i
        while j < len(segs) and segs[j][1] - st <= max_dur:
            words += len(segs[j][2].split()); j += 1
        dur = segs[j-1][1] - st if j > i else 0
        if dur >= min_dur:
            wins.append({"start": round(st, 1),
                         "end": round(segs[j-1][1], 1),
                         "score": round(words / max(dur, 1), 2),
                         "text": " ".join(s[2] for s in segs[i:j])[:200]})
    # dedupe overlapping, keep densest
    wins.sort(key=lambda w: -w["score"])
    kept, used = [], []
    for w in wins:
        if any(not (w["end"] < u[0] or w["start"] > u[1]) for u in used):
            continue
        used.append((w["start"], w["end"])); kept.append(w)
        if len(kept) >= n:
            break
    return kept

if __name__ == "__main__":
    path, mode = sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "action"
    n = int(sys.argv[3]) if len(sys.argv) > 3 else 10
    fn = action_moments if mode == "action" else speech_moments
    print(json.dumps(fn(path, n=n), indent=1))
