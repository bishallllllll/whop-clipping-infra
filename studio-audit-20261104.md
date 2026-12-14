# Studio Audit — Why Clipping Channels Don't Get Views

**Date:** 2026-11-04 (Studio read, last 28 days; data lags ~2 days; Earn qualified Shorts views = last 90 days as of 30 Oct 2026)
**Method:** Read-only YouTube Studio deep-read, all 16 fleet channels, both Google accounts. No uploads, edits, or submits. No 2-step blocks hit.
**Prior baseline for contrast:** Oct 23 API baseline — 294 clips, median 0 views, mean 23.2.

## Headline

Not a blackout, not a strike. No channel had zero thumbnail impressions, no copyright/Community strikes anywhere, no reused-content notice on any Earn page, and recent uploads are Public on every active channel. The fleet splits into two different problems:

- **FEED WON'T PUSH (10 channels):** views come from search (57–92%), feed share 0–17%. Retention when anyone watches is good to excellent — content is not the blocker, discovery is.
- **FEED PUSHES, VIEWERS SWIPE (3 channels):** feed share 49–87% but stayed-to-watch only 22–28%.
- **WORKING (2 channels):** SeerSays, ClipHustle — feed is the main traffic source.

Measurement warning: Studio's "impressions / CTR" here are THUMBNAIL impressions, not Shorts-feed impressions. On feed-heavy channels impressions can be lower than views (SeerSays 3,341 impressions vs 9,632 views). Thumbnail CTR (0.3–4.0% fleet-wide) does NOT explain Shorts views — do not chase it.

## Per-channel (28 days)

- **SeerSays** — 9,632 views, feed 95.3%, stayed 39.3%, avg viewed 52.5%, 3,641 unique viewers. WORKING. Best in fleet. Subs total 2.
- **ClipHustle** — 2,059 views, feed 76.1%, stayed 52.6%, avg viewed 62.1%, 865 viewers. WORKING, second-best. 2 claimed-content notices (no visibility effect), 1 video blocked in some territories (18 Oct, not a strike).
- **SeedThoughts** — 3,262 views, feed 87.0%, stayed 27.6% (72.4% swiped), avg viewed 52.4%, 837 viewers. HOOK problem: feed delivers, viewers leave.
- **RipVault** — 110 views, feed 49.1%, stayed 21.9% (78.1% swiped), avg viewed 53.7%. HOOK problem. Last upload 23 Oct (stale).
- **Fortnite (money-roll-clips)** — 54 views, feed 50.0%, stayed 24.5% (75.5% swiped). HOOK problem + thin catalog (6 Shorts). Note: sits under Jade Henry in Studio switcher, not 443.
- **Founder Codex** — 1,175 views, feed 3.1%, search 92.5%, stayed 72.3%, avg viewed 74.3%, 11,336 impressions, 321 viewers. DISTRIBUTION problem despite big impression count. 1 video blocked (19 Oct, not a strike).
- **Blind Box Hunt** — 285 views, feed 11.9%, search 74.4%, stayed 63.5%, avg viewed 64.2%. DISTRIBUTION problem, retention good. 2 claimed-content notices (no visibility effect).
- **ClipArena** — 197 views, feed 5.1%, search 82.2%, stayed 52.2%, avg viewed 66.7%. DISTRIBUTION problem. 1 video blocked (19 Oct, not a strike).
- **LedgerLens** — 93 views, feed 17.2%, search 72.0%, stayed 66.7%, avg viewed 87.0%. DISTRIBUTION problem, retention excellent.
- **MindBloom (MindBoom)** — 88 views, feed NIL (no feed share shown), search 72.7%, stayed 74.3%, avg viewed 84.9%, 20 viewers. DISTRIBUTION problem, retention excellent.
- **Reuben** — 72 views, feed 0.0%, search 81.9%, stayed 81.8%, avg viewed 92.2% (fleet best), 19 viewers. DISTRIBUTION problem, retention best in fleet.
- **ForgeGUI** — 28 views, feed 3.6%, search 89.3%, stayed 83.3%, avg viewed 64.1%. DISTRIBUTION problem. 5 older Warhammer clips (20 Oct) are Private; recent ones Public.
- **PixelPlays (pixelpay)** — 21 views, feed NIL, search 57.1%, stayed 77.8%, avg viewed 70.0%, 7 viewers. DISTRIBUTION problem, extreme.
- **TrendSnip (TrendSnipp)** — 17 views, feed NIL, search 88.2%, stayed n/a, avg viewed 44.3%, 6 unique viewers. DISTRIBUTION problem, extreme. Some videos had impressions with 0 views (e.g. $16M Crypto Heist: 63 impressions, 0 views).
- **ClipCrave** — 7 views, feed NIL, search 85.7%, avg viewed 88.6%, 3 unique viewers, 23 impressions. DISTRIBUTION problem, most extreme. Last upload 21 Oct (stale). Only 6 Shorts.
- **Kanine Sets** — no published videos. Nothing to audit.

