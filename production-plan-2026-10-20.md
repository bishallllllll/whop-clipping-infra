# Production plan — 2026-10-20 evening (Bishal's orders 19:37 IST)

Pipeline for every clip: make → Drive ("SupoClip Clips") → upload from Drive copy → submit within window → count only on Whop-verified Pending.
Loop count at plan time: 50/100. Lane-routing rule applies: every ready clip goes to all open channels in its lane (distinct edits per channel, never the same file twice).

## 1. Faith lane — JOIN ALL (reach play: non-copyright videos)
Channels: SeedThoughts, MindBloom, SeerSays (all 0 uploads on Oct 20 — caps wide open)
| Campaign | Rate | Unlock | Notes |
|---|---|---|---|
| Daily Pastures: Scripture for your season | $1/1K | 5,000 views | Repost library clips unedited (campaign-supplied) |
| Bobby Chandler x Oceans.com (Atlis) | $1/1K | 3,000 views | Sermon clips |
| Bryan Loritts x Oceans.com (Atlis) | $1/1K | 3,000 views | Sermon clips |
Production: pull campaign library/source files post-join → Drive → upload with custom titles/descriptions per channel (distinct edits/titles per channel).

## 2. Tier B — JOIN ALL
| Campaign | ID | Rate | Unlock | Budget left | Lane → Channel |
|---|---|---|---|---|---|
| ClipFarm x Solved w/ Mark Manson | 6bdc8e4b | $1.25/1K | 1,600 | $16,679 | Podcast/Self-growth → TrendSnip, MindBloom |
| Gym Molly | fcaf925e | $1.50/1K | 1,333 | $940 | Fitness → RepCircuit |
| Jacob Nachinson | 5e4fe241 | $1.00/1K | 1,250 | $2,697 | Motivational/Health → MotiveWave, RepCircuit |
| Ryan Zofay | 926e1b7f | $0.75/1K | 1,320 | $2,392 | Personal development → MotiveWave |
| Juvon Clips | 2002b997 | $3.00/1K | 1,500 | $1,000 | Entrepreneur lifestyle → MotiveWave |
| BILF Podcast | 088c2279 | $2.00/1K | 2,000 | $3,470 | Entertainment podcast → TrendSnip |
| 2 Bears 1 Cave (Oct) | 295e9879 | $1.00/1K | 2,000 | $3,032 | Comedy podcast → TrendSnip |
| La Martingale | ce89098b | $2.00/1K | 1,500 | $958 | Business podcast (French) → TrendSnip |
| Astra Podcast | 06e54c90 | $2.00/1K | 1,500 | $3,500 | TikTok only — join only, no YT production |
| Chris Heyn Show | 19859ab5 | $1.50/1K | 2,000 | $2,003 | Application-based — apply |

## 3. LEAVE
- Jerith Podcast Clipping (107a71a1) — DACH geo gate (60%+ DE/AT/CH views), $63 budget. Undo the join.

## 4. Already joined, production pending
- It's Personal Podcast (6fe4c1aa, Tier A, $2/1K, 750 unlock, $920 left) → TrendSnip. Source: YouTube podcast — cutting gated on yt-dlp bot-block (needs cookies decision or block clearing).

## Production blockers (honest)
- YouTube-sourced cutting (It's Personal, ClipFarm/Manson, BILF, 2 Bears) needs yt-dlp → bot-blocked on VM + sandbox. Faith library files are campaign-supplied downloads (no yt-dlp) — producible first.
- VM is DOWN per Bishal's stop order; watchdog keeps reviving it (his ruling pending). SupoClip cutting needs the VM up.
- Upload caps (rolling 24h): LedgerLens + Founder Codex full; faith channels + TrendSnip/MotiveWave/RepCircuit empty.

## Status log
- 2026-10-20 19:37 IST: plan created; join/leave browser pass launched.

## VYRO channel x campaign map (Bishal's order 19:49 IST — he is connecting all channels on Vyro)
Vyro rules: NO submit window; payout gate = 5,000 views/post; submission via CONNECTED ACCOUNT path only (link-paste is broken).
| Channel | Vyro campaigns | Status / source |
|---|---|---|
| ClipHustle | Kizik x MrBeast, Ketone-IQ, Kevin Langue | DONE: Kizik x3 submitted, Ketone sample9 submitted, Kevin 1-2 submitted |
| RipVault | Ketone-IQ | Sample 7 uploaded 19:47 (-A0nyvgZ4n4), submit in flight |
| RepCircuit | Ketone-IQ | Sample 8 uploaded 19:52 (G4pCiNKSww0), submit next |
| PixelPlays | Valorant Champs ($1.50/1K, ends Oct 30), Total Drama Roblox ($2.50/1K, ends Oct 29) | New cuts from local valorant.mp4 / total-drama.mp4 (distinct from LootLocker) |
| LootLocker | Valorant Champs, Total Drama Roblox | Distinct edits from PixelPlays |
| ClipCrave | Kevin Langue ($2/1K, ends Oct 30), iHeart Don't Lie To Me ($2/1K, ends Oct 29) | New cuts from kevin-langue.mp4 / iHeart library (min 30s, required CTA + hashtag) |
| TrendSnip | Kevin Langue, iHeart | Distinct edits from ClipCrave |
| ClipArena | Kizik (done via ClipHustle instead), Kevin/iHeart overflow | Overflow only |
| Founder Codex | No strong Vyro fit (business lane) | Whop-led (Kyle/Antoine) |
| SeerSays | No Vyro faith campaign exists | Whop faith joins in flight |
| SeedThoughts / MindBloom | No Vyro fit | Whop faith lane |
| LedgerLens | No Vyro finance campaign | Whop-led (Kyle) |
| MotiveWave | No Vyro fit | Whop Tier B (Jacob Nachinson etc., joins in flight) |
Cutting: local ffmpeg from ~/workspace/vyro-footage/ sources (VM down, SupoClip not needed for trims). New moments only — never re-post an already-submitted clip.
