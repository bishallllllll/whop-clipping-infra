#!/usr/bin/env python3
"""Upload one clip via yt_upload.py (guarded path) and verify the trigger.
Usage: up.py <channel> <campaign> <file> <title> <description>"""
import subprocess, sys, os, json, glob

channel, campaign, f, title, desc = sys.argv[1:6]
cmd = ["python3", os.path.expanduser("~/workspace/whop-clipping/yt_upload.py"),
       "--channel", channel, "--campaign", campaign, "--window-minutes", "30",
       "--file", f, "--title", title, "--description", desc]
r = subprocess.run(cmd, capture_output=True, text=True, timeout=1200)
print("EXIT:", r.returncode)
print((r.stdout or "")[-1500:])
print((r.stderr or "")[-800:])
# find newest trigger
outbox = os.path.expanduser("~/workspace/whop-clipping/submit-outbox")
trig = sorted(glob.glob(outbox + "/*.json"), key=os.path.getmtime)
if trig:
    d = json.load(open(trig[-1]))
    print("NEWEST TRIGGER:", json.dumps(d))
