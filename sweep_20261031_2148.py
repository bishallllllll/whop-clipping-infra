#!/usr/bin/env python3
"""21:48 all-lane sweep: passer set + lane text filters on the 16:19 pull."""
import json, re

inv = json.load(open('/home/hatch/workspace/whop-clipping/whop-public-inventory.json'))
print('gen:', inv['generated_at_utc'], '| n:', len(inv['campaigns']))

def left(c):
    t, s = c.get('budget_total'), c.get('budget_spent')
    return round((t - s) / t * 100, 1) if t and s is not None else None

def ytu(c):
    pp = c.get('views_to_unlock_per_platform') or {}
    if pp.get('youtube') is not None:
        return pp['youtube']
    return ((c.get('platform_rows') or {}).get('youtube') or {}).get('views_to_unlock_derived')

def ytrm(c):
    row = (c.get('platform_rows') or {}).get('youtube') or {}
    return row.get('rate_per_1k'), row.get('min_payout'), row.get('max_payout')

passers = []
for c in inv['campaigns']:
    if not (c.get('status') or '').startswith('Accepting'):
        continue
    if 'youtube' not in (c.get('platform_rows') or {}):
        continue
    u, lp = ytu(c), left(c)
    if u is None or u > 5000 or lp is None or lp < 15:
        continue
    passers.append(c)
print('passer count:', len(passers))

LANES = {
    'FOUNDER CODEX money/finance': ['money', 'finance', 'trading', 'invest', 'wealth', 'entrepreneur', 'millionaire', 'forex', 'prop firm', 'business'],
    'FORGEGUI roblox': ['roblox'],
    'FORTNITE': ['fortnite'],
    'CLIPCRAVE music': ['bass', 'dubstep', 'drum and bass', 'dnb', 'dj ', 'music', 'song', 'artist'],
    'CLIPHUSTLE housing': ['house', 'home', 'real estate', 'tiny home', 'build', 'construction', 'foldable'],
    'LEDGERLENS health': ['health', 'peptide', 'fitness', 'weight', 'supplement', 'longevity', 'gym'],
    'FAITH sermon': ['sermon', 'pastor', 'church', 'faith', 'bible', 'jesus', 'gospel', 'prayer', 'god'],
    'BLIND BOX toy/unbox': ['toy', 'unbox', 'blind box', 'mini brands', 'collect', 'pack'],
    'GAMING streamer': ['gaming', 'stream', 'twitch', 'kick', 'gameplay', 'game'],
    'REUBEN self-improve': ['motivat', 'discipline', 'mindset', 'growth', 'self'],
    'TRENDSNIP podcast': ['podcast'],
    'CLIPARENA sports/cards': ['sport', 'card', 'nfl', 'nba', 'football', 'soccer', 'pack rip'],
}
for lane, toks in LANES.items():
    print(f'--- {lane} ---')
    seen = set()
    for c in passers:
        hay = ((c['name'] or '') + ' ' + (c.get('description') or '')).lower()
        if any(t in hay for t in toks) and c['campaign_id'] not in seen:
            seen.add(c['campaign_id'])
            r, mn, mx = ytrm(c)
            print(f"  {c['name']} | unlock {ytu(c)} | left {left(c)}% | ${r}/1K | id={c['campaign_id']}")

print('--- ROBLOX-text, ALL campaigns (any passer status) ---')
for c in inv['campaigns']:
    hay = ((c['name'] or '') + ' ' + (c.get('description') or '')).lower()
    if 'roblox' in hay:
        r, mn, mx = ytrm(c)
        print(f"  {c['name']} | status={c.get('status')} | YT ${r}/1K unlock {ytu(c)} left {left(c)}% | id={c['campaign_id']}")
