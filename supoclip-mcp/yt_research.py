#!/usr/bin/env python3
"""YouTube Data API research: top-performing titles per niche (caption standard)."""
import json, os, sys, urllib.request, urllib.parse

OAUTH_FILE = os.path.expanduser("~/workspace/whop-clipping/yt-oauth.json")
CHANNEL_ID = "UCaY1IyHrE_9A-4JugDPFDsA"  # ledgerlens (any authed channel works for search)

def access_token():
    store = json.load(open(OAUTH_FILE))
    acct = store["accounts"][CHANNEL_ID]
    secret = os.environ.get("YT_CLIENT_SECRET") or store.get("client_secret")
    data = urllib.parse.urlencode({
        "client_id": acct["client_id"], "client_secret": secret,
        "refresh_token": acct["refresh_token"], "grant_type": "refresh_token"}).encode()
    tok = json.load(urllib.request.urlopen(
        urllib.request.Request("https://oauth2.googleapis.com/token", data=data)))
    return tok["access_token"]

def search(at, q, max_results=12):
    params = urllib.parse.urlencode({
        "part": "snippet", "q": q, "type": "video", "videoDuration": "short",
        "order": "viewCount", "maxResults": max_results, "relevanceLanguage": "en"})
    req = urllib.request.Request(
        f"https://www.googleapis.com/youtube/v3/search?{params}",
        headers={"Authorization": f"Bearer {at}"})
    return json.load(urllib.request.urlopen(req))

QUERIES = {
    "fundingpips": "fundingpips funded account",
    "arena-club": "arena club card pull reaction",
    "boxabl": "boxabl casita foldable house",
}

def main():
    at = access_token()
    out = {}
    for niche, q in QUERIES.items():
        try:
            d = search(at, q)
            titles = [it["snippet"]["title"] for it in d.get("items", [])]
            out[niche] = titles
            print(f"== {niche} ({q}) ==")
            for t in titles[:8]:
                print(" -", t)
        except Exception as e:
            print(f"{niche}: ERROR {e}", file=sys.stderr)
    json.dump(out, open(os.path.expanduser("~/workspace/supoclip-mcp/yt-research-20261020.json"), "w"), indent=1)

if __name__ == "__main__":
    main()
