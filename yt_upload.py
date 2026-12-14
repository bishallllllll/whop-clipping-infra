#!/usr/bin/env python3
"""
Direct YouTube uploader — Bishal's own GCP project (bypasses Composio's dead shared quota).
Quota: Video Uploads bucket 100 inserts/day per project (confirmed 2026-10-16, exhausted 2026-10-21, resets midnight Pacific = 12:30 IST PDT / 13:30 IST PST); general endpoints 10,000 units/day. Per-channel uploadLimitExceeded is separate, threshold unpublished. (Header corrected 2026-10-28 forensic audit; old '~6 inserts/day' claim was stale.)

Setup: ~/workspace/whop-clipping/yt-oauth.json holds refresh_token + client_id (0600).
The client_secret is NOT stored — pass it via env YT_CLIENT_SECRET for token refresh,
or bake a long-lived approach later.

Usage:
  YT_CLIENT_SECRET='...' python3 yt_upload.py --file final.mp4 \
      --title "My Title" --description "desc" --tags a,b,c \
      --privacy unlisted --playlist <playlist_id>

Exit prints the videoId and URL on success.
"""
import argparse, json, os, re, sys, urllib.request, urllib.parse
from datetime import datetime, timezone, timedelta

OAUTH_FILE = os.environ.get("YT_OAUTH_FILE", os.path.expanduser("~/workspace/whop-clipping/yt-oauth.json"))
UPLOAD_URL = "https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status"
SUBMIT_OUTBOX = os.path.expanduser("~/workspace/whop-clipping/submit-outbox")
CAPS_FILE = os.path.expanduser("~/workspace/whop-clipping/upload-caps.json")
GUARD_LOG = os.path.expanduser("~/workspace/whop-clipping/upload-guard-log.json")
CAMPAIGN_MAP_FILE = os.path.expanduser("~/workspace/whop-clipping/channel-campaign-map.json")
# EYK channel upload logs (date-level, used only for the calendar-day cap)
EYK_LOGS = {
    "money-mechanics": os.path.expanduser("~/workspace/earn-your-keep/upload-log.csv"),
    "dread": os.path.expanduser("~/workspace/dread/upload-log.csv"),
    "glitch": os.path.expanduser("~/workspace/ai-news/upload-log.csv"),
}
IST = timezone(timedelta(hours=5, minutes=30))

CHANNELS = {
    "cliphustle": "UCR1XKhTMUH3VbX1O9bt-Mzw",
    "money-mechanics": "UCTV1C27vcdcnW_oDyfalRwg",
    "glitch": "UCp5Oe7JmFaclz4wkgBjIwvw",
    "dread": "UCmFeOshTkHz0uZ4WWsOt4Iw",
    "founder-codex": "UCIymj4XP5SYenXgmn2gs3Ow",
    "cliparena": "UCcQhLwDz4aFReR8cDBg97uQ",
    "seersays": "UC3itvcX6AjIhrw1KB25_ECg",
    "pixelplays": "UC0c-KeITm4FA0ELBoBV76nQ",
    "lootlocker": "UCPACZPlsXB3lwyxl8nP9s-w",
    "seedthoughts": "UCa7XlHYstlleNq8M0AieIHA",
    "mindbloom": "UCUvrMqkaR2CBrzFldJbJ_9g",
    "clipcrave": "UC1S0WVdb8QK_l-Ca0NAptrg",
    "trendsnip": "UCKH0lOphhN9ZXgMA7rTHAGw",
    "ripvault": "UCkRpTx1wJ767vZrkloUW4tQ",
    "repcircuit": "UCbcCBJeBbaWtOluZRQ7AxrA",
    "motivewave": "UC7oJuVy5P76GGvDKn9W3Nqg",
    "ledgerlens": "UCaY1IyHrE_9A-4JugDPFDsA",
    "empires-fall": "UCoPDihKmqAC7fJr2i8Rp5fg",
    "fortnite-money-roll-clips": "UC-l_p-r9QOFxt7YkVWNC4ZQ",
    "icetingle": "UCOkQFMktUNjdjUIxjHPyjww",
}

def set_thumbnail(channel_id, video_id, path):
    """Upload a custom thumbnail via thumbnails.set (API path — verified 2026-10-20)."""
    at = access_token(channel_id)
    ext = os.path.splitext(path)[1].lower()
    ctype = "image/png" if ext == ".png" else "image/jpeg"
    data = open(path, "rb").read()
    req = urllib.request.Request(
        f"https://www.googleapis.com/upload/youtube/v3/thumbnails/set?videoId={video_id}&uploadType=media",
        data=data, method="POST",
        headers={"Authorization": f"Bearer {at}", "Content-Type": ctype})
    resp = json.load(urllib.request.urlopen(req))
    return resp.get("items", [{}])[0] if resp else {}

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

