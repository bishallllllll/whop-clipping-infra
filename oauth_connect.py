#!/usr/bin/env python3
"""OAuth connect helper for new clipping channels.

Flow:
  1. python3 oauth_connect.py --url --channel-id <UC...> --name <Name>
     -> prints the Google consent URL.
  2. User opens it in a browser logged into the Google account that OWNS the
     channel, approves, and copies the `code=` value from the address bar
     (the localhost page will fail to load — that's expected).
  3. python3 oauth_connect.py --exchange --channel-id <UC...> --name <Name> --code <code>
     -> exchanges the code, stores refresh_token in yt-oauth.json keyed by channel ID.
"""
import json, os, sys, urllib.parse, urllib.request

OAUTH_FILE = os.path.expanduser("~/workspace/whop-clipping/yt-oauth.json")
SCOPES = [
    "https://www.googleapis.com/auth/youtube.upload",
    "https://www.googleapis.com/auth/youtube.readonly",
    # force-ssl added 2026-10-26: required for videos.update (SEO metadata edits).
    # Without it a re-auth returns the same readonly+upload grant and updates 403,
    # which is exactly what TrendSnip hit. ClipHustle/ClipArena already carry it.
    "https://www.googleapis.com/auth/youtube.force-ssl",
]
REDIRECT = "http://localhost:8080/"


def load():
    return json.load(open(OAUTH_FILE))


def build_url(client_id):
    params = {
        "client_id": client_id,
        "redirect_uri": REDIRECT,
        "response_type": "code",
        "scope": " ".join(SCOPES),
        "access_type": "offline",
        "prompt": "consent",
    }
    return "https://accounts.google.com/o/oauth2/v2/auth?" + urllib.parse.urlencode(params)


def main():
    args = sys.argv[1:]
    if "--url" in args:
        cid = args[args.index("--channel-id") + 1]
        store = load()
        # client_id is the same across all accounts in this project
        sample = next(iter(store["accounts"].values()))
        client_id = sample["client_id"]
        print(build_url(client_id))
    elif "--exchange" in args:
        cid = args[args.index("--channel-id") + 1]
        name = args[args.index("--name") + 1]
        code = args[args.index("--code") + 1]
        store = load()
        sample = next(iter(store["accounts"].values()))
        client_id = sample["client_id"]
        data = urllib.parse.urlencode({
            "client_id": client_id,
            "client_secret": store["client_secret"],
            "code": code,
            "redirect_uri": REDIRECT,
            "grant_type": "authorization_code",
        }).encode()
        tok = json.load(urllib.request.urlopen(
            urllib.request.Request("https://oauth2.googleapis.com/token", data=data)))
        if "refresh_token" not in tok:
            sys.exit(f"no refresh_token in response: {sorted(tok.keys())}")
        store["accounts"][cid] = {
            "channel_id": cid,
            "name": name,
            "client_id": client_id,
            "refresh_token": tok["refresh_token"],
        }
        with open(OAUTH_FILE, "w") as f:
            json.dump(store, f, indent=1)
        os.chmod(OAUTH_FILE, 0o600)
        print(f"stored grant for {name} ({cid})")
    else:
        sys.exit("usage: --url | --exchange, with --channel-id/--name/--code")


main()
