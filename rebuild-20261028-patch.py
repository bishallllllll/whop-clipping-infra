#!/usr/bin/env python3
"""Rebuild patches 2026-10-28 (Bishal order): channel_id keying, title-ban in
duplicate gates, trigram-cosine + source-overlap, dashboard <10KB.
Backs up each edited file to .bak-20261028-rebuild before writing.
Run once, then delete or keep as audit trail (do not re-run blindly)."""
import json, re, shutil, sys
from pathlib import Path

BASE = Path.home() / "workspace" / "whop-clipping"

def backup(p):
    b = p.with_name(p.name + ".bak-20261028-rebuild")
    if not b.exists():
        shutil.copy2(p, b)
    return b

def replace(p, old, new, must=True):
    t = p.read_text()
    if old not in t:
        if must:
            print(f"FAIL {p.name}: pattern not found: {old[:90]!r}")
            sys.exit(1)
        print(f"skip {p.name}: {old[:60]!r}")
        return
    p.write_text(t.replace(old, new, 1))
    print(f"patched {p.name}: {old[:60]!r} -> ...")

# ---------- 1. yt_upload.py: guard log queried by raw channel_id ----------
p = BASE / "yt_upload.py"; backup(p)
replace(p,
    'def _slug_for(channel):',
    '''def channel_id_for(ch):
    """Raw YouTube channel_id for a slug, alias, or raw ID (rebuild 2026-10-28).
    Guard-log queries must use this, never a slug."""
    slug = _slug_for(_norm_channel(ch)) if ch else ch
    if slug in CHANNELS:
        return CHANNELS[slug]
    if isinstance(ch, str) and ch.startswith("UC"):
        return ch
    return slug

def _guard_cid(entry):
    """Raw channel_id for a guard-log entry: channel_id field wins, then
    slug->ID via CHANNELS. Returns None when it cannot be normalised to UC..."""
    if isinstance(entry, dict):
        cid = entry.get("channel_id")
        if isinstance(cid, str) and cid.startswith("UC"):
            return cid
        ch = entry.get("channel")
        if isinstance(ch, str) and ch.startswith("UC"):
            return ch
        slug = _slug_for(_norm_channel(ch)) if ch else None
        if slug in CHANNELS:
            return CHANNELS[slug]
    return None

def _slug_for(channel):''')
replace(p,
    '''    hist = []
    seen = set()  # (channel, video_id) — seed entries exist in both guard log and outbox dirs
    def _add(ch, dt, known, vid):
        key = (_norm_channel(ch), vid)
        if key in seen:
            return
        seen.add(key)
        hist.append((_norm_channel(ch), dt, known))''',
    '''    hist = []
    seen = set()  # (channel_id, video_id) — seed entries exist in both guard log and outbox dirs
    def _add(ch, dt, known, vid):
        cid = channel_id_for(ch)
        key = (cid, vid)
        if key in seen:
            return
        seen.add(key)
        hist.append((cid, dt, known))''')
replace(p,
    '''    """Past uploads as (channel_slug, datetime_IST, time_known) tuples.''',
    '''    """Past uploads as (channel_id, datetime_IST, time_known) tuples.
    REBUILD 2026-10-28: guard history is keyed by raw channel_id, never slug.''')
replace(p,
    '''    channel = _slug_for(_norm_channel(channel))
    try:
        caps = json.load(open(CAPS_FILE))
    except Exception:
        return None  # no caps file -> no guard
    cfg = caps.get(channel) or caps.get("default") or {"daily_max": 10, "min_spacing_min": 30}''',
    '''    channel = _slug_for(_norm_channel(channel))
    cid = channel_id_for(channel)
    try:
        caps = json.load(open(CAPS_FILE))
    except Exception:
        return None  # no caps file -> no guard
    cfg = caps.get(channel) or caps.get("default") or {"daily_max": 10, "min_spacing_min": 30}''')