# Old outbox JSONs used "Channel Name (@handle)" instead of the uploader slug.
_CHANNEL_NORMALIZE = {
    "ClipCraveClips (@clipcraveclips-i1z)": "clipcrave",
    "ClipArena (@cliparena-x2c)": "cliparena",
}
# Canonical channel alias table (2026-10-28 Retention-First): keyed by the
# normalized form (lowercase, spaces/underscores -> hyphens, @ stripped).
_CHANNEL_ALIASES = {
    "clipcraveclips": "clipcrave", "trendsnipp": "trendsnip", "mindboom": "mindbloom",
    "foundercodex": "founder-codex",
    "pixelpay": "pixelplays", "forgegui-clips": "lootlocker", "lootlocker-clips": "lootlocker",
    "blind-box-hunt": "motivewave", "reuben-geimah-clips": "repcircuit",
    "reuben-a-geimah": "repcircuit", "fortnite-money-roll-clips": "fortnite-money-roll-clips",
    "seedthoughts": "seedthoughts", "founder-codex": "founder-codex",
    "money-mechanics": "money-mechanics", "empires-fall": "empires-fall",
    "ledgerlens": "ledgerlens", "cliparena": "cliparena", "cliphustle": "cliphustle",
    "seersays": "seersays", "clipcrave": "clipcrave", "trendsnip": "trendsnip",
    "mindbloom": "mindbloom", "pixelplays": "pixelplays", "motivewave": "motivewave",
    "repcircuit": "repcircuit", "ripvault": "ripvault",
}

def _norm_channel(ch):
    # Raw channel IDs are case-sensitive: never lowercase them (a lowercased
    # ID matches nothing and silently bypasses the guard — proven 2026-10-28
    # by guard_check(raw Founder Codex ID) returning None while the slug
    # correctly spacing-blocked).
    if isinstance(ch, str) and len(ch) >= 24 and ch[:2] in ("UC", "uc", "Uc", "uC"):
        return ch
    if ch in _CHANNEL_NORMALIZE:
        return _CHANNEL_NORMALIZE[ch]
    if ch is None:
        return ch
    norm = re.sub(r"[^a-z0-9]+", "-", str(ch).lower()).strip("-")
    # Strip a trailing handle suffix like "-x2c" / "-m7d" only when the base is a known slug
    if norm in _CHANNEL_ALIASES:
        return _CHANNEL_ALIASES[norm]
    return norm

def _parse_ist(ts):
    for fmt in ("%Y-%m-%d %H:%M", "%Y-%m-%d %H:%M:%S"):
        try:
            return datetime.strptime(ts, fmt).replace(tzinfo=IST)
        except Exception:
            continue
    return None

def _guard_history():
    """Past uploads as (channel_id, datetime_IST, time_known) tuples.
    REBUILD 2026-10-28: guard history is keyed by raw channel_id, never slug.

    Sources: upload-guard-log.json (appended by this script on every success),
    submit-outbox JSONs (all four dirs, full timestamps), and EYK channel
    upload-log.csv files (date-level only — used for the calendar-day cap).
    """
    hist = []
    seen = set()  # (channel_id, video_id) — seed entries exist in both guard log and outbox dirs
    def _add(ch, dt, known, vid):
        cid = channel_id_for(ch)
        key = (cid, vid)
        if key in seen:
            return
        seen.add(key)
        hist.append((cid, dt, known))
    try:
        gl = json.load(open(GUARD_LOG))
    except Exception:
        gl = []
    for e in gl:
        try:
            dt = _parse_ist(e["uploaded_at_ist"])
            if dt and e.get("channel"):
                _add(e["channel"], dt, True, e.get("video_id"))
        except Exception:
            continue
    for d in ("", "submitted", "duplicates-archived", "expired"):
        dpath = os.path.join(SUBMIT_OUTBOX, d)
        if not os.path.isdir(dpath):
            continue
        for fn in os.listdir(dpath):
            if not fn.endswith(".json"):
                continue
            try:
                t = json.load(open(os.path.join(dpath, fn)))
                if t.get("channel") and t.get("uploaded_at_ist"):
                    dt = _parse_ist(t["uploaded_at_ist"])
                    if dt:
                        _add(t["channel"], dt, True, t.get("video_id"))
            except Exception:
                continue
    # The hook archives expired triggers to ~/workspace/whop-clipping/expired/
    # (NOT submit-outbox/expired/) — read it too or history undercounts.
    hooked_expired = os.path.expanduser("~/workspace/whop-clipping/expired")
    if os.path.isdir(hooked_expired):
        for fn in os.listdir(hooked_expired):
            if not fn.endswith(".json"):
                continue
            try:
                t = json.load(open(os.path.join(hooked_expired, fn)))
                if t.get("channel") and t.get("uploaded_at_ist"):
                    dt = _parse_ist(t["uploaded_at_ist"])
                    if dt:
                        _add(t["channel"], dt, True, t.get("video_id"))
            except Exception:
                continue
    for slug, path in EYK_LOGS.items():
        if not os.path.isfile(path):
            continue
        try:
            import csv
            with open(path) as f:
                for row in csv.DictReader(f):
                    if row.get("videoId") and (row.get("status") or "").lower() in ("published", "shorts-uploaded", "uploaded"):
                        try:
                            d = datetime.strptime(row["date"], "%Y-%m-%d").replace(tzinfo=IST)
                            _add(slug, d, False, row.get("videoId"))
                        except Exception:
                            continue
        except Exception:
            continue
    return hist

