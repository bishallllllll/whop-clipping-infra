#!/usr/bin/env python3
"""Apply the niche-clarity plan (Bishal approved 2026-10-25) to
channel-campaign-map.json: one topic lane per channel, routing (channel lists
AND campaign assigned fields) made consistent. Dead/not-accepting/yt-no
campaigns leave routing lists; gated campaigns stay listed only when they fit
the channel's lane (future lane, production blocked by the gate itself).
Backup is written first; render_map.py must be re-run after this."""
import json, os, shutil

BASE = os.path.expanduser('~/workspace/whop-clipping')
MAP = os.path.join(BASE, 'channel-campaign-map.json')
shutil.copy(MAP, os.path.join(BASE, 'backups',
    'channel-campaign-map-pre-niche-clarity-20261025.json'))
m = json.load(open(MAP))
ch, ca = m['channels'], m['campaigns']
PLAN_NOTE = ' [Niche-clarity routing 2026-10-25: single lane per channel.]'

def set_channel(slug, lane, campaigns, note=None):
    ch[slug]['lane'] = lane
    ch[slug]['campaigns'] = campaigns
    if note is not None:
        ch[slug]['note'] = note

def unroute(cslug, why):
    ca[cslug]['assigned'] = []
    ca[cslug]['notes'] = ca[cslug].get('notes', '') + f' Unrouted 2026-10-25 ({why}).'

def route(cslug, channels):
    ca[cslug]['assigned'] = channels

# --- channel lanes + routing lists ---
set_channel('seersays', 'faith sermons', ['bobby-chandler-x-oceans'])
set_channel('seedthoughts', 'faith sermons',
            ['bryan-loritts-x-oceans', 'bobby-chandler-x-oceans'])
set_channel('motivewave', 'trading', ['juvon', 'jacob-nachinson'])
set_channel('founder-codex', 'make-money', ['kyle-kirshner', 'fundingpips'])
set_channel('ledgerlens', 'trading (overflow)', ['jacob-nachinson'])
set_channel('cliphustle', 'housing/building', ['boxabl-official'])
set_channel('cliparena', 'sports/cards', ['arena-club'],
            'Niche-clarity plan: posts NOTHING until the fresh Arena Club footage '
            'pull lands — no off-lane filler uploads.')
set_channel('trendsnip', 'podcasts',
            ['2-bears-1-cave', 'bilf-podcast', 'clipfarm-solved-manson',
             'its-personal-podcast'])
set_channel('repcircuit', 'self-improvement', ['gym-molly', 'reuben-a-geimah'])
set_channel('pixelplays', 'gaming', ['bucket-golf', 'forgegui'])
set_channel('lootlocker', 'gaming', ['bucket-golf', 'forgegui'])
set_channel('clipcrave', 'UNDECIDED — awaiting Bishal call', [],
            'Lane UNDECIDED — awaiting Bishal\'s call (candidate: music via ZEDS DEAD). '
            'No production until a lane is chosen.')
set_channel('ripvault', 'parked — no live route', [],
            'Parked: CLASH x HOH not-accepting. No live route until a '
            'gaming/entertainment campaign joins.')
set_channel('mindbloom', 'faith/self-growth (parked)',
            ['bryan-loritts-x-oceans', 'clipfarm-solved-manson'],
            'Parked at cap 0 (Decision C). Resumed lane = faith/self-growth.')

# --- campaign assigned fields (must match the lists above) ---
route('bobby-chandler-x-oceans', ['seersays', 'seedthoughts'])
route('bryan-loritts-x-oceans', ['seedthoughts', 'mindbloom'])
route('juvon', ['motivewave'])
route('jacob-nachinson', ['motivewave', 'ledgerlens'])
route('kyle-kirshner', ['founder-codex'])
route('fundingpips', ['founder-codex'])
route('boxabl-official', ['cliphustle'])
route('arena-club', ['cliparena'])
route('2-bears-1-cave', ['trendsnip'])
route('bilf-podcast', ['trendsnip'])
route('clipfarm-solved-manson', ['trendsnip', 'mindbloom'])
route('its-personal-podcast', ['trendsnip'])
route('gym-molly', ['repcircuit'])
route('reuben-a-geimah', ['repcircuit'])
route('bucket-golf', ['pixelplays', 'lootlocker'])
route('forgegui', ['pixelplays', 'lootlocker'])
unroute('daily-pastures', 'not-accepting; re-route only to a faith-lane channel if it reopens')
unroute('antoine-sallis', 'dead')
unroute('clash-x-hoh', 'not-accepting / removed from Your Campaigns')
unroute('please-like-me', 'not-accepting')
unroute('maxim-hair', 'gated AND off-lane for ClipHustle (housing) / ClipArena (sports/cards)')
unroute('mr-pa', 'HOLD — topic unverified, do not route until topic is known and a fitting lane is chosen')
unroute('gattouz0', 'no new production (removed 2026-10-16)')
unroute('warhammer-40k', 'not-accepting')
unroute('la-martingale', 'French-only, off-lane for TrendSnip podcasts; needs a French-lane decision')
unroute('zeds-dead', 'ClipCrave lane undecided')
unroute('ryan-zofay', 'yt-no — no YouTube payout')

# --- resolved conflicts + lane rule in the update rule ---
m['conflicts_to_resolve'] = [
    "boxabl-official: LIVE (AGENTS.md standing rule + $63,758 budget at Oct 21) vs 'DROPPED 2026-10-22' label in dashboard/campaigns-meta.json — verify on the campaign page, then fix the wrong source.",
    "RESOLVED 2026-10-25 (niche-clarity routing): jacob-nachinson, please-like-me, its-personal-podcast divergences — assigned now matches channel lists.",
]
m['update_rule'] = m['update_rule'] + (
    " LANE RULE (Bishal's order, 2026-10-25): a campaign routes ONLY to channels "
    "whose lane matches its topic. A campaign that fits no lane stays unassigned "
    "until Bishal picks a channel or a new channel is created — never bend a "
    "channel's lane to fit a campaign. Joining a campaign is NOT routing it.")
m['generated'] = '2026-10-25 (niche-clarity routing, Bishal approved)'

# --- consistency check: every listed slug exists; assigned == lists ---
for slug, c in ch.items():
    for cslug in c['campaigns']:
        assert cslug in ca, f'{slug} lists unknown campaign {cslug}'
for cslug, c in ca.items():
    listed = sorted(s for s, cc in ch.items() if cslug in cc['campaigns'])
    assigned = sorted(c.get('assigned') or [])
    if listed != assigned:
        # Historical/kept entries (collision guards, removed campaigns) may differ;
        # only live/thin/gated campaigns must match.
        if c.get('status') in ('live', 'thin', 'gated'):
            raise AssertionError(
                f'{cslug} status={c["status"]}: listed on {listed} but assigned {assigned}')
json.dump(m, open(MAP, 'w'), indent=1)
print('map rewritten OK; backup: backups/channel-campaign-map-pre-niche-clarity-20261025.json')
