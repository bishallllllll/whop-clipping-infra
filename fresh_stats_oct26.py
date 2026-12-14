#!/usr/bin/env python3
"""Fresh view stats for recent ledger submissions (Oct 26-27 2026).
Uses yt_upload.access_token (cliparena channel id) + videos.list statistics.
Read-only; prints sorted table. No secrets printed."""
import json, re, sys, urllib.request
sys.path.insert(0, "/home/hatch/workspace/whop-clipping")
from yt_upload import access_token

CLIPARENA_ID = "UCcQhLwDz4aFReR8cDBg97uQ"
led = json.load(open("/home/hatch/workspace/whop-clipping/submissions-ledger.json"))
entries = led["entries"]
sel = []
for vid, e in entries.items():
    sub = str(e.get("submitted", ""))
    if sub.startswith("2026-10-26") or sub.startswith("2026-10-27"):
        sel.append((vid, e))
print(f"ledger entries dated Oct 26-27: {len(sel)}")
at = access_token(CLIPARENA_ID)
ids = [v for v, _ in sel]
stats = {}
for i in range(0, len(ids), 50):
    batch = ids[i:i + 50]
    url = ("https://www.googleapis.com/youtube/v3/videos?part=statistics,snippet&id="
           + ",".join(batch))
    req = urllib.request.Request(url, headers={"Authorization": f"Bearer {at}"})
    data = json.load(urllib.request.urlopen(req))
    for it in data.get("items", []):
        st = it.get("statistics", {})
        stats[it["id"]] = {
            "views": int(st.get("viewCount", 0)),
            "likes": int(st.get("likeCount", 0)),
            "comments": int(st.get("commentCount", 0)),
            "title": it.get("snippet", {}).get("title", ""),
        }
rows = []
for vid, e in sel:
    s = stats.get(vid, {"views": -1, "likes": -1, "comments": -1, "title": "?"})
    rows.append((s["views"], vid, e.get("channel", ""), e.get("campaign", ""),
                 e.get("title", ""), s["likes"], s["comments"]))
rows.sort(reverse=True)
tot = sum(r[0] for r in rows if r[0] >= 0)
print(f"total views across {len(rows)} clips (found {len(stats)}): {tot}")
print(f"zero-view: {sum(1 for r in rows if r[0] == 0)}, 1-199: {sum(1 for r in rows if 0 < r[0] < 200)}, 200+: {sum(1 for r in rows if r[0] >= 200)}")
for r in rows:
    print(f"{r[0]:>6}  {r[1]}  {r[2]:<14} {r[3][:28]:<28} likes={r[5]} cmt={r[6]}  {r[4][:60]}")
missing = [v for v, _ in sel if v not in stats]
if missing:
    print("NOT FOUND via API:", missing)