def guard_check(channel):
    """Enforce per-channel daily cap + min spacing. Returns None if OK, else a reason string."""
    # Derive the raw ID from the ORIGINAL input first: slugifying a raw ID
    # first (via _norm_channel) destroys its case and the ID lookup fails.
    cid = channel_id_for(channel)
    channel = _slug_for(cid) if cid in CHANNELS.values() else _slug_for(_norm_channel(channel))
    try:
        caps = json.load(open(CAPS_FILE))
    except Exception:
        return None  # no caps file -> no guard
    cfg = caps.get(channel) or caps.get("default") or {"daily_max": 10, "min_spacing_min": 30}
    dmax = cfg.get("daily_max", 10)
    spacing = cfg.get("min_spacing_min", 30)
    now = datetime.now(IST)
    hist = [(dt, known) for (ch, dt, known) in _guard_history() if ch == cid]
    today = [(dt, k) for (dt, k) in hist if dt.date() == now.date()]
    if len(today) >= dmax:
        return f"GUARD_BLOCK: {channel} daily cap reached ({len(today)}/{dmax} uploads today IST)"
    trailing = [(dt, k) for (dt, k) in hist if (now - dt) < timedelta(hours=24)]
    if len(trailing) >= dmax:
        return f"GUARD_BLOCK: {channel} rolling-24h cap reached ({len(trailing)}/{dmax} in last 24h)"
    timed = [dt for (dt, k) in hist if k]
    if timed:
        latest = max(timed)
        gap = (now - latest).total_seconds() / 60
        if gap < spacing:
            return f"GUARD_BLOCK: {channel} spacing — last upload {int(gap)}m ago, need {spacing}m"
    return None

# Channels that are NOT Whop clipping channels (EYK etc.) — no campaign,
# no submit trigger, no pacer. Every other known channel is a Whop channel.
NON_WHOP_CHANNELS = {"glitch", "dread", "money-mechanics", "empires-fall", "icetingle"}
MAX_OPEN_SUBMIT_WINDOWS = 2

def channel_id_for(ch):
    """Raw YouTube channel_id for a slug, alias, or raw ID (rebuild 2026-10-28,
    ID-case fix 2026-10-28). Guard-log queries must use this, never a slug."""
    if isinstance(ch, str):
        # Canonical ID first, case-insensitive (legacy lowercase IDs exist).
        for _cid in CHANNELS.values():
            if _cid.lower() == ch.lower():
                return _cid
    slug = _slug_for(_norm_channel(ch)) if ch else ch
    if slug in CHANNELS:
        return CHANNELS[slug]
    if isinstance(ch, str) and ch[:2].upper() == "UC":
        return ch
    return slug

def _guard_cid(entry):
    """Raw channel_id for a guard-log entry: channel_id field wins, then
    slug->ID via CHANNELS. Returns None when it cannot be normalised to UC..."""
    if isinstance(entry, dict):
        for _f in ("channel_id", "channel"):
            _v = entry.get(_f)
            if isinstance(_v, str):
                for _cid in CHANNELS.values():
                    if _cid.lower() == _v.lower():
                        return _cid
        ch = entry.get("channel")
        slug = _slug_for(_norm_channel(ch)) if ch else None
        if slug in CHANNELS:
            return CHANNELS[slug]
    return None

