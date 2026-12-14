#!/usr/bin/env python3
"""Upload one fixed Bryan Loritts clip (SeedThoughts) via yt_upload directly.

Usage: python3 upload_bryan.py <clip-number>  (e.g. 08)

WHY THIS SCRIPT EXISTS: Bryan titles contain apostrophes (e.g. "You're")
and the fixed manifest descriptions carry the new hooks — passing either
through a shell-quoted command risks mangling (the 2026-10-24 Juvon $0 ->
/bin/bash incident). This driver reads the EXACT strings from the fixed
manifest JSON and calls yt_upload.upload() directly — never through a shell.

Run foreground only. On success it prints the new videoId and verifies the
written trigger's title matches the manifest title byte-for-byte.
"""
import argparse
import glob
import json
import os
import sys

sys.path.insert(0, "/home/hatch/workspace/whop-clipping")
import yt_upload

MANIFEST = "/home/hatch/workspace/whop-clipping/seedthoughts/batch-20261024-bryan-loritts/manifest.json"

num = sys.argv[1].zfill(2)
manifest = json.load(open(MANIFEST))
items = manifest if isinstance(manifest, list) else manifest.get("clips", [])
clip = next(e for e in items
            if e.get("file", "").endswith(f"bryanloritts-clip-{num}.mp4"))

args = argparse.Namespace(
    channel="seedthoughts",
    campaign="bryan-loritts-x-oceans",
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
newest = max(glob.glob(os.path.join(trig_dir, "*.json")),
             key=os.path.getmtime)
trig = json.load(open(newest))
print("NEW TRIGGER:", newest)
print("TRIGGER title:", trig.get("title"))
print("WANT title:   ", clip["title"])
assert trig.get("title") == clip["title"], "TITLE MISMATCH — do not submit"
print("TITLE VERIFIED EXACT — safe to submit", trig.get("url"))
