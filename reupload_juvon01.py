#!/usr/bin/env python3
"""Re-upload Juvon 01 correctly (replaces mangled Jp1CVC_gEK4).

WHY THIS SCRIPT EXISTS: the first upload passed title/description through a
shell double-quoted command, and bash expanded $0 -> /bin/bash, $100K -> 00K,
$10,000 -> 0,000. The live video Jp1CVC_gEK4 carries that mangled title, and
videos.update is 403 (MotiveWave OAuth lacks the scope), so the fix is a fresh
upload with EXACT strings read from the manifest JSON — never through a shell.

Run foreground only. On success it prints the new videoId and verifies the
written trigger's title matches the manifest title byte-for-byte.
"""
import argparse
import json
import sys

sys.path.insert(0, "/home/hatch/workspace/whop-clipping")
import yt_upload

MANIFEST = "/home/hatch/workspace/whop-clipping/motivewave/batch-20261024-juvon/manifest.json"

manifest = json.load(open(MANIFEST))
items = manifest if isinstance(manifest, list) else manifest.get("clips", [])
clip = next(e for e in items if "juvon-01" in e.get("file", ""))

args = argparse.Namespace(
    channel="motivewave",
    campaign="juvon",
    file=clip["file"],
    title=clip["title"],
    description=clip["description"],
    tags="",
    privacy="public",
    playlist="",
    set_thumbnail="",
    video_id="",
    window_minutes=30,
    ignore_guard=False,
)
yt_upload.upload(args)

trig_dir = "/home/hatch/workspace/whop-clipping/submit-outbox"
import glob
import os
newest = max(glob.glob(os.path.join(trig_dir, "*.json")),
             key=os.path.getmtime)
trig = json.load(open(newest))
print("NEW TRIGGER:", newest)
print("TRIGGER title:", trig.get("title"))
print("WANT title:   ", clip["title"])
assert trig.get("title") == clip["title"], "TITLE MISMATCH — do not submit"
print("TITLE VERIFIED EXACT — safe to submit", trig.get("url"))