def _slug_for(channel):
    if channel in CHANNELS:
        return channel
    for slug, cid in CHANNELS.items():
        if isinstance(channel, str) and cid.lower() == channel.lower():
            return slug
    return channel

def is_whop_channel(channel):
    return _slug_for(channel) not in NON_WHOP_CHANNELS

def pacer_check(channel):
    """Upload pacer (2026-10-22 fix, PER-CHANNEL fix 2026-10-26): a Whop upload
    may fire only while fewer than MAX_OPEN_SUBMIT_WINDOWS clips FOR THIS
    CHANNEL are still inside their open submit windows. The 30-min rule is
    per channel: an open window on channel A must NEVER block an upload on
    channel B. (Pre-fix bug: the scan counted every channel's triggers, so
    one upload paused the whole fleet.) Per-channel spacing (30 min) already
    guarantees at most 1 open window per channel, so this is a safety net,
    not a fleet-wide choke point."""
    if not is_whop_channel(channel):
        return None
    try:
        now = datetime.now(IST)
        want = _slug_for(channel)
        open_count = 0
        for name in os.listdir(SUBMIT_OUTBOX):
            if not name.endswith(".json"):
                continue
            try:
                d = json.load(open(os.path.join(SUBMIT_OUTBOX, name)))
            except Exception:
                continue
            if _slug_for(d.get("channel")) != want:
                continue  # another channel's window never blocks this channel
            up = _parse_ist(d.get("uploaded_at_ist", "") or "")
            if up is None:
                continue
            win = d.get("window_minutes") or 30
            try:
                win = int(win)
            except Exception:
                win = 30
            age_min = (now - up).total_seconds() / 60
            if 0 <= age_min < win:
                open_count += 1
        if open_count >= MAX_OPEN_SUBMIT_WINDOWS:
            return (f"PACER_BLOCK: {open_count} clips still inside open submit windows "
                    f"(max {MAX_OPEN_SUBMIT_WINDOWS}) — submit those first, then upload")
    except FileNotFoundError:
        return None
    except Exception as e:
        print(f"WARNING: pacer check failed: {e}", file=sys.stderr)
    return None

def _campaign_key(value):
    return re.sub(r"[^a-z0-9]", "", str(value or "").lower())

# Canonical campaign alias table (2026-10-28 Retention-First). Keys are
# _campaign_key() forms (lowercase alphanumerics only). Short CLI slugs and
# every fragmented ledger spelling found in the audit resolve to one slug.
CAMPAIGN_ALIASES = {
    "boxabl": "boxabl-official", "boxablofficial": "boxabl-official",
    "boxablofficialclipping": "boxabl-official",
    "kylekirshner": "kyle-kirshner", "kylekirshnerclipping": "kyle-kirshner",
    "antoinesallis": "antoine-sallis", "antoinesallisclipping": "antoine-sallis",
    "bobbychandler": "bobby-chandler-x-oceans",
    "bobbychandlerxoceans": "bobby-chandler-x-oceans",
    "bobbychandlerxoceanscom": "bobby-chandler-x-oceans",
    "bobbychandlerclipping": "bobby-chandler-x-oceans",
    "bryanloritts": "bryan-loritts-x-oceans",
    "bryanlorittsxoceans": "bryan-loritts-x-oceans",
    "bryanlorittsxoceanscom": "bryan-loritts-x-oceans",
    "2bears": "2-bears-1-cave", "2bears1cave": "2-bears-1-cave",
    "2bears1caveclipping": "2-bears-1-cave",
    "bilf": "bilf-podcast", "bilfpodcast": "bilf-podcast",
    "clipfarmsolved": "clipfarm-solved-manson",
    "clipfarmsolvedmanson": "clipfarm-solved-manson",
    "clipfarmxsolvedwmansan": "clipfarm-solved-manson",
    "solvedmanson": "clipfarm-solved-manson",
    "mrpa": "mr-pa", "mrpacipping": "mr-pa", "mrpaclipping": "mr-pa",
    "jacobnachinson": "jacob-nachinson",
    "reuben": "reuben-a-geimah", "reubengeimah": "reuben-a-geimah",
    "reubenageimah": "reuben-a-geimah",
    "fortnitemoneyroll": "fortnite-money-roll",
    "fortnitemoneyrollclips": "fortnite-money-roll",
    "donbenitez": "don-benitez-raids", "donraids": "don-benitez-raids",
    "fundingpips": "fundingpips", "fundingpipscampaign": "fundingpips",
    "tdctrades": "tdctrades", "tdctradesfinsihededits": "tdctrades",
    "arenaclub": "arena-club", "arenaclubxclipfarm": "arena-club",
    "juvon": "juvon", "juvonclips": "juvon",
    "clash": "clash-x-hoh", "clashxhoh": "clash-x-hoh", "clashxhohclipping": "clash-x-hoh",
    "pleaselikeme": "please-like-me", "pleaselikemetvshow": "please-like-me",
    "boxablxasg": "boxabl-x-asg",
    "gymmolly": "gym-molly", "bucketgolf": "bucket-golf",
    "itspersonalpodcast": "its-personal-podcast",
    "forgegui": "forgegui", "forgeguiclippingroblox": "forgegui",
}

