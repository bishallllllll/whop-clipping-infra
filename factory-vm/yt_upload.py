#!/usr/bin/env python3
"""
Direct YouTube uploader — Bishal's own GCP project (bypasses Composio's dead shared quota).
Quota: 10,000 units/day per project (~6 video inserts/day across ALL channels).

Setup: ~/workspace/whop-clipping/yt-oauth.json holds refresh_token + client_id (0600).
The client_secret is NOT stored — pass it via env YT_CLIENT_SECRET for token refresh,
or bake a long-lived approach later.

Usage:
  YT_CLIENT_SECRET='...' python3 yt_upload.py --file final.mp4 \
      --title "My Title" --description "desc" --tags a,b,c \
      --privacy unlisted --playlist <playlist_id>

Exit prints the videoId and URL on success.
"""
import argparse, json, os, sys, urllib.request, urllib.parse

OAUTH_FILE = os.path.expanduser("~/workspace/whop-clipping/yt-oauth.json")
UPLOAD_URL = "https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status"

CHANNELS = {
    "cliphustle": "UCR1XKhTMUH3VbX1O9bt-Mzw",
    "money-mechanics": "UCTV1C27vcdcnW_oDyfalRwg",
    "glitch": "UCp5Oe7JmFaclz4wkgBjIwvw",
    "dread": "UCmFeOshTkHz0uZ4WWsOt4Iw",
    "founder-codex": "UCIymj4XP5SYenXgmn2gs3Ow",
    "cliparena": "UCcQhLwDz4aFReR8cDBg97uQ",
}

def access_token(channel_id):
    store = json.load(open(OAUTH_FILE))
    acct = store["accounts"].get(channel_id)
    if not acct:
        sys.exit(f"no OAuth for channel {channel_id}")
    secret = os.environ.get("YT_CLIENT_SECRET") or store.get("client_secret")
    if not secret:
        sys.exit("no client_secret (env YT_CLIENT_SECRET or oauth file)")
    data = urllib.parse.urlencode({
        "client_id": acct["client_id"],
        "client_secret": secret,
        "refresh_token": acct["refresh_token"],
        "grant_type": "refresh_token",
    }).encode()
    tok = json.load(urllib.request.urlopen(
        urllib.request.Request("https://oauth2.googleapis.com/token", data=data)))
    return tok["access_token"]

def upload(args):
    channel_id = CHANNELS.get(args.channel, args.channel)
    at = access_token(channel_id)
    size = os.path.getsize(args.file)
    body = {
        "snippet": {
            "title": args.title,
            "description": args.description or "",
            "tags": [t.strip() for t in args.tags.split(",")] if args.tags else [],
            "categoryId": "22",
        },
        "status": {"privacyStatus": args.privacy, "selfDeclaredMadeForKids": False},
    }
    req = urllib.request.Request(
        UPLOAD_URL, data=json.dumps(body).encode(),
        headers={"Authorization": f"Bearer {at}",
                 "Content-Type": "application/json; charset=UTF-8",
                 "X-Upload-Content-Length": str(size),
                 "X-Upload-Content-Type": "video/mp4"},
        method="POST")
    resp = urllib.request.urlopen(req)
    session_url = resp.headers["Location"]
    # PUT the file (single chunk; files here are < 500MB)
    with open(args.file, "rb") as f:
        data = f.read()
    req2 = urllib.request.Request(
        session_url, data=data,
        headers={"Authorization": f"Bearer {at}",
                 "Content-Length": str(size),
                 "Content-Type": "video/mp4"},
        method="PUT")
    result = json.load(urllib.request.urlopen(req2))
    vid = result["id"]
    print(f"UPLOADED videoId={vid}")
    print(f"https://www.youtube.com/watch?v={vid}")
    if args.playlist:
        add_to_playlist(at, args.playlist, vid)

def add_to_playlist(at, playlist_id, video_id):
    body = {"snippet": {"playlistId": playlist_id,
                        "resourceId": {"kind": "youtube#video", "videoId": video_id}}}
    req = urllib.request.Request(
        "https://www.googleapis.com/youtube/v3/playlistItems?part=snippet",
        data=json.dumps(body).encode(),
        headers={"Authorization": f"Bearer {at}",
                 "Content-Type": "application/json"})
    urllib.request.urlopen(req)
    print(f"added to playlist {playlist_id}")

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--file", required=True)
    ap.add_argument("--channel", required=True,
                    help="cliphustle | money-mechanics | glitch | dread | founder-codex (or raw channel ID)")
    ap.add_argument("--title", required=True)
    ap.add_argument("--description", default="")
    ap.add_argument("--tags", default="")
    ap.add_argument("--privacy", default="public",
                    choices=["public", "unlisted", "private"])
    ap.add_argument("--playlist", default="")
    a = ap.parse_args()
    upload(a)

if __name__ == "__main__":
    main()
