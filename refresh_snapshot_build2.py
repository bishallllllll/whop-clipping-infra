import json, collections, datetime, os, re
from zoneinfo import ZoneInfo
BASE = os.path.expanduser("~/workspace/whop-clipping")
OUT = os.path.join(BASE, "snapshot-chunks")
os.makedirs(OUT, exist_ok=True)
def load(n):
    with open(os.path.join(BASE, n)) as f:
        return json.load(f)
m = load("channel-campaign-map.json")
led = load("submissions-ledger.json")
caps = load("upload-caps.json")
ws = load("workflow-state.json")
entries = led["entries"]

# ---- carried forward verbatim from previous snapshot (getSnapshot 2026-12-11 04:51 IST) ----
BLOCKERS = [
 {"title": "Kanine Sets — not upload-ready", "detail": "Icon owed, yt_upload.py OAuth missing (needs Bishal's consent click), warm-up started. Caps 3/day / 120 min once unblocked."},
 {"title": "LedgerLens — re-auth code needed", "detail": "Carried over at the Dec 9 resume as a known blocker. Lane lock: Jacob Nachinson only, mandatory transcript twin check."},
 {"title": "TrendSnip — go-ahead pending", "detail": "Carried over at the Dec 9 resume. TrendSnip currently routes Solved + BILF only."},
 {"title": "MindBloom — chain blocker", "detail": "Carried over at the Dec 9 resume. MindBloom stays lane-pure faith, no Jacob; currently paused at 0 in the warm-up plan."},
 {"title": "Reuben — ship pending", "detail": "Reuben banner open; RepCircuit routes Reuben A Geimah + Gym Molly."},
 {"title": "Kyle Kirshner campaign is dead ($0 left)", "detail": "Founder Codex's assigned campaign shows $0 budget left in the map — it needs a live replacement route; every channel must have a campaign (Bishal 2026-10-28)."},
 {"title": "Three channels show no campaign in the channel list", "detail": "ClipCrave, ForgeGUI Clips (LootLocker slug) and Fortnite Money Roll Clips have an empty campaigns list on their channel entry in channel-campaign-map.json. Note the map disagrees with itself for LootLocker: the ForgeGUI campaign lists lootlocker as assigned while the channel entry lists none — the channel entry is what the Channels tab shows."},
 {"title": "G2G on ClipArena — approved, $0 earned so far", "detail": "All three G2G clips Approved (44, 44 and 3 views, checked Dec 9). At $1.50/1K a clip needs ~1,667 views to hit the $2.50 minimum, so none is close yet."},
]
RULES = [
 "3 clips per channel per day, spread across the day — 120-minute minimum spacing on the same channel; different channels unaffected.",
 "Lane locks: ClipArena sports/cards + G2G only · ClipHustle Boxabl Official exclusive · Founder Codex Antoine + Kyle · TrendSnip Solved + BILF only · LedgerLens Jacob only · SeerSays Bobby/Bryan only · MindBloom lane-pure faith, no Jacob · SeedThoughts retention-repair only · Blind Box Hunt Mr. Pa only.",
 "Minimum + 1: every clip runs its campaign's minimum length + ~1s, with the single best moment inside the first 3 seconds.",
 "Retention first: optimise chose-to-view, average view duration and % viewed — no volume padding. Submit-paced: never upload unless main can submit within 20 minutes.",
 "Music if allowed: every cut carries a ducked bed unless the brief bans it or mandates source-only.",
 "Twin gate: transcript trigram similarity >65% vs an already-submitted clip = BLOCK. Title matching is not duplicate detection.",
 "Titles ≤60 chars including mandated tags; the hook portion ≤45 chars when mandated tags push past 60. Metadata is sole author of titles/descriptions/tags, from the final transcript.",
 "Boxabl Official: celebrity face/moment opens the clip in the first 2–3s, from the pre-approved list only; whole home shown, BOXABL on screen/out loud, positive only, no Kanye ever.",
 "Ship authority — main chat only: nothing ships without main-chat review; the Clipping Alerts side chat is issues-only.",
 "If a day's run is missed, blocked or failed, the main agent takes it over manually the same day — never defer to the next cron.",
 "Blocker isolation: a sign-in or token blocker pauses only the affected channel/campaign; everything else keeps moving.",
 "VM rule: cutting is done by the editor agent only — the spot VM is never started for cutting, and is always shut down when not in use.",
]
SCHEDULES = [
 {"name": "Campaign scout", "cadence": "Daily ~05:00 IST", "what": "Scans Whop for new campaigns; favours ≤1,000-view unlocks to reach minimum payout first."},
 {"name": "Planner", "cadence": "Daily ~05:20 IST", "what": "Plans the day's channel slots from the map, caps and stockpile."},
 {"name": "Founder Codex run", "cadence": "Daily ~05:30 IST", "what": "First channel run of the day; other channel runs follow through the day at 3/day, 120-min spacing."},
 {"name": "15 daily channel runs + monitors", "cadence": "Daily", "what": "One run per fleet channel plus scout/planner/monitor jobs — 29 recurring clipping crons re-enabled at the Dec 9 resume."},
 {"name": "Performance review", "cadence": "Every 48 hours", "what": "Analyses what is working and what is not across the fleet and fixes it — never uploads or submits itself."},
 {"name": "Dashboard feed", "cadence": "Evenings", "what": "Pushes the latest checker snapshot to the Whop Clipping Dashboard space."},
 {"name": "This hub's refresh", "cadence": "Daily", "what": "Re-reads channel-campaign-map.json, submissions-ledger.json, upload-caps.json and workflow-state.json and updates this page."},
]