replace(p,
    '''    hist = [(dt, known) for (ch, dt, known) in _guard_history() if ch == channel]''',
    '''    hist = [(dt, known) for (ch, dt, known) in _guard_history() if ch == cid]''')
replace(p,
    '''        entry = {"channel": channel, "video_id": video_id,
                 "uploaded_at_ist": datetime.now(IST).strftime("%Y-%m-%d %H:%M")}''',
    '''        entry = {"channel": channel, "channel_id": channel_id_for(channel), "video_id": video_id,
                 "uploaded_at_ist": datetime.now(IST).strftime("%Y-%m-%d %H:%M")}''')

# ---------- 2. workflow_doctor.py: guard queries by channel_id ----------
p = BASE / "workflow_doctor.py"; backup(p)
replace(p,
    'def parse_ist(s):',
    '''def _guard_channels_map():
    """CHANNELS slug->raw-ID parsed from yt_upload.py (same regex as dashboard)."""
    try:
        import re as _re
        src = open(f"{BASE}/yt_upload.py").read()
        m = _re.search(r"CHANNELS\\s*=\\s*\\{([^}]+)\\}", src)
        return dict(_re.findall(r'"([^"]+)":\\s*"([^"]+)"', m.group(1))) if m else {}
    except Exception:
        return {}

def _guard_cid(entry):
    """Raw channel_id for a guard entry; None if it cannot be normalised to UC..."""
    cmap = _guard_channels_map()
    if isinstance(entry, dict):
        cid = entry.get("channel_id")
        if isinstance(cid, str) and cid.startswith("UC"):
            return cid
        ch = entry.get("channel")
        if isinstance(ch, str) and ch.startswith("UC"):
            return ch
        if ch in cmap:
            return cmap[ch]
    return None

def parse_ist(s):''')
# leak detector: skip NON_WHOP by slug OR by channel_id in NON_WHOP's IDs, count by cid
replace(p,
    '''        leaked = []
        for g in (guard or []):
            if g.get("channel") in NON_WHOP:
                continue''',
    '''        leaked = []
        _gcmap = _guard_channels_map()
        _nonwhop_ids = {_gcmap[s] for s in NON_WHOP if s in _gcmap}
        for g in (guard or []):
            if g.get("channel") in NON_WHOP or _guard_cid(g) in _nonwhop_ids:
                continue''')
replace(p,
    '''        metrics["uploads_last_26h_whop"] = sum(
            1 for g in (guard or []) if g.get("channel") not in NON_WHOP
            and (parse_ist(g.get("uploaded_at_ist", "")) or datetime.min.replace(tzinfo=IST)) >= cutoff)''',
    '''        metrics["uploads_last_26h_whop"] = sum(
            1 for g in (guard or []) if g.get("channel") not in NON_WHOP and _guard_cid(g) not in _nonwhop_ids
            and (parse_ist(g.get("uploaded_at_ist", "")) or datetime.min.replace(tzinfo=IST)) >= cutoff)''')
# census: guard dicts are now keyed by channel_id (ytu2._guard_history returns IDs)
replace(p,
    '''                census[slug] = {"real24": real24, "guard24": guard24_wide.get(slug, 0), "real_today": real_today}''',
    '''                census[slug] = {"real24": real24, "guard24": guard24_wide.get(cid, 0), "real_today": real_today}''')

# ---------- 3. dashboard/check.py: <10KB, channel_id queries, drop verbose ----------
p = BASE / "dashboard" / "check.py"; backup(p)
# guard filter by channel_id
replace(p,
    '''    ups = [parse_ts(x.get("uploaded_at_ist", "")) for x in guard
           if x.get("channel") == slug]''',
    '''    # REBUILD 2026-10-28: guard log queried by raw channel_id, never slug.
    def _gc(x):
        cid = x.get("channel_id")
        if isinstance(cid, str) and cid.startswith("UC"):
            return cid
        ch = x.get("channel")
        if isinstance(ch, str) and ch.startswith("UC"):
            return ch
        return channel_map.get(ch)
    ups = [parse_ts(x.get("uploaded_at_ist", "")) for x in guard
           if _gc(x) == cid]''')
