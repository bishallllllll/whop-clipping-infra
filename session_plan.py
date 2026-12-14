#!/usr/bin/env python3
"""Whop production session planner — the 'wiring' between discovery and the VM.

Built 2026-10-23 on Bishal's order: clips are developed in BULK, 70-80 per
sitting. This planner is the automatic link that was missing:

  scout finds campaigns -> main agent vets + joins (browser, main-only)
  -> THIS PLANNER turns every live joined campaign into a cutting plan
  -> production-queue.json feeds the next VM bulk session
  -> session cuts 70-80 clips -> Drive -> VM off -> paced uploads

Rules it plans by:
  - Only campaigns status=live in channel-campaign-map.json, with budget
    left > 0 (fresh figures from dashboard/campaigns-meta.json).
  - Spread rule (Bishal 2026-10-16): never dump the session on one
    campaign — max 20 clips per campaign, round-robin across campaigns.
  - Batch unit is 12 clips (4 sources x 3, the standing SupoClip batch).
  - Session total targets the 70-80 band from workflow-state.json.
  - While workflow-state.json production_stopped=true the plan is
    PREP ONLY — it never starts the VM and neither does the cron that
    runs it. Launching a session is the main agent / loop's job.

Output: production-queue.json + a one-screen JSON summary on stdout.
"""
import json, os
from datetime import datetime, timezone, timedelta

BASE = os.path.expanduser("~/workspace/whop-clipping")
IST = timezone(timedelta(hours=5, minutes=30))
BATCH = 12
PER_CAMPAIGN_MAX = 20

def load(path, default):
    try:
        return json.load(open(path))
    except Exception:
        return default

def main():
    wf = load(f"{BASE}/workflow-state.json", {})
    stopped = bool(wf.get("production_stopped"))
    tmin = int(wf.get("session_target_min", 70))
    tmax = int(wf.get("session_target_max", 80))
    cmap = load(f"{BASE}/channel-campaign-map.json", {})
    meta = load(f"{BASE}/dashboard/campaigns-meta.json", {}).get("campaigns", {})
    caps = load(f"{BASE}/upload-caps.json", {})

    def channel_open(slug):
        # A channel with daily_max 0 in upload-caps.json is PAUSED in code
        # (e.g. mindbloom, Decision C 2026-10-24) — never route to it.
        cfg = caps.get(slug) or caps.get("default") or {}
        return int(cfg.get("daily_max", 6)) > 0

    eligible = []
    blocked = []
    for slug, c in cmap.get("campaigns", {}).items():
        if c.get("status") != "live":
            blocked.append({"campaign": slug, "name": c.get("name", slug),
                            "reason": f"campaign status={c.get('status')} (not live)"})
            continue
        budget = (meta.get(slug) or {}).get("budget_left_usd")
        if budget is not None and budget <= 0:
            blocked.append({"campaign": slug, "name": c.get("name", slug),
                            "reason": "budget exhausted ($0 left)"})
            continue
        assigned = c.get("assigned") or []
        channels = [ch for ch in assigned if channel_open(ch)]
        if not channels:
            blocked.append({"campaign": slug, "name": c.get("name", slug),
                            "reason": f"no open channel — assigned {assigned} all paused (daily_max=0)"})
            continue
        eligible.append({"campaign": slug, "name": c.get("name", slug),
                         "channels": channels, "budget_left_usd": budget})

    # round-robin in batch units until the session band is filled
    plan = {e["campaign"]: dict(e, target_clips=0) for e in eligible}
    total = 0
    order = sorted(eligible, key=lambda e: (e["budget_left_usd"] is None, e["budget_left_usd"] or 0))
    while total < tmin and order:
        progressed = False
        for e in order:
            if total >= tmax:
                break
            cur = plan[e["campaign"]]["target_clips"]
            if cur >= PER_CAMPAIGN_MAX:
                continue
            add = min(BATCH, PER_CAMPAIGN_MAX - cur, tmax - total)
            if add <= 0:
                continue
            plan[e["campaign"]]["target_clips"] += add
            total += add
            progressed = True
        if not progressed:
            break

    queue = [p for p in plan.values() if p["target_clips"] > 0]
    for q in queue:
        q["status"] = "needs_source_check"  # morning pass confirms footage before launch
    out = {
        "planned_at_ist": datetime.now(IST).strftime("%Y-%m-%d %H:%M IST"),
        "production_stopped": stopped,
        "mode": "PREP ONLY — stop order in effect, VM must not start" if stopped else "LAUNCH-READY — main agent / loop may start the VM session",
        "session_target_band": [tmin, tmax],
        "session_total_clips": total,
        "campaigns_eligible": len(eligible),
        "queue": sorted(queue, key=lambda q: -q["target_clips"]),
        "blocked": blocked,
    }
    json.dump(out, open(f"{BASE}/production-queue.json", "w"), indent=1)
    print(json.dumps(out, indent=1))

if __name__ == "__main__":
    main()