## Notices summary

- Strikes: none on any channel.
- Blocked videos (not strikes): Founder Codex 1, ClipArena 1, ClipHustle 1 (territories).
- Claimed content (Studio says no visibility effect): Blind Box Hunt 2, ClipHustle 2.
- Earn country of residence NOT SET (eligibility undeterminable — admin fix, not a views cause): MindBloom, LedgerLens, ClipCrave, RipVault, Fortnite.
- Earn thresholds: all far off (all 0/3,000 qualified watch hours; subs 0–6/500; best Shorts views SeerSays 3.7K/3M, Founder Codex 1K/3M, ClipHustle 903/3M).

## Interpretation

1. The feed doesn't know WHO to show most channels to. Search-driven traffic means the content matches queries, but there is no audience cluster for the feed to test on: subs are 0–6, catalogs are thin or mixed-topic (TrendSnip, ClipArena, Founder Codex mix topics; ClipCrave/Fortnite have 6 Shorts each).
2. The two working channels are the most niche-consistent: SeerSays = Bobby sermons only; ClipHustle = Boxabl celebrity hooks. Consistency, not volume, correlates with feed share here.
3. High-retention + no-feed channels (Reuben 92%, LedgerLens 87%, MindBloom 85%) prove the edits work when seen. Pouring more uploads into them without fixing discovery changes nothing — their problem is not production quality.
4. SeedThoughts/RipVault/Fortnite are the opposite: feed access exists, first seconds fail (72–78% swipe). That is where hook work (V4) actually matters.
5. No evidence supports "shadowban" as a diagnosis: impressions exist everywhere, search traffic exists everywhere, no strikes, no reused-content notices. An algorithmic reach penalty for reused content can't be ruled in or out from Studio — Studio shows no such label — but a literal suppression/blackout is disproven.

## Ranked fixes (production ones wait for resume — pause stands)

1. Double down on the two proven feed lanes (SeerSays sermon format, ClipHustle celebrity-hook Boxabl) — they are the only evidence-backed distribution in the fleet.
2. For high-retention/no-feed channels (Reuben, LedgerLens, MindBloom, Founder Codex): niche-lock to one topic per channel and post consistently in that lane so the feed can cluster an audience; do not add volume in mixed topics.
3. Hook rework for SeedThoughts/RipVault/Fortnite: first-3-seconds rebuild, since 72–78% swipe is the measured leak.
4. Stop feeding the void: ClipCrave (3 viewers), TrendSnip (6), PixelPlays (7) get no new uploads until a lane decision exists.
5. Admin (no resume needed, needs his word — Studio settings): set country of residence on MindBloom, LedgerLens, ClipCrave, RipVault, Fortnite.
6. Do not chase thumbnail CTR for Shorts — wrong metric for feed distribution.
