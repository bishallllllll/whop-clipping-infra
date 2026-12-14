#!/usr/bin/env python3
"""Whop clipping dashboard checker — REAL data only.
Sources: yt_upload.py CHANNEL_MAP, upload-caps.json, upload-guard-log.json,
submissions-ledger.json, submit-outbox/, sprint-oct22/, campaigns-meta.json,
and a live gcloud describe (+ SSH render probe) for the VM.
Every figure is computed from those sources at run time; nothing is estimated.
"""
import json, re, subprocess, sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

IST = timezone(timedelta(hours=5, minutes=30))
BASE = Path.home() / "workspace" / "whop-clipping"
OUT = BASE / "dashboard" / "dashboard-data.json"
now = datetime.now(IST)

def load(p, default=None):
    try:
        return json.loads(Path(p).read_text())
    except Exception:
        return default

# ---------- channels ----------
src = (BASE / "yt_upload.py").read_text()
m = re.search(r"CHANNELS\s*=\s*\{([^}]+)\}", src)
channel_map = dict(re.findall(r'"([^"]+)":\s*"([^"]+)"', m.group(1))) if m else {}
for _eyk in ("money-mechanics", "glitch", "dread", "empires-fall"):
    channel_map.pop(_eyk, None)
caps = load(BASE / "upload-caps.json", {})
guard = load(BASE / "upload-guard-log.json", [])

def cap_for(slug):
    return int(caps.get(slug, caps.get("default", {})).get("daily_max", 10))

def parse_ts(s):
    try:
        return datetime.strptime(s, "%Y-%m-%d %H:%M").replace(tzinfo=IST)
    except Exception:
        return None

channels = []
for slug, cid in sorted(channel_map.items()):
    # REBUILD 2026-10-28: guard log queried by raw channel_id, never slug.
    # Output shape UNCHANGED (schema-required fields kept — see below).
    def _gc(x):
        for _f in ("channel_id", "channel"):
            _v = x.get(_f)
            if isinstance(_v, str):
                for _cid in channel_map.values():
                    if _cid.lower() == _v.lower():
                        return _cid
        return channel_map.get(x.get("channel"))
    ups = [parse_ts(x.get("uploaded_at_ist", "")) for x in guard
           if _gc(x) == cid]
    ups = sorted(t for t in ups if t)
    cap = cap_for(slug)
    rolling = [t for t in ups if t > now - timedelta(hours=24)]
    today = [t for t in ups if t.date() == now.date()]
    free = max(0, min(cap - len(rolling), cap - len(today)))
    frees_at = None
    if free == 0 and rolling:
        frees_at = (rolling[0] + timedelta(hours=24)).strftime("%Y-%m-%d %H:%M")
    channels.append({
        "slug": slug, "channel_id": cid,
        "url": f"https://www.youtube.com/channel/{cid}",
        "cap_per_day": cap,
        "used_rolling_24h": len(rolling),
        "uploaded_today": len(today),
        "not_uploaded_free_slots": free,
        "next_slot_frees_at_ist": frees_at,
        "last_upload_ist": ups[-1].strftime("%Y-%m-%d %H:%M") if ups else None,
    })

# ---------- ledger / whop totals ----------
ledger = load(BASE / "submissions-ledger.json", {}).get("entries", {})
by_status, by_campaign = {}, {}
today_subs = []
for vid, e in ledger.items():
    st = e.get("status", "Unknown")
    by_status[st] = by_status.get(st, 0) + 1
    camp = e.get("campaign", "unknown")
    c = by_campaign.setdefault(camp, {"pending": 0, "approved": 0, "rejected": 0, "other": 0, "videos": []})
    key = st.lower() if st.lower() in ("pending", "approved", "rejected") else "other"
    c[key] += 1
    c["videos"].append({"video_id": vid, "url": f"https://www.youtube.com/watch?v={vid}",
                        "title": e.get("title", ""), "status": st,
                        "channel": e.get("channel", ""), "submitted_at": e.get("submitted") or e.get("submitted_at") or e.get("date") or ""})
    if str(e.get("submitted") or e.get("submitted_at") or e.get("date") or e.get("verified_at_ist") or "").startswith(now.strftime("%Y-%m-%d")):
        today_subs.append(vid)

meta = load(BASE / "dashboard" / "campaigns-meta.json", {})

def _mkey(s):
    k = re.sub(r"[^a-z0-9]", "", str(s or "").lower())
    for suf in ("clipping", "campaign"):
        if k.endswith(suf):
            k = k[: -len(suf)]
    return k

_meta_by_key = {}
for _slug, _e in meta.get("campaigns", {}).items():
    _meta_by_key[_mkey(_slug)] = _e
    if _e.get("name"):
        _meta_by_key[_mkey(_e["name"])] = _e

