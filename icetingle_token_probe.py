import json, os, sys, urllib.request, urllib.parse

OAUTH = os.path.expanduser("~/workspace/whop-clipping/yt-oauth.json")
CID = "UCOkQFMktUNjdjUIxjHPyjww"  # IceTingle
store = json.load(open(OAUTH))
accts = store.get("accounts", {})
print("accounts in file:", sorted(accts.keys()))
print("icetingle account present:", CID in accts)
if CID in accts:
    a = accts[CID]
    print("icetingle account keys:", sorted(a.keys()))
    print("has refresh_token:", bool(a.get("refresh_token")))
    print("has client_id:", bool(a.get("client_id")))
print("file-level client_secret present:", bool(store.get("client_secret")))
print("env YT_CLIENT_SECRET present:", bool(os.environ.get("YT_CLIENT_SECRET")))

secret = os.environ.get("YT_CLIENT_SECRET") or store.get("client_secret")
if CID not in accts:
    print("PROBE RESULT: NO_OAUTH_ACCOUNT"); sys.exit(0)
if not secret:
    print("PROBE RESULT: NO_CLIENT_SECRET (cannot attempt refresh without it)"); sys.exit(0)
acct = accts[CID]
data = urllib.parse.urlencode({
    "client_id": acct["client_id"],
    "client_secret": secret,
    "refresh_token": acct["refresh_token"],
    "grant_type": "refresh_token",
}).encode()
try:
    tok = json.load(urllib.request.urlopen(
        urllib.request.Request("https://oauth2.googleapis.com/token", data=data), timeout=30))
except urllib.error.HTTPError as e:
    body = e.read().decode()[:300]
    print("PROBE RESULT: REFRESH_FAILED http", e.code, body); sys.exit(0)
at = tok.get("access_token")
print("refresh grant: OK (access token received, len", len(at or ""), ")")
req = urllib.request.Request(
    "https://www.googleapis.com/youtube/v3/channels?part=id,snippet&mine=true",
    headers={"Authorization": f"Bearer {at}"})
try:
    ch = json.load(urllib.request.urlopen(req, timeout=30))
except urllib.error.HTTPError as e:
    print("PROBE RESULT: TOKEN_OK_BUT_API_FAILED http", e.code, e.read().decode()[:300]); sys.exit(0)
items = ch.get("items", [])
if items:
    print("channels.list mine=true ->", items[0]["id"], "|", items[0]["snippet"]["title"])
    print("PROBE RESULT: TOKEN_LIVE, identity matches" if items[0]["id"] == CID else "PROBE RESULT: TOKEN_LIVE_BUT_WRONG_CHANNEL")
else:
    print("PROBE RESULT: TOKEN_OK_BUT_NO_CHANNEL")
