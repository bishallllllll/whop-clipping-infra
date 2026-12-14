#!/usr/bin/env python3
"""Fix the shell-mangled title/description on Jp1CVC_gEK4 (Juvon 01).

The upload command passed title/description in shell double quotes, so bash
expanded $0 -> /bin/bash and $100K/$10,000 -> 00K/0,000. This script reads the
EXACT strings from the batch manifest JSON (no shell involved) and pushes them
via videos.update, preserving the video's existing categoryId.
"""
import json
import sys
import urllib.request

sys.path.insert(0, "/home/hatch/workspace/whop-clipping")
import yt_upload

VIDEO_ID = "Jp1CVC_gEK4"
MOTIVEWAVE_UC = "UC7oJuVy5P76GGvDKn9W3Nqg"
MANIFEST = "/home/hatch/workspace/whop-clipping/motivewave/batch-20261024-juvon/manifest.json"

manifest = json.load(open(MANIFEST))
items = manifest if isinstance(manifest, list) else manifest.get("clips", [])
clip = next(e for e in items if "juvon-01" in e.get("file", ""))
want_title = clip["title"]
want_desc = clip["description"]
print("WANT title:", want_title)
print("WANT desc head:", want_desc[:80])

token = yt_upload.access_token(MOTIVEWAVE_UC)
base = "https://www.googleapis.com/youtube/v3/videos"


def api(method, url, body=None):
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(url, data=data, method=method, headers={
        "Authorization": "Bearer " + token, "Content-Type": "application/json"})
    return json.load(urllib.request.urlopen(req))


before = api("GET", base + "?part=snippet&id=" + VIDEO_ID)
snippet = before["items"][0]["snippet"]
print("BEFORE title:", snippet["title"])
print("BEFORE desc head:", snippet["description"][:80])
print("BEFORE categoryId:", snippet.get("categoryId"))

body = {"id": VIDEO_ID, "snippet": {
    "title": want_title,
    "description": want_desc,
    "categoryId": snippet.get("categoryId", "22"),
}}
api("PUT", base + "?part=snippet", body)

after = api("GET", base + "?part=snippet&id=" + VIDEO_ID)
s2 = after["items"][0]["snippet"]
print("AFTER title:", s2["title"])
print("AFTER desc head:", s2["description"][:80])
ok = s2["title"] == want_title and s2["description"] == want_desc
print("FIX VERIFIED:", ok)
if not ok:
    sys.exit(1)

# Fix our own trigger record so the submit carries the correct title.
trig_path = "/home/hatch/workspace/whop-clipping/submit-outbox/Jp1CVC_gEK4.json"
trig = json.load(open(trig_path))
trig["title"] = want_title
json.dump(trig, open(trig_path, "w"), indent=1)
print("TRIGGER title fixed:", json.load(open(trig_path))["title"])
