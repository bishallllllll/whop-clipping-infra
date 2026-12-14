#!/usr/bin/env python3
"""
Campaign requirements checker (built 2026-10-23, Bishal's order).

Verifies the machine-checkable campaign rules from
campaign-requirements-checklist.md against LIVE YouTube metadata for every
submitted clip in submissions-ledger.json, using the house GCP OAuth store
(yt_upload.access_token). Rules live in requirements-rules.json.

Checks per campaign (as encoded there): required description strings,
title/description mentions, minimum duration, no-emoji. Studio-only and
off-platform requirements (bio Links sections, pinned-comment pin state,
toggles, Discord joins, IG bio) cannot be read via the YouTube API — they
are tracked as manual_items and surfaced when open or stale (>14 days
since last_verified), never silently dropped.

Output (stdout):
  REQUIREMENTS_OK                       — nothing new, nothing open
  NEW_VIOLATION / STANDING_VIOLATION    — video_id, campaign, rule, detail
  NEW_WARNING / STANDING_WARNING        — soft-rule misses
  MANUAL_OPEN / MANUAL_STALE            — manual items needing a human
  INFO                                  — weak signals (channel About text)
State (dedupe) in requirements-check-state.json: a violation is NEW once,
then STANDING on later runs. Fixing a video clears it from both.
Exit code is always 0 unless the run itself failed (API/auth), then 2.
"""
import json, os, re, sys, urllib.request, urllib.parse
from datetime import datetime, timezone, timedelta

BASE = os.path.expanduser("~/workspace/whop-clipping")
IST = timezone(timedelta(hours=5, minutes=30))
sys.path.insert(0, BASE)
import yt_upload  # house OAuth + channel map

LIVE_STATUSES = ("Pending", "Approved", "Submitted-unverified")
EMOJI_RE = re.compile(
    "[\U0001F000-\U0001FAFF\U00002600-\U000027BF\U0001F1E6-\U0001F1FF️]")


def load(name, default):
    p = os.path.join(BASE, name)
    if os.path.exists(p):
        return json.load(open(p))
    return default


def norm(name):
    return re.sub(r"[^a-z0-9]", "", (name or "").lower())


def video_id_of(entry):
    vid = entry.get("video_id")
    if vid:
        return vid
    url = entry.get("url") or ""
    m = re.search(r"(?:watch\?v=|youtu\.be/|shorts/)([A-Za-z0-9_-]{11})", url)
    return m.group(1) if m else None


def parse_duration(iso):
    m = re.fullmatch(r"PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", iso or "")
    if not m:
        return None
    h, mi, s = (int(x) if x else 0 for x in m.groups())
    return h * 3600 + mi * 60 + s


def api_get(token, path, params):
    qs = urllib.parse.urlencode(params)
    req = urllib.request.Request(
        f"https://www.googleapis.com/youtube/v3/{path}?{qs}",
        headers={"Authorization": f"Bearer {token}"})
    return json.load(urllib.request.urlopen(req, timeout=30))


def get_token():
    """First working channel token wins; reads are public-data reads."""
    for cid in yt_upload.CHANNELS.values():
        try:
            return yt_upload.access_token(cid)
        except SystemExit:
            continue
        except Exception:
            continue
    return None


