#!/usr/bin/env python3
"""Whop workflow engineer — deterministic health pass (built 2026-10-23, Bishal's order).

Runs the checks that would have caught the Oct 19-22 submit leak early,
applies a BOUNDED set of safe repairs itself, and reports the rest as
issues for the main agent. It never: uploads, submits, uses the browser,
starts/stops the VM, or changes cron/hook enable states (the agent layer
may apply the two named hook fixes in its job body; everything else is
report-only).

Safe repairs applied here (all state refreshers, no production):
  - map renders stale          -> re-run render_map.py
  - campaign budgets > 12h old -> re-run campaign_budget_check.py
  - dashboard snapshot > 12m   -> re-run dashboard/check.py once

Output: one JSON report {ran_at_ist, production_stopped, metrics, fixed[], issues[]}.
Issue dedupe lives in workflow-doctor-state.json: an issue is `new` only
the first time its key+detail appears, so the agent layer messages the
main chat for new/changed problems and applied fixes, not for standing
known issues on every pass.
"""
import json, os, subprocess, sys, time, urllib.request
from datetime import datetime, timezone, timedelta

BASE = os.path.expanduser("~/workspace/whop-clipping")
IST = timezone(timedelta(hours=5, minutes=30))
STATE_F = f"{BASE}/workflow-doctor-state.json"
NON_WHOP = {"glitch", "dread", "money-mechanics", "empires-fall", "icetingle"}
TRIGGER_DIRS = ["", "submitted", "duplicates-archived", "budget-blocked", "expired"]

def load(path, default):
    try:
        return json.load(open(path))
    except Exception:
        return default

def now():
    return datetime.now(IST)

def _guard_channels_map():
    """CHANNELS slug->raw-ID parsed from yt_upload.py (same regex as dashboard)."""
    try:
        import re as _re
        src = open(f"{BASE}/yt_upload.py").read()
        m = _re.search(r"CHANNELS\s*=\s*\{([^}]+)\}", src)
        return dict(_re.findall(r'"([^"]+)":\s*"([^"]+)"', m.group(1))) if m else {}
    except Exception:
        return {}

def _guard_cid(entry):
    """Raw channel_id for a guard entry; None if it cannot be normalised to UC...
    Case-insensitive: legacy lowercase IDs map to their canonical UC form."""
    cmap = _guard_channels_map()
    if isinstance(entry, dict):
        for _f in ("channel_id", "channel"):
            _v = entry.get(_f)
            if isinstance(_v, str):
                for _cid in cmap.values():
                    if _cid.lower() == _v.lower():
                        return _cid
        ch = entry.get("channel")
        if ch in cmap:
            return cmap[ch]
    return None

def parse_ist(s):
    try:
        return datetime.strptime(s, "%Y-%m-%d %H:%M").replace(tzinfo=IST)
    except Exception:
        return None

