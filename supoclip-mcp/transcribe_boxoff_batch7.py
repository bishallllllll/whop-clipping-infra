#!/usr/bin/env python3
"""Transcribe the 3 uncaptioned Boxabl Official batch-7 clips (local faster-whisper)."""
import json, os
from faster_whisper import WhisperModel

BASE = "/home/hatch/workspace/supoclip-mcp/clips-batch7"
FILES = {
    "4ee5021f-01": f"{BASE}/boxoff-cliparena-4ee5021f-01.mp4",
    "4ee5021f-02": f"{BASE}/boxoff-cliparena-4ee5021f-02.mp4",
    "4ee5021f-03": f"{BASE}/boxoff-cliparena-4ee5021f-03.mp4",
}
OUT = "/home/hatch/workspace/supoclip-mcp/boxoff-batch7-transcripts.json"

model = WhisperModel("base.en", device="cpu", compute_type="int8")
out = {}
for k, f in FILES.items():
    assert os.path.exists(f), f"missing {f}"
    segs, info = model.transcribe(f, beam_size=5)
    text = " ".join(s.text.strip() for s in segs).strip()
    out[k] = {
        "file": os.path.basename(f),
        "duration_s": round(info.duration, 1),
        "transcript": text,
    }
    print(k, "|", round(info.duration, 1), "s |", text[:220], flush=True)

with open(OUT, "w") as fh:
    json.dump(out, fh, indent=1)
print("saved", OUT, flush=True)
