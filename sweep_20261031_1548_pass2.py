#!/usr/bin/env python3
"""Second-pass classification of the 15:48 sweep remainder (192 names).
Buckets: decided-by-ID, class-kill by description markers, leftover for manual adjudication."""
import json, re

inv = json.load(open('/home/hatch/workspace/whop-clipping/whop-public-inventory.json'))
by_id = {c['campaign_id']: c for c in inv['campaigns']}

# IDs decided in prior sweeps/dossiers (from MEMORY + dossiers).
DECIDED_IDS = {
    '1ccf8238-ca36-4ff3-a6d1-76956d865ada', 'a6e3a983-c8c7-4c4f-ac48-22022b391562',
    'ca687cd4-66d8-4408-bcd9-48208d249841', '8a664a1a-5852-469d-b179-f294fad20799',
    '58064a02-248a-49a7-be87-6011ea6545c7', '60e19a6d-066c-4090-8728-02eb6bd789ef',
    '5c2155e9-d9f6-45c8-9500-e2c5530a6a1e', '4f8f51e7-91b7-4e91-8f6d-ef160f2d0374',
    'c0c37381-e244-4643-98bd-edbff4bc1465', 'cf0481b5-8f9d-4a6d-bd04-e12ab149246a',
    'fff9753d-70cd-495c-b76f-678f2d4a58ec', 'db7f38ed-0000-0000-0000-000000000000',
    'a7c23f43-0000-0000-0000-000000000000', '5412df6c-0000-0000-0000-000000000000',
    '210e40be-0000-0000-0000-000000000000', 'ec401017-0000-0000-0000-000000000000',
    '628310d1-0000-0000-0000-000000000000', '5e5be7d5-0000-0000-0000-000000000000',
    '6d11ea9e-b814-494a-a135-30dcbcc39645', 'f54cf10e-8308-4fb6-a62c-8e8cb8dc09b8',
    'd64ae266-62a8-457e-b210-3ca465d59d3c', '2e7ca35e-4cff-4755-bae8-8f9f5d727c0b',
    '7db74a3b-754c-438e-a342-21a8ae67c61b', 'a016fbcc-f357-441d-b2d1-919bba8777fa',
    'a9b951e0-1dcf-4f3b-80bb-49d25cfb97c8', '8a369320-a980-4367-9064-6c2e4fbe9180',
    'ef765ecc-e1a8-4ba3-ace3-ea58c2597762',
}
# Name-substring decided set, second pass (covers names the token list missed).
DECIDED_NAMES = [
    'hidden stream', 'how to god', 'weight loss animation', 'rare americans', 'trading kannada',
    '800 club', 'matias', 'slayground', 'ai coding', 'amazon prime', 'ava clipping',
    'adaptdefy', 'agent arcade', 'agentplace', 'aixfunded', 'allen stone', 'amino club',
    'andre lawrence', 'animal valley', 'anishort', 'bitcoin rewards', 'boxed', 'barbets',
    'betzillo', 'bisonshield', 'biz2gig', 'bootcamp', 'brenduh', 'brettlifts', 'matrixos',
    'orgn', 'buildable', 'harry gold', 'csland', 'cardtruth', 'cheatgpt', 'clever tiny homes',
    "clip don", 'pb blake', 'clip2earn', 'clipback', 'clipclops', 'laud', 'clipping campaign 1',
    'ppcleaner', 'sundream', 'dad built', 'dahi', 'dana kemp', 'danny kim', 'dhan aziz',
    'dimaggiovoss', 'dillon danis', 'dovy', 'drivephase', 'driveitlikestoleit', 'ebx',
    'etcr', 'acequision', 'offshore llc',
]

def left_pct(c):
    t, s = c.get('budget_total'), c.get('budget_spent')
    return round((t - s) / t * 100, 1) if t and s is not None else None

def yt_unlock(c):
    pp = c.get('views_to_unlock_per_platform') or {}
    if pp.get('youtube') is not None:
        return pp['youtube']
    return ((c.get('platform_rows') or {}).get('youtube') or {}).get('views_to_unlock_derived')

def yt_rm(c):
    row = (c.get('platform_rows') or {}).get('youtube') or {}
    return row.get('rate_per_1k'), row.get('min_payout'), row.get('max_payout')

passers = []
for c in inv['campaigns']:
    if not (c.get('status') or '').startswith('Accepting'):
        continue
    if 'youtube' not in (c.get('platform_rows') or {}):
        continue
    u = yt_unlock(c)
    lp = left_pct(c)
    if u is None or u > 5000 or lp is None or lp < 15:
        continue
    passers.append(c)

# Rebuild the first-pass remainder: names NOT matching the first token list.
FIRST_TOKENS = ['g2g', 'zeds', 'boxabl', 'kyle', 'jacob', 'scrub', 'bryan', 'manson', 'mr. pa', 'mr pa',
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
    'daimon', 'chris heyn', 'don benitez', 'hard scope', 'clipfarm', 'oceans',
    'seedthoughts', 'seersays', 'trendsnip', 'bears', 'money roll', 'map', 'sweep']
def norm(s):
    return re.sub(r'[^a-z0-9 ]', '', (s or '').lower())
remainder = [c for c in passers if not any(t in norm(c['name']) for t in FIRST_TOKENS)]
print('remainder:', len(remainder))

by_id_hit, by_name_hit, leftover = [], [], []
for c in remainder:
    n = norm(c['name'])
    if c['campaign_id'] in DECIDED_IDS:
        by_id_hit.append(c)
    elif any(t in n for t in DECIDED_NAMES):
        by_name_hit.append(c)
    else:
        leftover.append(c)
print('decided-by-id:', len(by_id_hit), '| decided-by-name2:', len(by_name_hit), '| leftover:', len(leftover))
for c in leftover:
    r, mn, mx = yt_rm(c)
    print(f"LEFTOVER | {c['name']} | id={c['campaign_id']} | YT ${r}/1K min ${mn} max ${mx} unlock {yt_unlock(c)} left {left_pct(c)}% creators {c.get('creators')} files {c.get('files_count')} hidden={c.get('files_rules_content_hidden')} | {(c.get('description') or '')[:160]}")
