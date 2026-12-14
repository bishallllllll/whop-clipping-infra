#!/usr/bin/env python3
"""
Daily Whop campaign scout via Apify.
Runs fayoussef/whop-clipping-campaigns-scraper, filters for worthwhile
campaigns, and appends new finds to the campaign registry.

Usage: ./scout_whop.py [--full]   (--full = unfiltered pull, default is filtered)
"""
import json, subprocess, sys, os, datetime

ACTOR = "fayoussef~whop-clipping-campaigns-scraper"
CLI = os.path.expanduser("~/workspace/custom-connectors/custom.legacy-apify/bin/apify-actor")
REGISTRY = os.path.expanduser("~/workspace/whop-clipping/campaigns.md")
SEEN_FILE = os.path.expanduser("~/workspace/whop-clipping/scout_seen.json")

import sys
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response
import urllib.parse, urllib.request, time

APIFY_BASE = "https://api.apify.com/v2"

def apify(method, path, body=None, params=None):
    url = APIFY_BASE + path
    if params:
        url += "?" + urllib.parse.urlencode(params)
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(url, data=data,
        headers={"Content-Type": "application/json"} if data else {}, method=method)
    add_surrogate_to_request(req, "custom.apify", allowed_hosts=["api.apify.com"])
    with urllib.request.urlopen(req, timeout=120) as resp:
        return read_json_response(resp)

def run_actor(inp):
    run = apify("POST", "/acts/fayoussef~whop-clipping-campaigns-scraper/runs", body=inp)
    run_id = run["data"]["id"]
    dataset = run["data"]["defaultDatasetId"]
    for _ in range(30):
        st = apify("GET", f"/actor-runs/{run_id}")
        if st["data"]["status"] == "SUCCEEDED":
            break
        time.sleep(10)
    items = apify("GET", f"/datasets/{dataset}/items",
                  params={"limit": 200, "clean": "true"})
    return items

def campaign_url(item):
    # free plan withholds campaignUrl, but the id maps to the contentrewards pattern
    return f"https://contentrewards.com/c/campaigns/{item['id']}"

def main():
    full = "--full" in sys.argv
    if full:
        inp = {"maxItems": 100, "sortBy": "budgetLeft",
               "proxyConfiguration": {"useApifyProxy": True}}
    else:
        inp = {"platforms": ["youtube"], "minRewardPerThousand": 1,
               "minBudgetLeftUsd": 300, "maxItems": 50, "sortBy": "budgetLeft",
               "proxyConfiguration": {"useApifyProxy": True}}
    items = run_actor(inp)

    seen = {}
    if os.path.exists(SEEN_FILE):
        seen = json.load(open(SEEN_FILE))

    new_lines = []
    for it in items:
        cid = it["id"]
        if cid in seen:
            continue
        seen[cid] = datetime.datetime.now(datetime.timezone.utc).isoformat()
        plats = ",".join(it.get("socialPlatforms", []))
        new_lines.append(
            f"- {it['title']} — ${it['rewardPerThousandUsd']}/1K, "
            f"${it['budgetLeftUsd']:,.0f} left ({it['progressPercentage']:.0f}% spent), "
            f"platforms: {plats}, creators: {it.get('creatorsCount')}, "
            f"verified: {it.get('isVerified')}, apply: {it.get('requiresApplication')}\n"
            f"  {campaign_url(it)}")

    json.dump(seen, open(SEEN_FILE, "w"), indent=1)

    if new_lines:
        with open(REGISTRY, "a") as f:
            f.write(f"\n## Scout {datetime.date.today().isoformat()} ({len(new_lines)} new)\n")
            f.write("\n".join(new_lines) + "\n")
    print(f"scouted {len(items)} campaigns, {len(new_lines)} new")
    for l in new_lines:
        print(l)

if __name__ == "__main__":
    main()
