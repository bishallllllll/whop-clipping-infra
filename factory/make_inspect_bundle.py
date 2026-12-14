#!/usr/bin/env python3
"""make_inspect_bundle.py — REBUILD 2026-10-28 (Bishal order).

Generate the standardized inspection bundle for one final clip, inside
<batch-dir>/inspect/<clip-id>/:
  frames/t0.0s.jpg, t0.5s.jpg, t1.0s.jpg, t2.0s.jpg, t_mid.jpg,
          t_payoff.jpg, t_end_minus_0.2s.jpg
  <clip-id>-whisper.json   (Whisper word-level transcript of the final)
  <clip-id>-audio.json     (ffmpeg astats/ebur128 + silencedetect telemetry)
  bundle.json              (sha256 of the final + file list + generated_at_ist)

QC & Retention Gate reads THIS bundle (verifying sha256 matches
finals/<clip-id>.mp4) instead of re-running Whisper/ffmpeg from scratch.
If the bundle is missing or hash-mismatched, QC holds — it does not re-derive.

Audio telemetry fields:
  speech_onset_s   — first non-silence (silencedetect, -50dB, 0.1s); must be <=0.10s
  integrated_lufs  — ebur128 integrated loudness (null if ebur128 fails)
  bed_ducking_delta_db — LUFS(final) minus LUFS(bed) when --bed is given, else null
  peak_db          — astats Overall Peak level; no clipping > -0.1dB
  dead_air_gaps_s  — silencedetect gaps > 0.15s: [{start, end, duration}]

Usage:
  python3 make_inspect_bundle.py --final <batch>/finals/<clip-id>.mp4 \
      --batch-dir <batch> --clip-id <clip-id> --payoff <seconds> [--bed bed.wav]
  (payoff defaults to mid if omitted; whisper uses the `whisper` CLI if
   present, else falls back to an existing <clip-id> transcript json/txt in
   the batch dir and records its provenance — a bundle with a fallback
   transcript is still hash-pinned, but QC must note the provenance.)
"""
import argparse, hashlib, json, re, subprocess, sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

IST = timezone(timedelta(hours=5, minutes=30))

def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()

def run(cmd, timeout=300):
    return subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)

def duration(p):
    r = run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
             "-of", "default=noprint_wrappers=1:nokey=1", str(p)])
    return float(r.stdout.strip())

def extract_frames(final, outdir, dur, payoff):
    times = {"t0.0s": 0.0, "t0.5s": 0.5, "t1.0s": 1.0, "t2.0s": 2.0,
             "t_mid": dur / 2.0, "t_payoff": payoff,
             "t_end_minus_0.2s": max(0.0, dur - 0.2)}
    frames = {}
    for name, t in times.items():
        t = min(max(0.0, t), max(0.0, dur - 0.01))
        fp = outdir / "frames" / f"{name}.jpg"
        r = run(["ffmpeg", "-y", "-v", "error", "-ss", str(t), "-i", str(final),
                 "-frames:v", "1", "-q:v", "3", str(fp)])
        frames[name] = {"time_s": round(t, 3), "file": f"frames/{name}.jpg",
                        "ok": fp.exists() and r.returncode == 0}
    return frames

def whisper_json(final, out, batch_dir, clip_id):
    # Try the whisper CLI first (word timestamps, json).
    try:
        r = run(["whisper", str(final), "--model", "base", "--word_timestamps", "True",
                 "--output_format", "json", "--output_dir", str(out.parent)], timeout=600)
        cand = out.parent / (Path(final).stem + ".json")
        if cand.exists():
            data = json.loads(cand.read_text())
            out.write_text(json.dumps(data, indent=1))
            return {"provenance": "whisper-cli", "segments": len(data.get("segments", []))}
    except Exception as e:
        pass
    # Fallback: an existing transcript in the batch dir, provenance recorded.
    for cand in [batch_dir / f"{clip_id}.final-transcript.json",
                 batch_dir / f"{clip_id}-whisper.json",
                 batch_dir / "transcripts" / f"{clip_id}.json"]:
        if cand.exists():
            out.write_text(cand.read_text())
            return {"provenance": f"existing:{cand.name}"}
    for cand in [batch_dir / f"{clip_id}.final-transcript.txt"]:
        if cand.exists():
            out.write_text(json.dumps({"text": cand.read_text(), "words": []}, indent=1))
            return {"provenance": f"existing-text:{cand.name}"}
    out.write_text(json.dumps({"error": "no whisper CLI and no existing transcript found"}, indent=1))
    return {"provenance": "MISSING"}

