#!/usr/bin/env python3
"""All-lane sweep filter, 2026-10-31 15:48 IST. Passer set + Fortnite lookup on the 689 pull."""
import json, re

inv = json.load(open('/home/hatch/workspace/whop-clipping/whop-public-inventory.json'))
print('inventory gen:', inv['generated_at_utc'], '| campaigns:', len(inv['campaigns']))

def left_pct(c):
    t, s = c.get('budget_total'), c.get('budget_spent')
    if t and s is not None:
        return round((t - s) / t * 100, 1)
    return None

def yt_unlock(c):
    pp = c.get('views_to_unlock_per_platform') or {}
    if pp.get('youtube') is not None:
        return pp['youtube']
    row = (c.get('platform_rows') or {}).get('youtube') or {}
    return row.get('views_to_unlock_derived')

def yt_rate_min(c):
    row = (c.get('platform_rows') or {}).get('youtube') or {}
    return row.get('rate_per_1k'), row.get('min_payout'), row.get('max_payout')

statuses = {}
for c in inv['campaigns']:
    statuses[c.get('status')] = statuses.get(c.get('status'), 0) + 1
print('statuses:', statuses)

passers = []
for c in inv['campaigns']:
    st = (c.get('status') or '')
    if not st.startswith('Accepting'):
        continue
    if 'youtube' not in (c.get('platform_rows') or {}):
        continue
    u = yt_unlock(c)
    if u is None or u > 5000:
        continue
    lp = left_pct(c)
    if lp is None or lp < 15:
        continue
    passers.append(c)
print('passer count (Accepting + YT + unlock<=5000 + left>=15%):', len(passers))

DECIDED_TOKENS = [
    'g2g', 'zeds', 'boxabl', 'kyle', 'jacob', 'scrub', 'bryan', 'manson', 'mr. pa', 'mr pa',
    'bucket', 'benitez', 'gym molly', 'reuben', 'parkerryt', 'bobby', '2 bears', 'bilf',
    'personal podcast', 'higgsfield', 'iced coffee', 'ipx', 'alliance', 'cryptonary', 'hoodrich',
    'zeekin', 'flyquest', 'irubyana', 'sandbox', 'living room', 'fintech', 'skiimask', 'furrier',
    'mschf', 'humanagains', 'stream house', 'dopeboyoli', 'nyz', 'preme', 'ricky hilfiger',
    'viral.clipz', 'bropacks', 'backrooms', 'blond', 'altcryptocast', 'laud', 'zach adkins',
    'jay dyer', 'kartalk', 'ohayo', 'candyshorts', 'zachariah', 'phill show', 'jake shane',
    'wholesale', 'sgnl', 'alex trent', 'kanine', 'flightdeck', 'maxim', 'hardscope', 'atc',
    'arrafund', 'minogue', 'todd v', 'customuse', 'async', 'roblox', 'strade', 'alpha futures',
    'kai cenat', 'lovable', 'freedrama', 'capybara', 'mini brands', 'daise', 'oz ali',
    'rolling stone', 'millie moon', 'rascals', 'nao', 'overglow', 'vinylai', 'mw4', 'ayrton',
    'ruben atienza', 'fundingpips', 'antoine', 'fortnite', 'bios', 'zonewars', '1v1',
    'huss valley', 'freezertarps', 'juvon', 'delta sweep', 'slime', 'diegoloveless', 'lany',
    'daimon', 'chris heyn', 'don benitez', 'hard scope', 'hardscope', 'clipfarm', 'oceans',
    'seedthoughts', 'seersays', 'trendsnip', 'bears', 'money roll', 'map', 'sweep',
]
def norm(s):
    return re.sub(r'[^a-z0-9 ]', '', (s or '').lower())

remainder = []
decided = 0
for c in passers:
    n = norm(c['name'])
    if any(t in n for t in DECIDED_TOKENS):
        decided += 1
    else:
        remainder.append(c)
print('auto-decided by token:', decided, '| remainder:', len(remainder))
for c in remainder:
    r, mn, mx = yt_rate_min(c)
    print(f"REMAINDER | {c['name']} | id={c['campaign_id']} | YT ${r}/1K min ${mn} max ${mx} unlock {yt_unlock(c)} left {left_pct(c)}% creators {c.get('creators')} files {c.get('files_count')} hidden={c.get('files_rules_content_hidden')} | {(c.get('description') or '')[:150]}")

print('--- passer names (compact) ---')
for c in passers:
    print(f"- {c['name']} | unlock {yt_unlock(c)} | left {left_pct(c)}%")

print('--- Fortnite-text campaigns (all, any status) ---')
for c in inv['campaigns']:
    hay = ((c.get('name') or '') + ' ' + (c.get('description') or '')).lower()
    if 'fortnite' in hay:
        r, mn, mx = yt_rate_min(c)
        print(f"FORTNITE | {c['name']} | id={c['campaign_id']} | status={c.get('status')} | YT ${r}/1K min ${mn} max ${mx} unlock {yt_unlock(c)} left {left_pct(c)}% creators {c.get('creators')}")