def resolve_campaign_slug(campaign):
    """Resolve any CLI slug, map slug, or fragmented ledger name to the canonical map slug, or None."""
    if not campaign:
        return None
    key = _campaign_key(campaign)
    if key in CAMPAIGN_ALIASES:
        return CAMPAIGN_ALIASES[key]
    try:
        cmap = json.load(open(CAMPAIGN_MAP_FILE))
    except Exception:
        return None
    for slug, c in (cmap.get("campaigns") or {}).items():
        if key in {_campaign_key(slug), _campaign_key(c.get("name"))}:
            return slug
    return None

def campaign_budget_check(campaign):
    """Fail-closed budget check (2026-10-28 Retention-First).
    Resolves aliases first, then blocks: unknown campaigns, dead /
    not-accepting campaigns, $0 budgets, and gated/verify campaigns
    (HOLD until verification/access is cleared). Live/thin/joined/vetted
    campaigns are allowed; vetted/joined/brief-read get a warning only."""
    if not campaign:
        return None
    try:
        cmap = json.load(open(CAMPAIGN_MAP_FILE))
    except Exception as e:
        print(f"WARNING: campaign map read failed: {e}", file=sys.stderr)
        return None
    slug = resolve_campaign_slug(campaign)
    if slug is None:
        return (f"BUDGET_BLOCK: campaign {campaign!r} is unknown (not in map, no alias) — "
                "fail-closed: add it to the map with its campaign ID before uploading")
    c = (cmap.get("campaigns") or {}).get(slug) or {}
    status = str(c.get("status") or "").lower()
    remaining = c.get("budget_left_usd")
    if status in ("dead", "not-accepting"):
        return (f"BUDGET_BLOCK: campaign {slug} is {status} "
                f"(budget remaining ${remaining}); uploads and submissions are stopped")
    if status in ("gated", "verify"):
        return (f"BUDGET_BLOCK: campaign {slug} is {status} — HOLD until verification/access "
                "is cleared; produce to local ready-queue only")
    try:
        if remaining is not None and float(remaining) <= 0:
            return (f"BUDGET_BLOCK: campaign {slug} has $0 budget remaining; "
                    "uploads and submissions are stopped")
    except Exception:
        pass
    if status in ("vetted", "joined", "brief-read"):
        print(f"WARNING: campaign {slug} is {status}, not live — check join/access before submitting", file=sys.stderr)
    return None

def guard_record(channel, video_id, campaign=None, title=None, privacy=None):
    """Append this upload to the guard log (called after a successful upload).
    Atomic write (tempfile + os.replace) so two uploads finishing together cannot
    overwrite each other. Extra fields are backward compatible: old readers ignore them."""
    try:
        gl = []
        if os.path.isfile(GUARD_LOG):
            gl = json.load(open(GUARD_LOG))
        entry = {"channel": channel, "channel_id": channel_id_for(channel), "video_id": video_id,
                 "uploaded_at_ist": datetime.now(IST).strftime("%Y-%m-%d %H:%M")}
        if campaign:
            entry["campaign"] = campaign
        if title:
            entry["title"] = title
        if privacy:
            entry["privacy"] = privacy
        gl.append(entry)
        tmp = GUARD_LOG + ".tmp"
        with open(tmp, "w") as f:
            json.dump(gl, f, indent=1)
        os.replace(tmp, GUARD_LOG)
    except Exception as e:
        print(f"WARNING: guard-log write failed: {e}", file=sys.stderr)

