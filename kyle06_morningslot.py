#!/usr/bin/env python3
"""Morning slot runner: Kyle stockpile clip 06 -> Founder Codex at ~06:31 IST Oct 27.
Founder Codex rolling-24h cap (6) frees when the 06:28 Oct 26 upload rolls off.
Clip 06 moment_check verdict CLEAR (start 1061, dur 36). Description follows the
shipped-Kyle pattern (coaching line + Credit: Kyle Kirshner + hashtags).
Uploads via yt_upload.py (guard + trigger writer); submit is main-agent-only
via the hook wake on the trigger. Launched detached (setsid nohup)."""
import subprocess, sys, time
from datetime import datetime

TARGET = datetime(2026, 10, 27, 6, 31)
wait = (TARGET - datetime.now()).total_seconds()
print(f"[{datetime.now():%H:%M:%S}] sleeping {wait:.0f}s to 06:31 slot", flush=True)
if wait > 0:
    time.sleep(wait)
print(f"[{datetime.now():%H:%M:%S}] firing Founder Codex upload", flush=True)
desc = ("50\u201360% of the time a returned product is 100% working \u2014 his warehouse "
        "worker finds most returns not even out of the packaging. Kyle Kirshner on "
        "Amazon FBA and entrepreneurship.\n\nCheck out Kyle's 1:1 Coaching Program\n\n"
        "Credit: Kyle Kirshner\n#KyleKirshner #Entrepreneur #AmazonFBA")
r = subprocess.run([sys.executable, "yt_upload.py",
    "--file", "founder-codex/batch-20261025-kyle-stockpile/kylekirshner-clip-06.mp4",
    "--channel", "founder-codex",
    "--title", "50\u201360% of Amazon Returns Aren't Even Broken",
    "--description", desc,
    "--tags", "Kyle Kirshner,Amazon FBA,entrepreneur,ecommerce,business",
    "--campaign", "kylekirshner"],
    cwd="/home/hatch/workspace/whop-clipping",
    capture_output=True, text=True)
print("RC:", r.returncode, flush=True)
print(r.stdout[-1500:], flush=True)
print(r.stderr[-1500:], flush=True)
print("DONE", flush=True)
