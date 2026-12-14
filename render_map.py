#!/usr/bin/env python3
"""Render the human-readable map + per-channel campaigns.json from
channel-campaign-map.json — the single routing source of truth.
Run after every edit to the map:
    python3 ~/workspace/whop-clipping/render_map.py
"""
import json, os

BASE = os.path.expanduser("~/workspace/whop-clipping")
MAP = json.load(open(os.path.join(BASE, "channel-campaign-map.json")))
campaigns = MAP["campaigns"]
channels = MAP["channels"]

STATUS_ICON = {
    "live": "🟢 LIVE", "thin": "🟡 THIN", "not-accepting": "🔴 NOT ACCEPTING",
    "gated": "⛔ GATED", "dead": "⚫ DEAD", "yt-no": "⚪ NO-YT", "verify": "❓ VERIFY",
}

lines = []
lines.append("# Whop Channel → Campaign Map")
lines.append("")
lines.append(f"_Generated from `channel-campaign-map.json` by render_map.py — edit the JSON, never this file._")
lines.append(f"_Map built: {MAP['generated']}_")
lines.append("")
lines.append(f"Status legend: {MAP['status_legend']}")
lines.append("")
lines.append("## By channel (the daily routing table)")
lines.append("")
for slug, ch in channels.items():
    lines.append(f"### {ch['name']} (`{slug}`) — {ch['lane']} · warmup cap {ch['warmup_cap_per_day']}/day")
    if ch.get("note"):
        lines.append(f"_{ch['note']}_")
    lines.append("")
    lines.append("| Campaign | Rate (YT) | Tier | Status | Budget left |")
    lines.append("|---|---|---|---|---|")
    for cslug in ch["campaigns"]:
        c = campaigns[cslug]
        budget = f"${c['budget_left_usd']:,}" if c.get("budget_left_usd") is not None else (f"${c['budget_left']:,}" if c.get("budget_left") is not None else "—")
        rate = c.get("rate") or (f"${c['yt_rate']}/1K" if c.get("yt_rate") is not None else "—")
        lines.append(f"| {c['name']} | {rate} | {c.get('tier','-')} | {STATUS_ICON.get(c['status'], c['status'])} (as of {c.get('status_asof','?')}) | {budget} |")
    lines.append("")
    for cslug in ch["campaigns"]:
        c = campaigns[cslug]
        if c.get("notes"):
            lines.append(f"- **{c['name']}**: {c['notes']}")
    lines.append("")

lines.append("## Unassigned / no-YouTube campaigns")
lines.append("")
lines.append("| Campaign | Rate | Status | Notes |")
lines.append("|---|---|---|---|")
for u in MAP.get("unassigned_or_no_yt", []):
    lines.append(f"| {u['campaign']} | {u.get('rate','-')} | {STATUS_ICON.get(u['status'], u['status'])} | {u.get('notes','')} |")
lines.append("")
lines.append("## Conflicts to resolve")
lines.append("")
for c in MAP.get("conflicts_to_resolve", []):
    lines.append(f"- {c}")
lines.append("")
lines.append(f"Update rule: {MAP['update_rule']}")
lines.append("")

open(os.path.join(BASE, "channel-campaign-map.md"), "w").write("\n".join(lines))

# Per-channel campaigns.json — the files the cron bodies tell workers to read.
written, skipped = [], []
for slug, ch in channels.items():
    folder = os.path.join(BASE, slug)
    if not os.path.isdir(folder):
        skipped.append(slug)
        continue
    data = {
        "channel": slug,
        "channel_name": ch["name"],
        "channel_id": ch["channel_id"],
        "lane": ch["lane"],
        "warmup_cap_per_day": ch["warmup_cap_per_day"],
        "campaigns": [],
        "_source": "GENERATED from ~/workspace/whop-clipping/channel-campaign-map.json by render_map.py — do not hand-edit",
    }
    for cslug in ch["campaigns"]:
        c = campaigns[cslug]
        data["campaigns"].append({
            "slug": cslug,
            "name": c["name"],
            "campaign_id": c.get("id"),
            "rate_youtube": c.get("rate") or (f"${c['yt_rate']}/1K" if c.get("yt_rate") is not None else None),
            "tier": c.get("tier"),
            "status": c["status"],
            "status_asof": c.get("status_asof"),
            "budget_left_usd": c.get("budget_left_usd"),
            "assigned_here": True,
            "actually_submitted_here": slug in c.get("actual_submitted_on", []),
            "notes": c.get("notes", ""),
            "rules_and_footage": "see ~/workspace/whop-clipping/campaigns.md",
        })
    json.dump(data, open(os.path.join(folder, "campaigns.json"), "w"), indent=1)
    written.append(slug)

print(f"MD written. per-channel campaigns.json: {len(written)} written ({', '.join(written)}); skipped (no folder): {', '.join(skipped) or 'none'}")
