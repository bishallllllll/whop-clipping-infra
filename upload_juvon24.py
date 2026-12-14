#!/usr/bin/env python3
"""Upload one Oct 24 Juvon clip (MotiveWave) via yt_upload directly.

Usage: python3 upload_juvon24.py <clip-number> [--dry-run]  (e.g. 04)

WHY THIS SCRIPT EXISTS: Juvon titles contain $ amounts (e.g. "$700") and
the manifest descriptions carry exact text — passing either through a
shell-quoted command risks mangling (the 2026-10-24 Juvon $0 -> /bin/bash
incident). This driver reads the EXACT strings from the batch manifest JSON
and calls yt_upload.upload() directly — never through a shell. Tags come
from the manifest (comma-joined; no tag contains a comma).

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

MANIFEST = "/home/hatch/workspace/whop-clipping/motivewave/batch-20261024-juvon/manifest.json"

ap = argparse.ArgumentParser()
ap.add_argument("num")
ap.add_argument("--dry-run", action="store_true")
ap.add_argument("--ignore-guard", action="store_true",
                help="Bishal-ordered continuous run: bypass cap+spacing+pacer "
                     "(budget verified manually per clip before upload)")
a = ap.parse_args()
num = a.num.zfill(2)

manifest = json.load(open(MANIFEST))
items = manifest if isinstance(manifest, list) else manifest.get("clips", [])
clip = next(e for e in items
            if f"juvon-{num}-" in os.path.basename(e.get("file", "")))
if a.dry_run:
    print("FILE:", clip["file"])
    print("TITLE:", clip["title"])
    print("DESC:", clip["description"][:200])
    print("TAGS:", ",".join(clip.get("tags", [])))
    print("DRY RUN OK — nothing uploaded")
    sys.exit(0)

args = argparse.Namespace(
    channel="motivewave",
    campaign="juvon",
    file=clip["file"],
    title=clip["title"],
    description=clip["description"],
    tags=",".join(clip.get("tags", [])),
    privacy="public",
    playlist="",
    set_thumbnail="",
    video_id="",
    window_minutes=30,
    ignore_guard=a.ignore_guard,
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
