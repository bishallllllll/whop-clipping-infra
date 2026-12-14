#!/usr/bin/env python3
"""Joined-campaign budget checker (built 2026-10-23, Bishal's order).

For every joined campaign in channel-campaign-map.json that has a full
campaign UUID, fetch its public contentrewards.com page (server-rendered,
no login) and read:
  - budget total / spent (JSON blob: budgetCents, budgetSpentCents)
    with a fallback to the visible "$X remaining" text
  - accept state ("Accepting clips" / "Paused")

Then:
  - campaigns-meta.json (dashboard money source) gets the fresh
    budget_left_usd + budget_asof for every successfully checked campaign.
  - channel-campaign-map.json: a campaign at $0 remaining flips to
    status "dead"; a paused / not-accepting one flips to "not-accepting";
    a previously dead/not-accepting one that is live again flips back to
    "live" (reported as reopened). render_map.py is re-run so the MD map
    and every per-channel campaigns.json update with it.
  - yt_upload.py refuses uploads for map-dead campaigns (BUDGET_BLOCK),
    and the submit watchers skip them — upload + submission stop together.

SIGNED-IN GUARD (2026-11-02): a campaign whose map status_asof carries a
live-read marker — "(signed-in" (including "(signed-in join)") or
"(submit-time live read)" — is governed
by that signed-in figure. A public read NEVER overwrites its
budget_left_usd or its status (the public checker overwrote signed-in
figures 5 times Nov 1-2, each repaired by hand). Public figures for such
rows go to budget_left_public_usd / budget_public_asof only, in both the
map and campaigns-meta.json, so the public trend is still recorded.

Stops politely on HTTP 403/429 (reports partial, flips nothing further).
Prints one JSON report to stdout.
"""
import json, os, re, subprocess, sys, time, urllib.request, urllib.error
from datetime import datetime, timezone, timedelta

BASE = os.path.expanduser("~/workspace/whop-clipping")
IST = timezone(timedelta(hours=5, minutes=30))
UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36"}

def load(path, default):
    try:
        return json.load(open(path))
    except Exception:
        return default

def fetch(uid):
    req = urllib.request.Request(
        f"https://contentrewards.com/c/campaigns/{uid}", headers=UA)
    with urllib.request.urlopen(req, timeout=25) as r:
        return r.read().decode("utf-8", "ignore")

def parse(html):
    out = {"remaining": None, "total": None, "spent": None,
           "accepting": None, "paused": None}
    totals = re.findall(r'budgetCents\\?"?\s*:\s*(\d+)', html)
    spents = re.findall(r'budgetSpentCents\\?"?\s*:\s*(\d+)', html)
    if totals and spents:
        out["total"] = int(totals[0]) / 100.0
        out["spent"] = int(spents[0]) / 100.0
        out["remaining"] = round(out["total"] - out["spent"], 2)
    if out["remaining"] is None:
        text = re.sub(r"<!--.*?-->", " ", html)
        text = re.sub(r"<[^>]+>", " ", text)
        m = re.search(r"\$\s*([\d,]+(?:\.\d{1,2})?)\s*remaining", text)
        if m:
            out["remaining"] = float(m.group(1).replace(",", ""))
    out["accepting"] = "Accepting clips" in html
    out["paused"] = ("Paused" in html) and not out["accepting"]
    return out