def main():
    started = now()
    wf = load(f"{BASE}/workflow-state.json", {})
    stopped = bool(wf.get("production_stopped"))
    state = load(STATE_F, {"issues_seen": {}, "tunnel_down_runs": 0})
    seen = state.setdefault("issues_seen", {})
    issues, fixed, metrics = [], [], {}

    def issue(key, severity, detail):
        h = f"{key}|{detail}"
        is_new = seen.get(key, {}).get("hash") != h
        seen[key] = {"hash": h, "last_seen": started.strftime("%Y-%m-%d %H:%M"),
                     "first_seen": seen.get(key, {}).get("first_seen", started.strftime("%Y-%m-%d %H:%M"))}
        issues.append({"key": key, "severity": severity, "new": is_new, "detail": detail})

    # ---------- 0. core files parse ----------
    guard = load(f"{BASE}/upload-guard-log.json", None)
    ledger = load(f"{BASE}/submissions-ledger.json", None)
    cmap = load(f"{BASE}/channel-campaign-map.json", None)
    meta = load(f"{BASE}/dashboard/campaigns-meta.json", None)
    for name, obj in [("upload-guard-log.json", guard), ("submissions-ledger.json", ledger),
                      ("channel-campaign-map.json", cmap), ("campaigns-meta.json", meta)]:
        if obj is None:
            issue("core-file-unparseable", "critical", f"{name} missing or unparseable")
    entries = (ledger or {}).get("entries", {}) if isinstance(ledger, dict) else {}
    metrics["ledger_entries"] = len(entries)

    # ---------- 0b. /tmp tmpfs space (2026-10-24: renders died "No space left"
    #      on device" on the 512M tmpfs; batch_clip.py now redirects TMPDIR
    #      but a nearly-full tmpfs is still worth a warn) ----------
    try:
        st = os.statvfs("/tmp")
        tmp_free_mb = st.f_bavail * st.f_frsize // 1048576
        metrics["tmp_free_mb"] = tmp_free_mb
        if tmp_free_mb < 100:
            issue("tmpfs-low", "warn", f"/tmp has only {tmp_free_mb} MB free — renders risk failure")
    except Exception as e:
        issue("tmpfs-check-failed", "warn", str(e)[:120])

    # ---------- 1. submit leak detector (the Oct 19-22 bug class) ----------
    try:
        trigger_ids = set()
        for d in TRIGGER_DIRS:
            dd = os.path.join(BASE, "submit-outbox", d)
            if os.path.isdir(dd):
                trigger_ids |= {fn[:-5] for fn in os.listdir(dd) if fn.endswith(".json")}
        hook_exp = os.path.expanduser("~/workspace/whop-clipping/expired")
        if os.path.isdir(hook_exp):
            trigger_ids |= {fn[:-5] for fn in os.listdir(hook_exp) if fn.endswith(".json")}
        cutoff = started - timedelta(hours=26)
        leaked = []
        _gcmap = _guard_channels_map()
        _nonwhop_ids = {_gcmap[s] for s in NON_WHOP if s in _gcmap}
        for g in (guard or []):
            if g.get("channel") in NON_WHOP or _guard_cid(g) in _nonwhop_ids:
                continue
            dt = parse_ist(g.get("uploaded_at_ist", ""))
            if dt and dt >= cutoff and g.get("video_id") not in trigger_ids and g.get("video_id") not in entries:
                leaked.append(g["video_id"])
        metrics["uploads_last_26h_whop"] = sum(
            1 for g in (guard or []) if g.get("channel") not in NON_WHOP and _guard_cid(g) not in _nonwhop_ids
            and (parse_ist(g.get("uploaded_at_ist", "")) or datetime.min.replace(tzinfo=IST)) >= cutoff)
        if leaked:
            issue("submit-leak", "critical",
                  f"{len(leaked)} Whop uploads in last 26h have no submit trigger and no ledger entry: {leaked[:6]}")
    except Exception as e:
        issue("leak-check-failed", "warn", str(e)[:120])

    # ---------- 2. outbox aging ----------
    try:
        live, oldest = [], None
        od = os.path.join(BASE, "submit-outbox")
        for fn in os.listdir(od):
            if not fn.endswith(".json"):
                continue
            t = load(os.path.join(od, fn), {})
            up = parse_ist(t.get("uploaded_at_ist", ""))
            if up:
                age = (started - up).total_seconds() / 60
                win = t.get("window_minutes") or 30
                live.append((fn, age, win))
                if age > win + 5:
                    issue("outbox-trigger-overdue", "warn",
                          f"{fn} age {int(age)}m > window {win}m and still in outbox root (hook sweep should have archived it)")
        metrics["live_triggers"] = len(live)
        metrics["oldest_live_trigger_min"] = int(max((a for _, a, _ in live), default=0))
    except Exception as e:
        issue("outbox-check-failed", "warn", str(e)[:120])

    # ---------- 3. hook enable matrix ----------
    try:
        expected = {"whop-local-submit-trigger": True, "whop-submit-queue-watcher": True,
                    "whop-quota-watcher": bool(wf.get("quota_watcher_expected", False)),
                    "whop-submit-trigger": False}
        for hid, want in expected.items():
            d = load(os.path.expanduser(f"~/hooks/definitions/{hid}.json"), None)
            if d is None:
                issue("hook-missing", "critical", f"hook definition {hid} not found")
            elif bool(d.get("enabled")) != want:
                issue("hook-state-mismatch", "warn",
                      f"{hid} enabled={d.get('enabled')} expected={want} (production_stopped={stopped})")
    except Exception as e:
        issue("hook-check-failed", "warn", str(e)[:120])

    # ---------- 4. safe fix: map renders ----------
    try:
        map_m = os.path.getmtime(f"{BASE}/channel-campaign-map.json")
        md_m = os.path.getmtime(f"{BASE}/channel-campaign-map.md")
        stale = map_m > md_m
        for fn in os.listdir(BASE):
            cj = os.path.join(BASE, fn, "campaigns.json")
            if os.path.isdir(os.path.join(BASE, fn)) and os.path.isfile(cj) and map_m > os.path.getmtime(cj):
                stale = True
        if stale:
            r = subprocess.run([sys.executable, f"{BASE}/render_map.py"],
                               capture_output=True, text=True, timeout=120)
            if r.returncode == 0:
                fixed.append({"key": "map-renders", "action": "re-ran render_map.py (renders were older than the map)"})
            else:
                issue("map-render-failed", "warn", (r.stderr or r.stdout)[:160])
    except Exception as e:
        issue("map-render-check-failed", "warn", str(e)[:120])

    # ---------- 5. safe fix: budget freshness ----------
    try:
        today = started.date()
        stale_ids = []
        for slug, c in (cmap or {}).get("campaigns", {}).items():
            if c.get("id") and len(c["id"]) == 36:
                # Signed-in-governed rows (guard in campaign_budget_check.py)
                # are never "stale" for the public checker: their figure
                # comes from a signed-in read, not the public page. Without
                # this skip the doctor re-ran the checker every pass once a
                # governed row's meta asof aged past a day.
                mark = c.get("status_asof") or ""
                if "(signed-in" in mark or "(submit-time live read)" in mark:
                    continue
                asof = (meta or {}).get("campaigns", {}).get(slug, {}).get("budget_asof")
                try:
                    d = datetime.strptime(asof, "%Y-%m-%d").date() if asof else None
                except Exception:
                    d = None
                if d is None or (today - d).days >= 1:
                    stale_ids.append(slug)
        metrics["budgets_stale"] = len(stale_ids)
        if stale_ids:
            r = subprocess.run([sys.executable, f"{BASE}/campaign_budget_check.py"] + stale_ids,
                               capture_output=True, text=True, timeout=600)
            if r.returncode == 0:
                fixed.append({"key": "budgets", "action": f"re-ran campaign_budget_check.py ({len(stale_ids)} budgets were stale)"})
            else:
                issue("budget-check-failed", "warn", (r.stderr or "")[:160])
    except Exception as e:
        issue("budget-freshness-failed", "warn", str(e)[:120])

    # ---------- 6. safe fix: dashboard freshness ----------
    try:
        dash = load(f"{BASE}/dashboard/dashboard-data.json", {})
        gen = dash.get("generated_at_ist", "")
        gt = None
        try:
            gt = datetime.strptime(gen, "%Y-%m-%d %H:%M:%S").replace(tzinfo=IST)
        except Exception:
            pass
        age_min = (started - gt).total_seconds() / 60 if gt else 9999
        metrics["dashboard_age_min"] = int(age_min)
        if age_min > 12:
            r = subprocess.run([sys.executable, f"{BASE}/dashboard/check.py"],
                               capture_output=True, text=True, timeout=300)
            if r.returncode == 0:
                fixed.append({"key": "dashboard", "action": f"re-ran dashboard/check.py (snapshot was {int(age_min)}m old)"})
            else:
                issue("dashboard-check-failed", "warn", (r.stderr or "")[:160])
        pipe = dash.get("pipeline", {}) or {}
        metrics["sprint_finished_total"] = pipe.get("sprint_clips_finished_total")
    except Exception as e:
        issue("dashboard-check-failed", "warn", str(e)[:120])

    # ---------- 7. VM + tunnel ----------
    try:
        gcloud = os.path.expanduser("~/google-cloud-sdk/bin/gcloud")
        r = subprocess.run([gcloud, "compute", "instances", "describe", "openshorts-spot-worker",
                            "--zone=asia-east1-b", "--project=project-d476728c-297a-4484-b02",
                            "--format=value(status)"], capture_output=True, text=True, timeout=60)
        vm = (r.stdout or "").strip() or "UNKNOWN"
        metrics["vm_status"] = vm
        if vm == "RUNNING":
            try:
                with urllib.request.urlopen("http://localhost:18000/health", timeout=5) as resp:
                    ok = resp.status == 200
            except Exception:
                ok = False
            metrics["tunnel_up"] = ok
            if not ok:
                state["tunnel_down_runs"] = int(state.get("tunnel_down_runs", 0)) + 1
                if state["tunnel_down_runs"] >= 2:
                    issue("tunnel-down-persistent", "warn",
                          f"VM RUNNING but SupoClip tunnel health fails ({state['tunnel_down_runs']} consecutive doctor passes; 5-min watchdog should have healed it)")
            else:
                state["tunnel_down_runs"] = 0
            if stopped:
                wd = load(f"{BASE}/../supoclip-mcp/watchdog-state.json", {})
                tasks = (wd or {}).get("tasks", [])
                if not tasks:
                    issue("vm-running-during-stop", "warn",
                          "VM is RUNNING while production is stopped and no clip tasks are registered — check for idle burn (do not stop it yourself; escalate)")
        else:
            state["tunnel_down_runs"] = 0
    except Exception as e:
        metrics["vm_status"] = f"check-failed: {str(e)[:80]}"

    # ---------- 8. quota checker errors (known-degraded watch) ----------
    try:
        r = subprocess.run([sys.executable, os.path.expanduser("~/hooks/scripts/whop_quota_check.py")],
                           capture_output=True, text=True, timeout=180)
        out = json.loads(r.stdout) if r.stdout.strip().startswith("{") else {}
        erring = sorted(k for k, v in out.items() if isinstance(v, dict) and v.get("error"))
        metrics["quota_check_error_channels"] = erring
        if erring:
            issue("quota-checker-errors", "warn", f"whop_quota_check.py erroring for: {', '.join(erring)}")
    except Exception as e:
        issue("quota-check-failed", "warn", str(e)[:120])

    # ---------- 9. OAuth refresh-token liveness (auth rot detector) ----------
    try:
        import urllib.parse, urllib.error
        store = load(os.path.expanduser("~/workspace/whop-clipping/yt-oauth.json"), {})
        slug_by_id = {}
        try:
            import importlib.util
            spec = importlib.util.spec_from_file_location("ytu", f"{BASE}/yt_upload.py")
            ytu = importlib.util.module_from_spec(spec); spec.loader.exec_module(ytu)
            slug_by_id = {v: k for k, v in ytu.CHANNELS.items()}
        except Exception:
            pass
        dead = []
        inconclusive = []
        for cid, acct in (store.get("accounts") or {}).items():
            data = urllib.parse.urlencode({
                "client_id": acct.get("client_id", ""),
                "client_secret": store.get("client_secret", ""),
                "refresh_token": acct.get("refresh_token", ""),
                "grant_type": "refresh_token"}).encode()
            try:
                urllib.request.urlopen(urllib.request.Request(
                    "https://oauth2.googleapis.com/token", data=data), timeout=15)
            except urllib.error.HTTPError as e:
                # Only a 400 carrying invalid_grant proves the token is dead.
                # Any other HTTP status (or a non-invalid_grant 400) is NOT
                # proof of revocation — it is inconclusive, never dead.
                try:
                    body = e.read().decode("utf-8", "ignore")
                except Exception:
                    body = ""
                if e.code == 400 and "invalid_grant" in body:
                    dead.append(slug_by_id.get(cid, cid[:12]))
                else:
                    inconclusive.append(slug_by_id.get(cid, cid[:12]))
            except Exception:
                # Timeout, proxy, DNS, or any transport failure: the token
                # was never evaluated, so it must NOT be counted dead.
                inconclusive.append(slug_by_id.get(cid, cid[:12]))
        metrics["oauth_dead_channels"] = sorted(dead)
        metrics["oauth_inconclusive_channels"] = sorted(inconclusive)
        if dead:
            issue("oauth-token-dead", "critical",
                  f"refresh tokens revoked/expired (invalid_grant) for: {', '.join(sorted(dead))} — uploads to these channels will fail until re-auth")
        if inconclusive:
            issue("oauth-check-inconclusive", "warn",
                  f"OAuth liveness inconclusive (timeout/network/non-invalid_grant response) for: {', '.join(sorted(inconclusive))} — NOT counted dead; recheck next pass")
    except Exception as e:
        issue("oauth-check-failed", "warn", str(e)[:120])

    # ---------- 10. production stall detector (VM in a session) ----------
    try:
        dash = load(f"{BASE}/dashboard/dashboard-data.json", {})
        vm_blk = dash.get("vm", {}) or {}
        rendered = vm_blk.get("rendered_outputs_on_vm")
        ffmpeg = vm_blk.get("ffmpeg_processes") or 0
        metrics["rendered_outputs_on_vm"] = rendered
        metrics["ffmpeg_processes"] = ffmpeg
        if metrics.get("vm_status") == "RUNNING" and rendered is not None:
            last = state.get("prod_rendered")
            if last is not None and rendered == last and ffmpeg == 0:
                state["stall_passes"] = int(state.get("stall_passes", 0)) + 1
            else:
                state["stall_passes"] = 0
            state["prod_rendered"] = rendered
            if state["stall_passes"] >= 2:
                issue("clip-production-stall", "warn",
                      f"VM RUNNING but rendered_outputs_on_vm stuck at {rendered} with 0 ffmpeg processes across {state['stall_passes']} doctor passes (~{state['stall_passes'] * 30} min) — session may be stalled")
        else:
            state["stall_passes"] = 0
            state["prod_rendered"] = rendered
    except Exception as e:
        issue("stall-check-failed", "warn", str(e)[:120])

    # ---------- 12. all-channel upload census + project ceiling ----------
    # Real uploads per channel from YouTube itself (uploads playlist),
    # compared with the guard log: real > guard = an upload happened
    # outside yt_upload.py (Studio/manual) where caps cannot see it.
    # Also totals today's project-wide uploads vs the known 100/day
    # console ceiling (Cloud Quotas + Monitoring APIs are IAM-denied for
    # the service account, verified 2026-10-23 — census is the source).
    try:
        import importlib.util
        spec = importlib.util.spec_from_file_location("ytu2", f"{BASE}/yt_upload.py")
        ytu2 = importlib.util.module_from_spec(spec); spec.loader.exec_module(ytu2)
        cutoff24 = started - timedelta(hours=24)
        guard24, guard_today = {}, {}
        for ch, dt, _known in ytu2._guard_history():
            if dt >= cutoff24:
                guard24[ch] = guard24.get(ch, 0) + 1
            if dt.date() == started.date():
                guard_today[ch] = guard_today.get(ch, 0) + 1
        offscript, proj_today, census = [], 0, {}
        # Guard entries are recorded at guard-check time (minute resolution),
        # real uploads at YouTube publish time — a few minutes of skew is
        # normal. Count guard entries in a slightly wider window so window-edge
        # uploads don't false-positive as off-script (2026-10-23 ripvault case:
        # one 57-second margin created real=2 guard=1; both were guarded).
        guard24_wide = {}
        for ch, dt, _known in ytu2._guard_history():
            if dt >= cutoff24 - timedelta(minutes=10):
                guard24_wide[ch] = guard24_wide.get(ch, 0) + 1
        for slug, cid in ytu2.CHANNELS.items():
            try:
                tok = ytu2.access_token(cid)
                qs = urllib.parse.urlencode({"part": "contentDetails", "id": cid})
                r = json.load(urllib.request.urlopen(urllib.request.Request(
                    f"https://www.googleapis.com/youtube/v3/channels?{qs}",
                    headers={"Authorization": f"Bearer {tok}"}), timeout=20))
                upl = r["items"][0]["contentDetails"]["relatedPlaylists"]["uploads"]
                qs = urllib.parse.urlencode({"part": "snippet", "maxResults": 50, "playlistId": upl})
                r = json.load(urllib.request.urlopen(urllib.request.Request(
                    f"https://www.googleapis.com/youtube/v3/playlistItems?{qs}",
                    headers={"Authorization": f"Bearer {tok}"}), timeout=20))
                real24 = real_today = 0
                for it in r.get("items", []):
                    pub = it["snippet"].get("publishedAt", "")
                    try:
                        pdt = datetime.strptime(pub, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc).astimezone(IST)
                    except Exception:
                        continue
                    if pdt >= cutoff24:
                        real24 += 1
                    if pdt.date() == started.date():
                        real_today += 1
                census[slug] = {"real24": real24, "guard24": guard24_wide.get(cid, 0), "real_today": real_today}
                proj_today += real_today
                # Off-script comparison only makes sense for Whop channels:
                # glitch/dread/money-mechanics/empires-fall publish through
                # the EYK pipelines, which never write the guard log (their
                # own upload logs are the record). They still count toward
                # the project-wide upload ceiling above.
                if slug not in NON_WHOP and real24 > guard24_wide.get(cid, 0):
                    offscript.append(f"{slug} real={real24} guard={guard24_wide.get(cid, 0)}")
            except Exception:
                census[slug] = {"error": True}
        metrics["project_uploads_today_ist"] = proj_today
        metrics["census_channels_ok"] = sum(1 for v in census.values() if "error" not in v)
        if offscript:
            issue("off-script-uploads", "warn",
                  "uploads on YouTube exceed guard-log counts (made outside yt_upload.py, invisible to caps): " + "; ".join(offscript))
        if proj_today >= 95:
            issue("project-upload-ceiling", "critical",
                  f"{proj_today} uploads project-wide today (IST) vs the 100/day console ceiling")
        elif proj_today >= 80:
            issue("project-upload-ceiling", "warn",
                  f"{proj_today} uploads project-wide today (IST), approaching the 100/day console ceiling")
    except Exception as e:
        issue("census-failed", "warn", str(e)[:120])

    # ---------- 11. daily backup of critical state (single-copy hole fix) ----------
    try:
        import shutil
        day = started.strftime("%Y-%m-%d")
        bdir = f"{BASE}/backups/{day}"
        crit = ["yt-oauth.json", "submissions-ledger.json", "upload-guard-log.json",
                "channel-campaign-map.json", "workflow-state.json", "upload-caps.json"]
        if not os.path.isdir(bdir):
            os.makedirs(bdir, exist_ok=True)
            for fn in crit:
                src = os.path.join(BASE, fn)
                if os.path.isfile(src):
                    shutil.copy2(src, os.path.join(bdir, fn))
            fixed.append({"key": "state-backup", "action": f"daily state backup written to backups/{day} ({len(crit)} files)"})
            old = sorted(d for d in os.listdir(f"{BASE}/backups")
                         if os.path.isdir(f"{BASE}/backups/{d}"))[:-7]
            for d in old:
                shutil.rmtree(f"{BASE}/backups/{d}", ignore_errors=True)
        metrics["state_backup_today"] = os.path.isdir(bdir)
    except Exception as e:
        issue("state-backup-failed", "warn", str(e)[:120])

    json.dump(state, open(STATE_F, "w"), indent=1)
    print(json.dumps({"ran_at_ist": started.strftime("%Y-%m-%d %H:%M IST"),
                      "production_stopped": stopped, "metrics": metrics,
                      "fixed": fixed, "issues": issues,
                      "ok": not any(i["severity"] == "critical" for i in issues)}, indent=1))

if __name__ == "__main__":
    main()
