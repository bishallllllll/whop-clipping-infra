#!/usr/bin/env python3
"""
YouTube OAuth helper — self-serve authorization for the factory uploader.

Google deprecated copy-paste (oob) codes, so this uses the installed-app PKCE
flow with a loopback redirect. Run it anywhere with Python 3 (host or VM); the
browser step happens on the OWNER's own machine:

  1. Script prints a Google consent URL (PKCE challenge embedded).
  2. Owner opens it in a browser, picks the Google account that owns the
     YouTube channel, approves.
  3. Google redirects to http://localhost:8080/?code=... on the owner's
     machine — the owner copies that FULL redirect URL from the address bar
     and pastes it back into the script.
  4. Script exchanges the code (+ PKCE verifier) for tokens, looks up the
     channel ID via the YouTube API, and merges the grant into yt-oauth.json
     (0600), keyed by channel ID — the exact layout yt_upload.py expects.

No secrets are ever printed. The client_secret is REQUIRED for this Desktop
client (Google rejects the token exchange without it); it is stored in the
file, which yt_upload.py reads as its refresh fallback.

Usage:
  python3 auth_youtube.py --client-id <OAUTH_CLIENT_ID> [--client-secret ...]
                          [--oauth-file ~/workspace/whop-clipping/yt-oauth.json]

Stdlib only — no pip install needed.
"""
import argparse
import base64
import getpass
import hashlib
import json
import os
import secrets
import sys
import urllib.parse
import urllib.request

AUTH_URL = "https://accounts.google.com/o/oauth2/v2/auth"
TOKEN_URL = "https://oauth2.googleapis.com/token"
CHANNELS_URL = "https://www.googleapis.com/youtube/v3/channels"
REDIRECT_URI = "http://localhost:8080"
SCOPES = ["https://www.googleapis.com/auth/youtube.upload",
          "https://www.googleapis.com/auth/youtube.readonly"]


def b64url(b: bytes) -> str:
    return base64.urlsafe_b64encode(b).decode().rstrip("=")


def post_form(url, fields):
    data = urllib.parse.urlencode(fields).encode()
    req = urllib.request.Request(url, data=data,
                                 headers={"Content-Type":
                                          "application/x-www-form-urlencoded"})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        body = e.read().decode(errors="replace")[:500]
        sys.exit(f"token request failed ({e.code}): {body}")


def main():
    ap = argparse.ArgumentParser(description="Authorize a YouTube channel for yt_upload.py")
    ap.add_argument("--client-id", required=True, help="Google OAuth Desktop client ID")
    ap.add_argument("--client-secret", default="",
                        help="OAuth client secret (REQUIRED for this Desktop client: "
                             "needed for the token exchange AND later refreshes)")
    ap.add_argument("--oauth-file", default="~/workspace/whop-clipping/yt-oauth.json")
    a = ap.parse_args()

    verifier = b64url(secrets.token_bytes(32))
    challenge = b64url(hashlib.sha256(verifier.encode()).digest())

    params = {
        "client_id": a.client_id,
        "redirect_uri": REDIRECT_URI,
        "response_type": "code",
        "scope": " ".join(SCOPES),
        "code_challenge": challenge,
        "code_challenge_method": "S256",
        "access_type": "offline",   # ensure a refresh_token is issued
        "prompt": "consent",
    }
    print("=" * 70)
    print("STEP 1: open this URL in your browser and approve with the Google")
    print("account that owns the YouTube channel:")
    print()
    print(AUTH_URL + "?" + urllib.parse.urlencode(params))
    print()
    print("=" * 70)

    pasted = input("STEP 2: paste the FULL localhost redirect URL here:\n").strip()
    query = urllib.parse.urlparse(pasted).query
    code = urllib.parse.parse_qs(query).get("code", [None])[0]
    if not code:
        sys.exit("no ?code= found in the pasted URL — copy the entire address-bar URL and retry.")
    print("code captured (not shown).")

    # This Desktop client is the confidential type: Google requires the
    # client_secret in the token exchange (PKCE alone is not enough).
    secret = a.client_secret or getpass.getpass(
        "client_secret (required for this client — from GCP console > Credentials): ").strip()
    if not secret:
        sys.exit("client_secret is required for the token exchange with this client.")

    print("Exchanging...")
    tok = post_form(TOKEN_URL, {
        "code": code,
        "client_id": a.client_id,
        "client_secret": secret,
        "code_verifier": verifier,
        "grant_type": "authorization_code",
        "redirect_uri": REDIRECT_URI,
    })
    if "refresh_token" not in tok:
        sys.exit("no refresh_token returned — re-run and make sure you picked consent (not an already-approved shortcut).")
    access_token = tok["access_token"]
    print("tokens received.")

    # Resolve the channel ID so the grant is keyed exactly like yt_upload.py expects.
    req = urllib.request.Request(
        CHANNELS_URL + "?part=id,snippet&mine=true&maxResults=1",
        headers={"Authorization": f"Bearer {access_token}"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            ch = json.load(r)
    except urllib.error.HTTPError as e:
        sys.exit(f"channel lookup failed ({e.code}): {e.read().decode(errors='replace')[:300]}")
    items = ch.get("items", [])
    if not items:
        sys.exit("no YouTube channel found on this Google account.")
    channel_id = items[0]["id"]
    title = items[0]["snippet"]["title"]
    print(f"authorized channel: {title} ({channel_id})")

    oauth_path = os.path.expanduser(a.oauth_file)
    store = {"accounts": {}}
    if os.path.exists(oauth_path):
        store = json.load(open(oauth_path))
        store.setdefault("accounts", {})
    store["accounts"][channel_id] = {
        "client_id": a.client_id,
        "refresh_token": tok["refresh_token"],
        "scope": " ".join(SCOPES),
    }
    if secret:
        store["client_secret"] = secret  # also the refresh fallback yt_upload.py reads

    os.makedirs(os.path.dirname(oauth_path), exist_ok=True)
    with open(oauth_path, "w") as f:
        json.dump(store, f, indent=1)
    os.chmod(oauth_path, 0o600)
    print(f"saved to {oauth_path} (0600). Existing accounts preserved: "
          f"{len(store['accounts'])} total.")


if __name__ == "__main__":
    main()