def audio_telemetry(final, bed):
    # silencedetect (-vn: do not decode the video stream for an audio measure)
    r = run(["ffmpeg", "-vn", "-i", str(final), "-af",
             "silencedetect=noise=-50dB:d=0.1", "-f", "null", "-"], timeout=300)
    log = r.stderr or ""
    silences = [(float(a), float(b)) for a, b in
                re.findall(r"silence_start: ([0-9.]+).*?silence_end: ([0-9.]+)", log, re.S)]
    dur = duration(final)
    # speech onset: end of first silence if the file starts silent, else 0.0
    onset = 0.0
    for s, e in silences:
        if s <= 0.01:
            onset = e
            break
    gaps = [{"start": round(s, 3), "end": round(e, 3), "duration": round(e - s, 3)}
            for s, e in silences if e - s > 0.15]
    # astats peak (-vn: audio only)
    r2 = run(["ffmpeg", "-vn", "-i", str(final), "-af", "astats=metadata=1:reset=0",
              "-f", "null", "-"], timeout=300)
    peak = None
    m = re.search(r"Peak level dB:\s*(-?[0-9.]+)", r2.stderr or "")
    if m:
        peak = float(m.group(1))
    else:
        m = re.search(r"Overall.*?Peak level:\s*(-?[0-9.]+)", r2.stderr or "", re.S)
        if m:
            peak = float(m.group(1))
    # ebur128 integrated
    def lufs(path):
        rr = run(["ffmpeg", "-vn", "-i", str(path), "-af", "ebur128=framelog=verbose",
                  "-f", "null", "-"], timeout=300)
        mm = re.search(r"Integrated loudness:\s*\n\s*I:\s*(-?[0-9.]+)", rr.stderr or "")
        return float(mm.group(1)) if mm else None
    final_lufs = lufs(final)
    bed_lufs = lufs(bed) if bed else None
    return {
        "speech_onset_s": round(onset, 3),
        "speech_onset_ok_le_0_10s": onset <= 0.10,
        "integrated_lufs": final_lufs,
        "bed_lufs": bed_lufs,
        "bed_ducking_delta_db": (round(final_lufs - bed_lufs, 2)
                                 if final_lufs is not None and bed_lufs is not None else None),
        "peak_db": peak,
        "clipping_over_minus_0_1db": bool(peak is not None and peak > -0.1),
        "dead_air_gaps_over_0_15s": gaps,
        "duration_s": round(dur, 3),
    }

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--final", required=True)
    ap.add_argument("--batch-dir", required=True)
    ap.add_argument("--clip-id", required=True)
    ap.add_argument("--payoff", type=float, default=None)
    ap.add_argument("--bed", default=None)
    a = ap.parse_args()
    final = Path(a.final); batch = Path(a.batch_dir)
    outdir = batch / "inspect" / a.clip_id
    (outdir / "frames").mkdir(parents=True, exist_ok=True)
    dur = duration(final)
    payoff = a.payoff if a.payoff is not None else dur / 2.0
    frames = extract_frames(final, outdir, dur, payoff)
    w = whisper_json(final, outdir / f"{a.clip_id}-whisper.json", batch, a.clip_id)
    audio = audio_telemetry(final, Path(a.bed) if a.bed else None)
    (outdir / f"{a.clip_id}-audio.json").write_text(json.dumps(audio, indent=1))
    bundle = {"clip_id": a.clip_id, "final_file": final.name,
              "sha256": sha256(final), "duration_s": round(dur, 3),
              "payoff_s": payoff, "frames": frames,
              "whisper": w, "audio_file": f"{a.clip_id}-audio.json",
              "generated_at_ist": datetime.now(IST).strftime("%Y-%m-%d %H:%M:%S")}
    (outdir / "bundle.json").write_text(json.dumps(bundle, indent=1))
    print(json.dumps(bundle, indent=1))
    return 0

if __name__ == "__main__":
    sys.exit(main())