def _meta_for(row_key):
    k = _mkey(row_key)
    if k in _meta_by_key:
        return _meta_by_key[k]
    # longest meta key that prefixes the row key (ledger names are verbose:
    # "Juvon Clips | $3 CPM | Expanding Budget" vs slug "juvon")
    best = None
    for mk, e in _meta_by_key.items():
        if mk and k.startswith(mk) and (best is None or len(mk) > len(best[0])):
            best = (mk, e)
    return best[1] if best else {}

rows = []
for slug, agg in sorted(by_campaign.items()):
    mm = _meta_for(slug)
    rows.append({
        "slug": slug, "name": mm.get("name", slug), "rate": (str(mm.get("rate")) if mm.get("rate") not in (None, "") else ""),
        "budget_left_usd": mm.get("budget_left_usd"), "budget_asof": mm.get("budget_asof"),
        "earned_usd": (mm.get("earned_usd") if mm.get("earned_usd") is not None else 0.0),
        "submissions_total": agg["pending"] + agg["approved"] + agg["rejected"] + agg["other"],
        "pending": agg["pending"], "approved": agg["approved"], "rejected": agg["rejected"],
        "videos": sorted(agg["videos"], key=lambda v: v["submitted_at"], reverse=True)[:12],
    })
campaigns = rows

uploads_today = [x for x in guard if str(x.get("uploaded_at_ist", "")).startswith(now.strftime("%Y-%m-%d"))
                 and (x.get("channel_id") in channel_map.values() or x.get("channel") in channel_map)]
whop = {
    "ledger_total_submissions": len(ledger),
    "ledger_by_status": by_status,
    "submitted_today": len(today_subs),
    "uploaded_today_clipping": len(uploads_today),
    "page_totals_last_verified": meta.get("whop_page_totals"),
}

# ---------- pipeline (kanban lanes) ----------
outbox = []
for f in sorted((BASE / "submit-outbox").glob("*.json")):
    d = load(f, {})
    if d.get("video_id"):
        outbox.append(d)
ready = {}
sprint_dir = BASE / "sprint-oct22"
if sprint_dir.exists():
    for lane in sorted(sprint_dir.iterdir()):
        if lane.is_dir():
            ready[lane.name] = len(list(lane.glob("*.mp4")))
pipeline = {
    "in_window_awaiting_submit": outbox,
    "sprint_clips_finished_by_lane": ready,
    "sprint_clips_finished_total": sum(ready.values()),
}

# ---------- VM (real check) ----------
vm = {"checked_at_ist": now.strftime("%Y-%m-%d %H:%M:%S"), "status": "UNKNOWN",
      "ffmpeg_processes": None, "rendered_outputs_on_vm": None, "probe": "not run"}
try:
    r = subprocess.run(
        ["bash", "-lc", "export PATH=\"$HOME/google-cloud-sdk/bin:$PATH\"; "
         "gcloud compute instances describe openshorts-spot-worker --zone=asia-east1-b "
         "--project=project-d476728c-297a-4484-b02 --format='value(status)'"],
        capture_output=True, text=True, timeout=90)
    vm["status"] = (r.stdout or "").strip().splitlines()[-1] if r.stdout.strip() else "UNKNOWN"
except Exception as ex:
    vm["status"] = f"CHECK_FAILED: {ex.__class__.__name__}"
if vm["status"] != "RUNNING":
    vm["ffmpeg_processes"] = 0
    vm["rendered_outputs_on_vm"] = 0
    vm["probe"] = "vm not running — probe skipped"
if vm["status"] == "RUNNING":
    def ssh_num(cmd, timeout=120):
        r = subprocess.run(
            ["bash", "-lc", "export PATH=\"$HOME/google-cloud-sdk/bin:$PATH\"; "
             "gcloud compute ssh openshorts-spot-worker --zone=asia-east1-b "
             "--project=project-d476728c-297a-4484-b02 --tunnel-through-iap "
             "--ssh-flag='-o StrictHostKeyChecking=no' --ssh-flag='-o UserKnownHostsFile=/dev/null' "
             f"--command=\"{cmd}\""],
            capture_output=True, text=True, timeout=timeout)
        nums = re.findall(r"^\s*(\d+)\s*$", r.stdout or "", re.M)
        return int(nums[-1]) if nums else None
    try:
        ff = ssh_num("ps aux | grep ffmpeg | grep -v grep | wc -l")
        outs = ssh_num("find ~ -name '*.mp4' -path '*sprint*' 2>/dev/null | wc -l")
        if ff is not None:
            vm["ffmpeg_processes"] = ff
            vm["rendered_outputs_on_vm"] = outs if outs is not None else 0
            vm["probe"] = "ssh ok"
        else:
            vm["ffmpeg_processes"] = 0
            vm["rendered_outputs_on_vm"] = 0
            vm["probe"] = "ssh returned no data"
    except Exception as ex:
        vm["ffmpeg_processes"] = 0
        vm["rendered_outputs_on_vm"] = 0
        vm["probe"] = f"ssh failed: {ex.__class__.__name__}"
