#!/usr/bin/env python3
"""Count uploads per channel in IST calendar-day and trailing-24h windows via Data API.
Usage: check_uploads.py <channel_id> [<channel_id> ...]"""
import json, os, sys, urllib.request, urllib.parse, datetime

OAUTH_FILE = os.path.expanduser("~/workspace/whop-clipping/yt-oauth.json")

def access_token(channel_id):
    store = json.load(open(OAUTH_FILE))
    acct = store["accounts"].get(channel_id)
    if not acct:
        sys.exit(f"no OAuth for channel {channel_id}")
    secret = os.environ.get("YT_CLIENT_SECRET") or store.get("client_secret")
    data = urllib.parse.urlencode({
        "client_id": acct["client_id"], "client_secret": secret,
        "refresh_token": acct["refresh_token"], "grant_type": "refresh_token"}).encode()
    tok = json.load(urllib.request.urlopen(
        urllib.request.Request("https://oauth2.googleapis.com/token", data=data)))
    return tok["access_token"]

def api(at, path, params):
    q = urllib.parse.urlencode(params)
    req = urllib.request.Request(f"https://www.googleapis.com/youtube/v3/{path}?{q}",
                                 headers={"Authorization": f"Bearer {at}"})
    return json.load(urllib.request.urlopen(req))

def uploads_in_window(at, channel_id, after_rfc, before_rfc):
    uploads_pl = "UU" + channel_id[2:]
    items, token = [], None
    while True:
        p = {"part": "snippet,contentDetails", "playlistId": uploads_pl,
             "maxResults": 50, "pageToken": token} if token else \
            {"part": "snippet,contentDetails", "playlistId": uploads_pl, "maxResults": 50}
        d = api(at, "playlistItems", p)
        for it in d.get("items", []):
            pub = it["contentDetails"]["videoPublishedAt"]
            if pub >= after_rfc and pub < before_rfc:
                items.append((pub, it["snippet"]["title"][:60]))
            elif pub < after_rfc:
                break
        else:
            token = d.get("nextPageToken")
            if token and len(items) < 200:
                continue
            token = None
        if not token:
            break
    return items

def main():
    now_utc = datetime.datetime.now(datetime.timezone.utc)
    ist = datetime.timezone(datetime.timedelta(hours=5, minutes=30))
    now_ist = now_utc.astimezone(ist)
    day_start_ist = now_ist.replace(hour=0, minute=0, second=0, microsecond=0)
    day_start_utc = day_start_ist.astimezone(datetime.timezone.utc)
    after = day_start_utc.strftime("%Y-%m-%dT%H:%M:%SZ")
    before = now_utc.strftime("%Y-%m-%dT%H:%M:%SZ")
    trail_after = (now_utc - datetime.timedelta(hours=24)).strftime("%Y-%m-%dT%H:%M:%SZ")
    out = {}
    for cid in sys.argv[1:]:
        try:
            at = access_token(cid)
            today = uploads_in_window(at, cid, after, before)
            trail = uploads_in_window(at, cid, trail_after, before)
            out[cid] = {"today_ist": len(today), "trailing_24h": len(trail),
                        "today_titles": [t for _, t in today]}
            print(f"{cid}: today_ist={len(today)} trailing_24h={len(trail)}")
            for pub, t in today:
                print(f"   {pub}  {t}")
        except Exception as e:
            out[cid] = {"error": str(e)}
            print(f"{cid}: ERROR {e}")
    print(json.dumps(out, indent=1))

if __name__ == "__main__":
    main()