# channels: drop url (verbose, derivable from channel_id)
replace(p,
    '''    channels.append({
        "slug": slug, "channel_id": cid,
        "url": f"https://www.youtube.com/channel/{cid}",
        "cap_per_day": cap,''',
    '''    channels.append({
        "slug": slug, "channel_id": cid,
        "cap_per_day": cap,''')
# campaigns: drop per-video garnish entirely (counts/budgets are the active data)
replace(p,
    '''    rows.append({
        "slug": slug, "name": mm.get("name", slug), "rate": (str(mm.get("rate")) if mm.get("rate") not in (None, "") else ""),
        "budget_left_usd": mm.get("budget_left_usd"), "budget_asof": mm.get("budget_asof"),
        "earned_usd": (mm.get("earned_usd") if mm.get("earned_usd") is not None else 0.0),
        "submissions_total": agg["pending"] + agg["approved"] + agg["rejected"] + agg["other"],
        "pending": agg["pending"], "approved": agg["approved"], "rejected": agg["rejected"],
        "videos": sorted(agg["videos"], key=lambda v: v["submitted_at"], reverse=True)[:12],
    })''',
    '''    rows.append({
        "slug": slug, "name": mm.get("name", slug), "rate": (str(mm.get("rate")) if mm.get("rate") not in (None, "") else ""),
        "budget_left_usd": mm.get("budget_left_usd"), "budget_asof": mm.get("budget_asof"),
        "earned_usd": (mm.get("earned_usd") if mm.get("earned_usd") is not None else 0.0),
        "submissions_total": agg["pending"] + agg["approved"] + agg["rejected"] + agg["other"],
        "pending": agg["pending"], "approved": agg["approved"], "rejected": agg["rejected"],
    })''')
# uploads_today: channel_id comparison
replace(p,
    '''uploads_today = [x for x in guard if str(x.get("uploaded_at_ist", "")).startswith(now.strftime("%Y-%m-%d"))
                 and x.get("channel") in channel_map]''',
    '''uploads_today = [x for x in guard if str(x.get("uploaded_at_ist", "")).startswith(now.strftime("%Y-%m-%d"))
                 and (x.get("channel_id") in channel_map.values() or x.get("channel") in channel_map)]''')
# whop: drop verbose page_totals object
replace(p,
    '''    "uploaded_today_clipping": len(uploads_today),
    "page_totals_last_verified": meta.get("whop_page_totals"),
}''',
    '''    "uploaded_today_clipping": len(uploads_today),
}''')
# pipeline: counts only, not full outbox objects
replace(p,
    '''pipeline = {
    "in_window_awaiting_submit": outbox,
    "sprint_clips_finished_by_lane": ready,
    "sprint_clips_finished_total": sum(ready.values()),
}''',
    '''pipeline = {
    "in_window_awaiting_submit": len(outbox),
    "sprint_clips_finished_total": sum(ready.values()),
}''')
# vm: drop verbose probe/checked_at strings, keep status/health/counters
replace(p,
    '''vm = {"checked_at_ist": now.strftime("%Y-%m-%d %H:%M:%S"), "status": "UNKNOWN",
      "ffmpeg_processes": None, "rendered_outputs_on_vm": None, "probe": "not run"}''',
    '''vm = {"status": "UNKNOWN",
      "ffmpeg_processes": None, "rendered_outputs_on_vm": None}''')
# trim target 14000 -> 10000, and simplify: videos are gone, so trim drops budget_asof then names
replace(p, 'while _full_bytes() > 14000 and any(len(c["videos"]) > 1 for c in campaigns):',
          'while _full_bytes() > 10000 and any(len(c["videos"]) > 1 for c in campaigns):', must=False)
replace(p, 'if _full_bytes() > 14000:',
          'if _full_bytes() > 10000:', must=False)
print("ALL PATCHES OK")
