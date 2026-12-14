#!/usr/bin/env python3
"""Traffic-source pull: why YouTube showed the sermon clips.
Analytics API v2 via yt_upload.access_token (same pattern as collect_geography.py).
Dimensions: insightTrafficSourceType. Channel-level + top-video filters."""
import sys, json, urllib.request, urllib.parse
sys.path.insert(0, "/home/hatch/workspace/whop-clipping")
import yt_upload

BASE = "https://youtubeanalytics.googleapis.com/v2/reports?"

def query(cid, params):
    tok = yt_upload.access_token(cid)
    url = BASE + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={"Authorization": f"Bearer {tok}"})
    try:
        return json.load(urllib.request.urlopen(req))
    except Exception as e:
        body = ""
        try: body = e.read().decode()[:300]
        except Exception: pass
        return {"error": str(e), "body": body}

CH = {"seersays": "UC3itvcX6AjIhrw1KB25_ECg",
      "seedthoughts": "UCa7XlHYstlleNq8M0AieIHA",
      "cliphustle": "UCR1XKhTMUH3VbX1O9bt-Mzw"}
TOP = {"vdgNRibALAM": "seersays", "1XOynz6XtRk": "seersays",
       "9F2kVX_OiJ0": "seersays", "41p9yvVxdJ4": "seersays"}

for slug, cid in CH.items():
    r = query(cid, {"ids": f"channel=={cid}", "startDate": "2026-10-20",
                     "endDate": "2026-10-26", "metrics": "views",
                     "dimensions": "insightTrafficSourceType",
                     "sort": "-views", "maxResults": 20})
    print(f"== {slug} channel traffic source Oct 20-26 ==")
    if "rows" in r:
        tot = sum(row[1] for row in r["rows"])
        for src, v in r["rows"]:
            print(f"   {v:>6} ({100*v/tot:.1f}%)  {src}")
    else:
        print("   ", json.dumps(r)[:400])

for vid, slug in TOP.items():
    cid = CH[slug]
    r = query(cid, {"ids": f"channel=={cid}", "startDate": "2026-10-20",
                     "endDate": "2026-10-26", "metrics": "views",
                     "dimensions": "insightTrafficSourceType",
                     "filters": f"video=={vid}", "sort": "-views"})
    print(f"== video {vid} traffic source ==")
    if "rows" in r:
        tot = sum(row[1] for row in r["rows"])
        for src, v in r["rows"]:
            print(f"   {v:>6} ({100*v/tot:.1f}%)  {src}")
    else:
        print("   ", json.dumps(r)[:400])