def verify_video(at, video_id):
    """Best-effort videos.list check after upload. Returns dict or None.
    A failed verification never kills the submit trigger — the video is live
    and the submit path must survive — it only adds a warning."""
    try:
        req = urllib.request.Request(
            f"https://www.googleapis.com/youtube/v3/videos?part=snippet,status&id={video_id}",
            headers={"Authorization": f"Bearer {at}"})
        data = json.load(urllib.request.urlopen(req))
        items = data.get("items") or []
        if not items:
            print(f"WARNING: videos.list returned no item for {video_id}", file=sys.stderr)
            return None
        return items[0]
    except Exception as e:
        print(f"WARNING: videos.list verification failed for {video_id}: {e}", file=sys.stderr)
        return None

def upload(args):
    channel_id = CHANNELS.get(args.channel, args.channel)
    # Whop channels MUST name a campaign (2026-10-22 fix): no campaign = no
    # submit trigger = an upload Whop never hears about. Fail before uploading.
    if is_whop_channel(args.channel) and not getattr(args, "campaign", None):
        print("CAMPAIGN_REQUIRED: Whop channel uploads must pass --campaign <slug> "
              "(the submit trigger is written from it). Refusing to upload.")
        sys.exit(4)
    if not getattr(args, "ignore_guard", False):
        reason = guard_check(args.channel)
        if not reason:
            reason = campaign_budget_check(getattr(args, "campaign", None))
        if not reason:
            reason = pacer_check(args.channel)
        if reason:
            print(reason)
            sys.exit(3)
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
    verified = verify_video(at, vid)
    if verified:
        st = verified.get("status") or {}
        print(f"verified: privacy={st.get('privacyStatus')} upload={st.get('uploadStatus')} processing={st.get('processingStatus')}")
    guard_record(_slug_for(channel_id_for(args.channel)), vid,  # ID-safe: _norm_channel lowercases + hyphenates raw IDs, corrupting the log
                 campaign=getattr(args, "campaign", None), title=args.title, privacy=args.privacy)
    # Auto-write submit outbox trigger (cannot be skipped/delayed by worker)
    if getattr(args, "campaign", None):
        try:
            os.makedirs(SUBMIT_OUTBOX, exist_ok=True)
            now_ist = datetime.now(IST).strftime("%Y-%m-%d %H:%M")
            trigger = {
                "video_id": vid,
                "url": f"https://www.youtube.com/watch?v={vid}",
                "title": args.title,
                "campaign": args.campaign,
                "channel": args.channel,
                "uploaded_at_ist": now_ist,
                "window_minutes": getattr(args, "window_minutes", None) or 30,
            }
            with open(os.path.join(SUBMIT_OUTBOX, f"{vid}.json"), "w") as f:
                json.dump(trigger, f, indent=1)
            print(f"outbox trigger written: {vid}.json")
        except Exception as e:
            print(f"WARNING: outbox write failed: {e}", file=sys.stderr)
    # Playlist LAST and failure-tolerant: a playlist error must never kill the submit trigger above.
    if args.playlist:
        try:
            add_to_playlist(at, args.playlist, vid)
        except Exception as e:
            print(f"WARNING: playlist add failed for {vid}: {e} (video and trigger are still live)", file=sys.stderr)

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
    ap.add_argument("--file", default="")
    ap.add_argument("--channel", required=True,
                    help="cliphustle | money-mechanics | glitch | dread | founder-codex (or raw channel ID)")
    ap.add_argument("--title", default="")
    ap.add_argument("--description", default="")
    ap.add_argument("--tags", default="")
    ap.add_argument("--privacy", default="public",
                    choices=["public", "unlisted", "private"])
    ap.add_argument("--playlist", default="")
    ap.add_argument("--campaign", default="",
                    help="Whop campaign slug (e.g. boxabl, kylekirshner) — triggers auto outbox write")
    ap.add_argument("--window-minutes", type=int, default=30,
                    help="Whop submit window in minutes (default 30 — platform-wide, proven 2026-10-22)")
    ap.add_argument("--set-thumbnail", default="",
                    help="thumbnail image path — with --video-id, sets it and exits (no upload)")
    ap.add_argument("--video-id", default="")
    ap.add_argument("--ignore-guard", action="store_true",
                    help="bypass the per-channel daily cap + spacing guard (main agent only)")
    a = ap.parse_args()
    if a.set_thumbnail:
        cid = CHANNELS.get(a.channel, a.channel)
        item = set_thumbnail(cid, a.video_id, a.set_thumbnail)
        print(f"thumbnail set for {a.video_id}: {item.get('default', {}).get('url', 'ok')}")
        return
    upload(a)

if __name__ == "__main__":
    main()