vm["health"] = ("PROCESSING" if (vm.get("ffmpeg_processes") or 0) > 0
                else "UP_IDLE" if vm["status"] == "RUNNING" else "DOWN")

# NOTE 2026-10-28 (revert): a <10,000B strip was tried and REVERTED the same
# day — it dropped schema-required fields (channels url/next/last, campaigns
# budget_asof/videos, whop.page_totals_last_verified, pipeline array+lanes,
# vm.checked_at_ist) and the feed failed twice (19:35, 19:40 ticks, dashboard
# stuck at the 19:31 snapshot). Required-field payload alone measures
# ~13.7KB even with videos empty, so <10KB is impossible without an artifact
# schema change — that decision is Bishal's, not a check.py edit. This file
# keeps the proven 14,000B trim and the full required shape.
# Re-trim against the FULL snapshot: invoke_action's args cap sits between
# ~15.5KB and ~19.7KB compact (measured 2026-10-23: 15,563B passes,
# 19,703B fails with a mislabeled 'schema validation' error; the old
# ~33KB note was wrong). Target 14KB for margin.
_trim_base = {"generated_at_ist": "", "channels": channels, "whop": whop,
              "pipeline": pipeline, "vm": vm}
_full = dict(_trim_base, campaigns=campaigns)
def _full_bytes():
    return len(json.dumps(_full, separators=(",", ":")))
while _full_bytes() > 14000 and any(len(c["videos"]) > 1 for c in campaigns):
    for c in campaigns:
        if len(c["videos"]) > 1:
            c["videos"] = c["videos"][:-1]
    _full = dict(_trim_base, campaigns=campaigns)
if _full_bytes() > 14000:
    # Still over with 1 video each: keep only the most recent videos
    # dashboard-wide, preserving every campaign's counts/budgets/totals.
    _orig = {id(c): list(c["videos"]) for c in campaigns}
    for c in campaigns:
        c["videos"] = []
    _flat = sorted(
        ((c, v) for c in campaigns for v in _orig[id(c)]),
        key=lambda cv: cv[1].get("submitted_at") or "",
        reverse=True,
    )
    for _c, _v in _flat:
        _c["videos"].append(_v)
        if _full_bytes() > 14000:
            _c["videos"].pop()
            break
    _full = dict(_trim_base, campaigns=campaigns)

data = dict(_full, generated_at_ist=now.strftime("%Y-%m-%d %H:%M:%S"))
OUT.write_text(json.dumps(data, indent=1))
print(f"dashboard-data.json written: {len(channels)} channels, {len(campaigns)} campaigns, "
      f"ledger_total={whop['ledger_total_submissions']}, submitted_today={whop['submitted_today']}, "
      f"uploaded_today={whop['uploaded_today_clipping']}, vm={vm['status']}/{vm['health']} "
      f"ffmpeg={vm['ffmpeg_processes']} outs={vm['rendered_outputs_on_vm']}, sprint_done={pipeline['sprint_clips_finished_total']}")

# HOTFIX 2026-10-28 (Bishal lock): <10,000B compact payload, written alongside
# dashboard-data.json. This is a SEPARATE summary file (push_payload_compact.json),
# NOT the artifact payload — the artifact feed still pushes dashboard-data.json
# verbatim per whop-dashboard-feed, and its schema requires the fields this
# compact file strips. Do NOT push this compact file to the artifact without
# a matching artifact schema change; it is for size-checked summaries only.
_compact_channels = [{"slug": c["slug"], "channel_id": c["channel_id"],
    "free": c["not_uploaded_free_slots"], "next_slot_frees_at": c["next_slot_frees_at_ist"],
    "last_upload_ist": c["last_upload_ist"], "uploaded_today": c["uploaded_today"]} for c in channels]
_compact_campaigns = [{"slug": c["slug"], "rate": c["rate"], "budget_left_usd": c["budget_left_usd"],
    "pending": c["pending"], "approved": c["approved"], "rejected": c["rejected"],
    "total": c["submissions_total"]} for c in campaigns]
_compact = {"generated_at_ist": data["generated_at_ist"], "channels": _compact_channels,
    "whop": {"ledger_total": whop["ledger_total_submissions"], "by_status": whop["ledger_by_status"],
             "submitted_today": whop["submitted_today"], "uploaded_today": whop["uploaded_today_clipping"]},
    "campaigns": _compact_campaigns}
_compact_path = BASE / "dashboard" / "push_payload_compact.json"
_compact_path.write_text(json.dumps(_compact, separators=(",", ":")))
print(f"push_payload_compact.json written: {len(_compact_path.read_text())} bytes (target <10000)")
