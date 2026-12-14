#!/usr/bin/env python3
"""Re-authorize a channel's Google account with the YouTube Analytics scope.

The existing grants only carry youtube.upload + readonly. Analytics needs
yt-analytics.readonly, which requires the account owner to click through
Google's consent screen again — this script makes that a copy/paste step.

Flow:
  1. Run: reauth_analytics.py --channel mm|glitch|dread
  2. It prints a Google consent URL (scopes: upload + force-ssl + yt-analytics.readonly).
  3. Open the URL in a browser logged into the Google account that OWNS the channel,
     approve, and copy the `code=` value from the address bar (the localhost
     page will fail to load — that's expected, the code is in the URL).
  4. Paste the code back; the script exchanges it and updates yt-oauth.json.

Prereq: "YouTube Analytics API" must be ENABLED in the GCP project
(project-d476728c-297a-4484-b02) — Cloud Console > APIs & Services > Library.
"""
import json, os, sys, urllib.parse, urllib.request

OAUTH_FILE = os.path.expanduser("~/workspace/whop-clipping/yt-oauth.json")
CHANNELS = {
    "money-mechanics": "UCTV1C27vcdcnW_oDyfalRwg",
    "mm": "UCTV1C27vcdcnW_oDyfalRwg",
    "glitch": "UCp5Oe7JmFaclz4wkgBjIwvw",
    "dread": "UCmFeOshTkHz0uZ4WWsOt4Iw",
}
SCOPES = [
    "https://www.googleapis.com/auth/youtube.upload",
    "https://www.googleapis.com/auth/youtube.force-ssl",
    "https://www.googleapis.com/auth/yt-analytics.readonly",
]
REDIRECT = "http://localhost:8080/"

def main():
    if len(sys.argv) != 3 or sys.argv[1] != "--channel":
        sys.exit("usage: reauth_analytics.py --channel mm|glitch|dread")
    slug = sys.argv[2]
    cid = CHANNELS.get(slug, slug)
    store = json.load(open(OAUTH_FILE))
    acct = store["accounts"].get(cid)
    if not acct:
        sys.exit(f"no existing grant for {cid} — add it first")
    client_id = acct["client_id"]
    params = {
        "client_id": client_id,
        "redirect_uri": REDIRECT,
        "response_type": "code",
        "scope": " ".join(SCOPES),
        "access_type": "offline",
        "prompt": "consent",
    }
    url = "https://accounts.google.com/o/oauth2/v2/auth?" + urllib.parse.urlencode(params)
    print("Open this URL in a browser logged into the Google account that owns the channel:")
    print()
    print(url)
    print()
    code = input("Paste the code= value from the address bar: ").strip()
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
    acct["refresh_token"] = tok["refresh_token"]
    os.chmod(OAUTH_FILE, 0o600)
    json.dump(store, open(OAUTH_FILE, "w"), indent=1)
    print(f"OK — grant updated for {cid} with scopes: upload + force-ssl + yt-analytics.readonly")

if __name__ == "__main__":
    main()
