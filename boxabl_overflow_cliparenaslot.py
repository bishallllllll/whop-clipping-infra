#!/usr/bin/env python3
"""Overflow slot runner: Boxabl 1b4f7ee6 -> ClipArena at ~03:12 IST Oct 27.
ClipArena rolling-24h cap (6) frees when the 03:09 Oct 26 upload rolls off.
Uploads via yt_upload.py (guard + trigger writer); submit is main-agent-only
via the hook wake on the trigger. Launched detached (setsid nohup)."""
import subprocess, sys, time
from datetime import datetime

TARGET = datetime(2026, 10, 27, 3, 12)
wait = (TARGET - datetime.now()).total_seconds()
print(f"[{datetime.now():%H:%M:%S}] sleeping {wait:.0f}s to 03:12 slot", flush=True)
if wait > 0:
    time.sleep(wait)
print(f"[{datetime.now():%H:%M:%S}] firing ClipArena upload", flush=True)
desc = "@boxabl\n\nBoxabl: Modular Homes Like Giant Legos.\n\n#Boxabl #Casita #TinyHome"
r = subprocess.run([sys.executable, "yt_upload.py",
    "--file", "supoclip-test-20261025/batch-12-finals/boxabl-final-ellie-1b4f7ee6.mp4",
    "--channel", "cliparena",
    "--title", "Boxabl: Modular Homes Like Giant Legos",
    "--description", desc,
    "--tags", "Boxabl,Casita,TinyHome",
    "--campaign", "boxabl-official"],
    cwd="/home/hatch/workspace/whop-clipping",
    capture_output=True, text=True)
print("RC:", r.returncode, flush=True)
print(r.stdout[-1500:], flush=True)
print(r.stderr[-1500:], flush=True)
print("DONE", flush=True)