# ---- meta ----
now_ist = datetime.datetime.now(ZoneInfo("Asia/Kolkata")).strftime("%Y-%m-%d %H:%M IST")
status_counts = collections.Counter(e.get("status", "") for e in entries.values())
by_camp = {}
for e in entries.values():
    c = e.get("campaign", "")
    d = by_camp.setdefault(c, {"campaign": c, "total": 0, "pending": 0, "approved": 0, "rejected": 0})
    d["total"] += 1
    if e.get("status") == "Pending": d["pending"] += 1
    elif e.get("status") == "Approved": d["approved"] += 1
    elif e.get("status") == "Rejected": d["rejected"] += 1
sbc = sorted(by_camp.values(), key=lambda d: (-d["total"], d["campaign"]))
camps = m["campaigns"]
live = [c for c in camps.values() if c.get("status") == "live"]
def bleft(c):
    v = c.get("budget_left_usd")
    return v if isinstance(v, (int, float)) else None
budget_live = round(sum(bleft(c) for c in live if bleft(c) is not None), 2)
budget_all = round(sum(bleft(c) for c in camps.values() if bleft(c) is not None), 2)
paused_note = re.search(r"previously paused[^)]*", ws.get("production_stopped_since", ""))
resumed_note = ws.get("production_stopped_by", "") + (f" ({paused_note.group(0)})" if paused_note else "")
meta = {
 "generated_at_ist": now_ist,
 "workflow": {"production_stopped": bool(ws.get("production_stopped", False)),
              "resumed_note": resumed_note,
              "session_target": ws.get("session_target_note", "")},
 "totals": {"submissions": len(entries),
            "pending": status_counts.get("Pending", 0),
            "approved": status_counts.get("Approved", 0),
            "rejected": status_counts.get("Rejected", 0),
            "channels": len(m["channels"]),
            "campaigns_total": len(camps),
            "campaigns_live": len(live),
            "budget_left_live_usd": budget_live,
            "budget_left_all_usd": budget_all},
 "submissions_by_status": dict(status_counts),
 "submissions_by_campaign": sbc,
 "blockers": BLOCKERS,
 "rules": RULES,
 "schedules": SCHEDULES,
}

# ---- channels ----
channels = []
for slug, ch in m["channels"].items():
    cap = caps.get(slug, {})
    channels.append({
        "slug": slug, "name": ch.get("name", ""), "channel_id": ch.get("channel_id", ""),
        "lane": ch.get("lane", ""), "campaigns": list(ch.get("campaigns", []) or []),
        "cap_per_day": cap.get("daily_max", 3), "spacing_min": cap.get("min_spacing_min", 120),
        "note": (ch.get("note", "") or "")[:300],
    })

# ---- campaigns ----
campaigns = []
for slug, c in camps.items():
    cpm = c.get("cpm_usd", c.get("rate", c.get("cpm", "")))
    if cpm is None: cpm = ""
    elif not isinstance(cpm, str): cpm = str(cpm)
    campaigns.append({
        "slug": slug, "name": c.get("name", ""), "status": c.get("status", ""),
        "budget_left_usd": bleft(c), "cpm": cpm,
        "assigned": list(c.get("assigned", []) or []),
    })

# ---- recent ----
def sort_key(e):
    return (e.get("submitted_at_ist") or e.get("submitted_at") or e.get("submitted")
            or e.get("submitted_ist") or e.get("uploaded_at_ist") or "")
def disp_submitted(e):
    return (e.get("submitted") or e.get("submitted_at_ist") or e.get("submitted_at")
            or e.get("submitted_ist") or e.get("uploaded_at_ist") or "")
def recent_row(vid, e):
    views = e.get("views")
    return {"video_id": e.get("video_id") or vid,
            "campaign": e.get("campaign", "") or "",
            "status": e.get("status", "") or "",
            "submitted": disp_submitted(e),
            "views": views if isinstance(views, (int, float)) else 0,
            "url": e.get("url") or f"https://www.youtube.com/watch?v={e.get('video_id') or vid}",
            "channel": e.get("channel", "") or ""}
ordered = sorted(entries.items(), key=lambda kv: sort_key(kv[1]), reverse=True)
recent_1 = [recent_row(v, e) for v, e in ordered[:40]]
recent_2 = [recent_row(v, e) for v, e in ordered[40:80]]

chunks = {"meta": meta, "channels": channels, "campaigns": campaigns,
          "recent_1": recent_1, "recent_2": recent_2}
for k, v in chunks.items():
    s = json.dumps(v, ensure_ascii=False, separators=(",", ":"))
    with open(os.path.join(OUT, k + ".json"), "w") as f:
        f.write(s)
    print(k, "chars:", len(s))
print("TOTALS:", json.dumps(meta["totals"]))
print("BY_STATUS:", json.dumps(dict(status_counts)))
print("MAP generated:", m.get("generated"))
print("recent_1 first/last:", recent_1[0]["video_id"], recent_1[0]["submitted"], "|", recent_1[-1]["video_id"], recent_1[-1]["submitted"])
print("recent_2 first/last:", recent_2[0]["video_id"], recent_2[0]["submitted"], "|", recent_2[-1]["video_id"], recent_2[-1]["submitted"])
print("recent total rows:", len(recent_1) + len(recent_2))