def main():
    rules = load("requirements-rules.json", {})
    ledger = load("submissions-ledger.json", {}).get("entries", {})
    state = load("requirements-check-state.json", {"reported": {}})
    reported = state.get("reported", {})
    today = datetime.now(IST).date()

    # match campaigns
    camp_rules = []
    for slug, r in rules.get("campaigns", {}).items():
        pats = [re.compile(p) for p in r.get("name_patterns", [])]
        camp_rules.append((slug, pats, r))

    def rule_for(campaign_name):
        n = norm(campaign_name)
        for slug, pats, r in camp_rules:
            if any(p.search(n) for p in pats):
                return slug, r
        return None, None

    targets = {}  # video_id -> (entry, slug, rule)
    for key, e in ledger.items():
        if e.get("status") not in LIVE_STATUSES:
            continue
        vid = video_id_of(e)
        if not vid:
            continue
        slug, r = rule_for(e.get("campaign"))
        if not r:
            continue  # campaign has no machine-checkable rules
        targets[vid] = (e, slug, r)

    token = get_token()
    if not token:
        print("REQUIREMENTS_CHECK_FAILED: no working OAuth token")
        return 2

    # fetch metadata in batches of 50
    meta = {}
    ids = list(targets)
    for i in range(0, len(ids), 50):
        batch = ids[i:i + 50]
        resp = api_get(token, "videos", {
            "part": "snippet,contentDetails",
            "id": ",".join(batch), "maxResults": 50})
        for item in resp.get("items", []):
            meta[item["id"]] = item

    new_lines, standing_lines = [], []
    current_keys = set()

    def emit(severity, key, line):
        current_keys.add(key)
        if key in reported:
            standing_lines.append(f"STANDING_{severity} {line}")
        else:
            reported[key] = datetime.now(IST).strftime("%Y-%m-%d %H:%M IST")
            new_lines.append(f"NEW_{severity} {line}")

    checked = 0
    for vid, (e, slug, r) in targets.items():
        item = meta.get(vid)
        if not item:
            emit("VIOLATION", f"{vid}|video-missing",
                 f"{vid} [{slug}] video not returned by API (deleted/private?) "
                 f"channel={e.get('channel')} status={e.get('status')}")
            continue
        checked += 1
        sn = item.get("snippet", {})
        title = sn.get("title", "")
        desc = sn.get("description", "")
        low_t, low_d = title.lower(), desc.lower()
        checks = r.get("checks", {})
        soft = set(r.get("soft", []))

        def sev(check_name):
            return "WARNING" if check_name in soft else "VIOLATION"

        for needle in checks.get("description_contains_all", []):
            if needle.lower() not in low_d:
                emit(sev("description_contains_all"),
                     f"{vid}|desc-all|{needle}",
                     f"{vid} [{slug}] description missing required: {needle!r} "
                     f"title={title[:60]!r}")
        for needle in checks.get("description_contains_any", []):
            pass  # handled below as a group
        if checks.get("description_contains_any"):
            needles = checks["description_contains_any"]
            if not any(n.lower() in low_d for n in needles):
                emit(sev("description_contains_any"),
                     f"{vid}|desc-any",
                     f"{vid} [{slug}] description contains none of: {needles} "
                     f"title={title[:60]!r}")
        if checks.get("title_or_description_contains_any"):
            needles = checks["title_or_description_contains_any"]
            if not any(n.lower() in low_t or n.lower() in low_d for n in needles):
                emit(sev("title_or_description_contains_any"),
                     f"{vid}|title-desc-any",
                     f"{vid} [{slug}] title+description contain none of: {needles} "
                     f"title={title[:60]!r}")
        if checks.get("min_duration_s"):
            dur = parse_duration(item.get("contentDetails", {}).get("duration"))
            if dur is not None and dur < checks["min_duration_s"]:
                emit("VIOLATION", f"{vid}|duration",
                     f"{vid} [{slug}] duration {dur}s < minimum "
                     f"{checks['min_duration_s']}s title={title[:60]!r}")
        if checks.get("no_emoji"):
            if EMOJI_RE.search(title) or EMOJI_RE.search(desc):
                emit("VIOLATION", f"{vid}|emoji",
                     f"{vid} [{slug}] emoji found in title/description "
                     f"(campaign forbids) title={title[:60]!r}")

    # manual items
    manual_lines = []
    for mi in rules.get("manual_items", []):
        if mi.get("status") == "open":
            manual_lines.append(f"MANUAL_OPEN {mi['id']}: {mi['item']}")
        elif mi.get("status") == "verified" and mi.get("last_verified"):
            lv = datetime.strptime(mi["last_verified"], "%Y-%m-%d").date()
            if (today - lv).days > 14:
                manual_lines.append(
                    f"MANUAL_STALE {mi['id']}: last verified {mi['last_verified']} "
                    f"— {mi['item']}")

    # weak signal: channel About description text
    info_lines = []
    hints = rules.get("channel_about_hints", {})
    if hints:
        try:
            ids_csv = ",".join(
                yt_upload.CHANNELS[s] for s in hints if s in yt_upload.CHANNELS)
            resp = api_get(token, "channels", {
                "part": "snippet", "id": ids_csv, "maxResults": 50})
            by_id = {it["id"]: it for it in resp.get("items", [])}
            for slug_ch, needle in hints.items():
                cid = yt_upload.CHANNELS.get(slug_ch)
                it = by_id.get(cid)
                if not it:
                    continue
                about = it.get("snippet", {}).get("description", "")
                found = needle.lower() in about.lower()
                info_lines.append(
                    f"INFO about-text {slug_ch}: {needle!r} "
                    f"{'present' if found else 'NOT in About text (may still be in Studio Links — unverifiable via API)'}")
        except Exception as ex:
            info_lines.append(f"INFO about-text check failed: {ex}")

    # prune fixed violations from state
    for key in list(reported):
        if key not in current_keys:
            del reported[key]
    state["reported"] = reported
    state["last_run_ist"] = datetime.now(IST).strftime("%Y-%m-%d %H:%M IST")
    state["checked_videos"] = checked
    json.dump(state, open(os.path.join(BASE, "requirements-check-state.json"), "w"),
              indent=1)

    out = new_lines + standing_lines + manual_lines + info_lines
    print(f"requirements_check: {checked} videos checked across "
          f"{len(camp_rules)} ruled campaigns; "
          f"{len(new_lines)} new, {len(standing_lines)} standing, "
          f"{len(manual_lines)} manual flags")
    if not new_lines and not manual_lines:
        print("REQUIREMENTS_OK")
    for line in out:
        print(line)
    return 0


if __name__ == "__main__":
    sys.exit(main())