def main():
    only = sys.argv[1:] or None
    cmap = load(f"{BASE}/channel-campaign-map.json", {})
    meta = load(f"{BASE}/dashboard/campaigns-meta.json", {"campaigns": {}})
    meta.setdefault("campaigns", {})
    today = datetime.now(IST).strftime("%Y-%m-%d")
    now_ist = datetime.now(IST).strftime("%Y-%m-%d %H:%M IST")

    targets = {}
    for slug, c in cmap.get("campaigns", {}).items():
        uid = c.get("id") or ""
        if len(uid) == 36:
            targets[slug] = (uid, c)
    no_id = [s for s, c in cmap.get("campaigns", {}).items()
             if not (c.get("id") and len(c["id"]) == 36)]

    report = {"checked": {}, "flipped_dead": [], "flipped_not_accepting": [],
              "reopened": [], "no_id_on_file": no_id, "errors": {},
              "blocked_by_site": False}
    changed = False

    for slug, (uid, c) in targets.items():
        if only and slug not in only:
            continue
        try:
            html = fetch(uid)
        except urllib.error.HTTPError as e:
            report["errors"][slug] = f"HTTP {e.code}"
            if e.code in (403, 429):
                report["blocked_by_site"] = True
                break
            continue
        except Exception as e:
            report["errors"][slug] = str(e)[:120]
            continue
        p = parse(html)
        if p["remaining"] is None and not p["accepting"] and not p["paused"]:
            report["errors"][slug] = "page parsed empty (no budget, no accept state)"
            continue
        # SIGNED-IN GUARD (2026-11-02): a campaign whose map status_asof
        # carries a live-read marker — "(signed-in)" or "(submit-time live
        # read)" — is governed by that signed-in figure. A public read must
        # NEVER overwrite its budget_left_usd or its status (5 overwrites
        # Nov 1-2, each repaired by hand). Public figures go to *_public_*
        # keys only, so the public trend is still recorded.
        asof_mark = c.get("status_asof") or ""
        governed = ("(signed-in" in asof_mark) or ("(submit-time live read)" in asof_mark)
        report["checked"][slug] = {
            "remaining_usd": p["remaining"], "total_usd": p["total"],
            "spent_usd": p["spent"], "accepting": p["accepting"],
            "paused": p["paused"], "was_status": c.get("status"),
            "governed_signed_in": governed}
        # dashboard money source
        entry = meta["campaigns"].setdefault(slug, {"name": c["name"], "rate": c.get("rate", c.get("yt_rate")), "earned_usd": 0.0})
        if governed:
            if p["remaining"] is not None:
                if cmap["campaigns"][slug].get("budget_left_public_usd") != p["remaining"]:
                    cmap["campaigns"][slug]["budget_left_public_usd"] = p["remaining"]
                    cmap["campaigns"][slug]["budget_public_asof"] = today
                    changed = True
                if entry.get("budget_left_public_usd") != p["remaining"]:
                    entry["budget_left_public_usd"] = p["remaining"]
                    entry["budget_public_asof"] = today
                    changed = True
        elif p["remaining"] is not None:
            entry["budget_left_usd"] = p["remaining"]
            entry["budget_asof"] = today
            if slug in cmap["campaigns"]:
                cmap["campaigns"][slug]["budget_left_usd"] = p["remaining"]
            changed = True
        # status flips (never override gated/yt-no/verify, or a
        # signed-in-governed row, by public budget alone)
        cur = c.get("status")
        if cur not in ("gated", "yt-no", "verify") and not governed:
            new = cur
            if p["remaining"] is not None and p["remaining"] <= 0:
                new = "dead"
            elif p["paused"] or (p["accepting"] is False and p["remaining"]):
                new = "not-accepting"
            elif p["accepting"] and cur in ("dead", "not-accepting"):
                new = "live"
            if new != cur:
                cmap["campaigns"][slug]["status"] = new
                cmap["campaigns"][slug]["status_asof"] = today
                cmap["campaigns"][slug]["notes"] = (
                    (c.get("notes", "") +
                     f" [Budget checker {now_ist}: remaining=${p['remaining']}, "
                     f"accepting={p['accepting']}, paused={p['paused']} → status {cur}→{new}.]").strip())
                if new == "dead":
                    report["flipped_dead"].append(slug)
                elif new == "not-accepting":
                    report["flipped_not_accepting"].append(slug)
                elif new == "live":
                    report["reopened"].append(slug)
                changed = True
        time.sleep(2)

    if changed:
        json.dump(meta, open(f"{BASE}/dashboard/campaigns-meta.json", "w"), indent=1)
        json.dump(cmap, open(f"{BASE}/channel-campaign-map.json", "w"), indent=1)
        subprocess.run([sys.executable, f"{BASE}/render_map.py"],
                       capture_output=True, text=True)
    report["map_changed"] = changed
    print(json.dumps(report, indent=1))

if __name__ == "__main__":
    main()
