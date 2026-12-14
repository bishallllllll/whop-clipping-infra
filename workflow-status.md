# Clipping Workflow Status

Updated: 2026-10-20 20:50 IST (auto-maintained by Muse — source of truth for the dashboard)

## Component health

| Component | Status | Notes |
|---|---|---|
| Whop campaign joins | DONE | Jerith LEFT (verified); 15/16 joined; Sui BaseCamp not accepting (join disabled) |
| SupoClip VM (openshorts-spot-worker) | RUNNING | Verified 18:57 IST; arq worker restarted manually (doesn't auto-start); shut down when production idles |
| SSH tunnel (REST :18000 / MCP :19100) | UP | Verified 19:00 IST with --noproxy (proxy fools plain curl — false "healthy") |
| SupoClip API | DEGRADED | REST + MCP healthy, BUT YouTube-URL task creation returns 503 VIDEO_METADATA_UNAVAILABLE (backend-wide, incl. yesterday's working URLs). Workaround in use: download sources with yt-dlp → upload file via upload_to_supoclip.sh → create task from upload |
| Drive backup ("SupoClip Clips") | READY | Folder ID on file |
| YouTube publish path | READY | Channels connected via SupoClip |
| Whop submit path | READY | Browser submit inside 30-min upload windows |

## Campaign actions — 2026-10-20 (Bishal's order) — JOINS DONE 18:56 IST

| Campaign | Lane → channels | Join | Rate / min / max | Budget left | Footage source | Key rules |
|---|---|---|---|---|---|---|
| Jerith Podcast Clipping | — | **LEFT** ✓ | — | — | — | DACH gate — gone |
| Daily Pastures (faith) | SeedThoughts/MindBloom/SeerSays | JOINED | $1/1K all plats; min $5; max $100 | $1,100 | Airtable Content Library (claim finished videos) | REPOST lane: claim video → pre-approval (video ID + accounts) BEFORE posting; post file EXACTLY as delivered; caption copied exactly, line 1 "#ad · Sponsored by Daily Pastures"; paid-partnership + AI labels ON; bio link = video link |
| Bobby Chandler x Oceans.com (faith) | SeedThoughts | JOINED | $1/1K; min $3; max $20 | **$248** — race | YT source: youtube.com/watch?v=KKJZyEZDQHQ&t=492s | ≥15s clips; caption MUST tag @watchoceans + CTA in caption; Oceans.com link in bio; no reposted content |
| Bryan Loritts x Oceans.com (faith) | SeedThoughts/MindBloom | JOINED | $1/1K; min $3; max $20 | $678 | Dropbox folder (link in campaigns.md) | Follow requirements doc; link in bio |
| It's Personal Podcast | TrendSnip | JOINED (earlier) | $2/1K; 750-view unlock | $920 | — | usable now |
| Bucket Golf | PixelPlays/LootLocker | JOINED | $1.75/1K; min $1.75; max $100 | $1,749 | SOP doc (campaigns.md) | Dedicated fan page; 50% US targeting (send demographics to support); 9:16 1080x1920; ≥15s; tag @bucketgolfgame; hashtags #bucketgolf #BG2025 #ESPN + 1-2 unique; NO phonk/dark music; no botting |
| Mr. Pa Clipping | ClipHustle/ClipCrave | JOINED | YT $0.90/1K (min $1.35); TT/IG $1.25/1K; max $300 | $8,872 | Google Drive ALL CONTENT folder (campaigns.md) | 30% Tier-1 audience (US/CA/UK); original only; no Opus Clip watermark; doc advertises $1.50/1K (conflicts with payout card — card wins) |
| ZEDS DEAD | ClipCrave | JOINED | $3.50/1K; min $3.50; max $175 | **$213** — race | Requirements doc (campaigns.md) | Music act clips |
| ClipFarm x Solved w/ Mark Manson | TrendSnip/MindBloom | JOINED | $1.25/1K IG+YT; min $2; max $300 | $16,679 | Official Solved episodes only; brief doc (campaigns.md) | Tag @solvedpodcast every post; 40%+ Tier-1 audience |
| Gym Molly | RepCircuit | JOINED | $1.50/1K; min $2; max $100 | $940 | @GymMolly YT/IG/TT | Dedicated pages required; Tier-1 20-30%; post on ALL required platforms |
| Jacob Nachinson | RepCircuit/MotiveWave | JOINED | $1/1K; min $1.25; max $200 | $2,682 | youtube.com/@jacobnach; Notion guidelines | Logo required; ≥10s clips |
| Ryan Zofay | MotiveWave | JOINED | $0.75/1K **IG+TT only (no YT)**; min $0.99; max $250 | $2,392 | Drive folder (campaigns.md) | Share audience demographics; DEPRIORITIZED — no YouTube payout |
| Juvon Clips | MotiveWave | JOINED | $3/1K; min $4.50; max $150 | $1,000 | Drive folder (campaigns.md) | Tag Juvon; program link in bio (digitalwealthnetwork.org) |
| BILF Podcast | TrendSnip | JOINED | $2/1K; min $4; max $200; 2,000 views to qualify | $3,468 | Approved episodes ONLY (brief list); runback.tv/clippers | 9:16, 15-60s, burned-in subs, "BILF Podcast" on screen, tag show + #bilfpodpartner; 40%+ US/UK/CA/AU; **Runback Discord JOINED 2026-10-20 ✓ (as bishal_sarkarr)** |
| 2 Bears 1 Cave | TrendSnip | JOINED | $1/1K TT+YT; min $2; max $200 | $2,319 | Source ep: youtu.be/3pDAyRLPO58 | #2BearsWeekly REQUIRED; episode link in bio; NO Ep. 344 footage; no slop reposting/story boosting |
| Sui BaseCamp LIVE STREAM | LedgerLens | **NOT JOINED** | $4/1K; min $4; max $300 | $117 | locked | Campaign "Not accepting clips" — join button disabled; retry when brand re-opens |
| CLASH x HOH | **RipVault** (sports — corrected 19:14: sources are NBA/NFL trivia + fan-challenge videos, NOT gaming) | JOINED | $1.25/1K; min $1.25; max $250 | $14,204 | 4 provided Drive videos ONLY (campaigns.md) — downloading via Drive connector; yt-dlp on the original IDs is bot-blocked | 40%+ T1 (US/UK/CA/AUS); tag correct account per platform |
| YoungLA | RepCircuit | JOINED | $1/1K; min $1; max $350 | $4,186 total — **YouTube platform budget $2,000/$2,000 = FULL** | Brief doc (campaigns.md) | 40%+ Tier-1; NOT ad-like; caption must NOT mention YoungLA; YoungLA clothing clearly visible; YT lane blocked by budget — TT/IG only effectively |

## Live production state (2026-10-20 evening)

- **Bobby Chandler** (SeedThoughts): source downloaded + uploaded (upload://08acecfe). Task 1 (fc9e4375) DIED at clip-render (worker job failed silently 13:56 UTC, task stuck "processing 72%", resume blocked by stale "worker stopping" lock) → cancelled. **Task 2: 0605f651** (transcript cache hit — skipped re-transcribe). **CLIP 1 PUBLISHED: https://www.youtube.com/watch?v=T11fQ--lUkU** ("You're Killing Yourself With Worry", 34s, virality 92) ~19:53 IST; Drive-backed; **WHOP SUBMITTED ✓ Pending, ID f7b127c4-4e14-404c-9cf8-a60c18e4bf65**. Clips 2+3 published 20:13 IST (7fb31iqhPT8, j_Ki-JXfqXM) — **WHOP SUBMITTED ✓ Pending (wave 2, verified 20:26 IST; site shows no submission ID)**. **Task COMPLETE — all 10 clips rendered.** Wave 3 published 20:34–20:36 IST: clip 4 "An Atheist Walked Up To Him At SeaWorld" **yciZB8-nInk** (vir 86), clip 5 "Posting To Expose Others Exposes YOUR Heart" **lEvjzDDYKZc** (vir 84), clip 6 "Conflict Is Unavoidable. Division Is Optional" **XPj08784Yyk** (vir 82) — all Drive-backed; **WHOP SUBMITTED ✓ Pending (wave 3, verified 20:49 IST — the outbox trigger submitted them; browser verified all 4 URLs in the Submissions list; Whop counter now 110 clips / 100 pending)**. Clips 7+8 published 20:56 IST (COttXDHjRgI "Your Posts Are Exposing Your Unhealed Heart", E44dNI38dyw "It's Biblical To Have Boundaries") — **WHOP SUBMITTED ✓ Pending (verified 21:05 IST; Whop totals now 112 clips / 102 pending; Bobby campaign = 8 clips)**. Clips 9+10 (vir 76/74) publishing next to complete the set.
- **CLASH x HOH** (RipVault): NBA-finale source (22.7 min) downloaded via Drive + uploaded (upload://70a5d775). **Task: 92c078e1**. Brief verified from the doc: YouTube tag **@Clash**, own caption, no swearing/rival brands, keep post 30+ days. **CLIP 1 PUBLISHED: https://www.youtube.com/watch?v=a7zBht31iF0** ("Can You Guess This NBA Star By His Resume?", 51s, virality 92) 19:55 IST; Drive-backed; **WHOP SUBMITTED ✓ Pending, ID 17c1f7c1-6897-43ba-9c7e-5625246ec439**. Task COMPLETE (5 clips). Clips 2+3 published 20:15 IST (SrLsyoZlsIw, cqVD4q0eB-A) — **WHOP SUBMITTED ✓ Pending (wave 2, verified 20:26 IST; no submission ID displayed)**. Clip 4 (youngest triple-double, e42e44b9) **PUBLISHED wave 3: MD_lPaOa_5o** (20:36 IST, RipVault) — **WHOP SUBMITTED ✓ Pending (verified 20:49 IST)**. Clip 5 (winning streaks, 047572a7) cut + Drive-backed, **HELD: audio contains an audible profanity and the brief says no swearing — flagged to Bishal 20:31 IST**.
- **Bryan Loritts**: PARKED. Dropbox folder-zip download reached 3.88GB then got cut by a runtime restart (zip has no central directory; Dropbox ignores Range → no resume). Partial file kept at sources/loritts.zip (first entry "Bryan Loritts X Oceans.mp4", streamed/stored — recoverable only if its data is complete, unverified). Re-fetch later as individual files via the folder page, not the whole-zip. Bobby covers the Oceans lane tonight.
- **2 Bears 1 Cave**: source episode bot-blocked on YouTube from sandbox AND VM IPs. Parked — retry later.
- **Mr. Pa — BLOCKED on a Bishal decision (flagged 21:10 IST).** Guidelines read in full (~/workspace/whop-clipping/mrpa-guidelines.txt): Mr. Pa is a TOY brand (blind-box collectibles at Target). Posts allowed ONLY from (a) dedicated pages (username = a "Mr. Pa" variation, Target link in bio, Mr. Pa profile pic), (b) toys/unboxing/meme theme pages with 25k+ followers, or (c) UGC creators. NO fleet channel qualifies — producing on ClipHustle/ClipCrave risks a ban. Options put to Bishal: rebrand an idle channel into a dedicated Mr. Pa page, or skip. Drive folder holds 6 finished vertical episodes (1080x1920) + textless variants.
- **CLASH source 2 (GOAT trivia)** task **54006ebd** COMPLETE Oct 21 00:52 — 5 clips, all Drive-backed. Clean 3 published to RipVault: c6vxKF-RWRQ (MJ secret buzzer-beater, 00:57), s18Bqg0cGpM (back-to-back dunk champs, 00:58) — both WHOP SUBMITTED + verified Pending Oct 21 01:32 (CLASH now 6/6 Pending; account submissions total 128). Ledger updated (43 entries). Clip 3b113846 (MJ scoring titles) cut + Drive-backed but upload hit YouTube 429 ×3 — retry after quota reset. Clips 8ef698cc + a4259aef HELD — profanity in audio (same open decision as batch-1 clip 5).
- **Manson / Jacob**: sources not yet fetched. Next wave.
- NOTE: SupoClip Whisper = openai-whisper "small", Triton kernels missing → slow DTW fallback. Long sources transcribe slowly; two parallel jobs halve throughput — create tasks ONE at a time.

## Production priority (first batch)

1. Bobby Chandler (direct YT source, $248 budget — race) → SeedThoughts
2. Bryan Loritts (Dropbox sermons, $678) → SeedThoughts/MindBloom
3. Mark Manson / Solved (huge budget $16,679) → TrendSnip/MindBloom
4. 2 Bears 1 Cave (direct episode link) → TrendSnip
5. Mr. Pa (Drive content, $8,872) → ClipHustle/ClipCrave
6. CLASH x HOH (4 Drive videos, $14,204) → PixelPlays/LootLocker
7. Daily Pastures — SCOUTED 19:25 IST: library has 70 finished videos, ALL "Postable" (5 seasons × 14: marital delay, caregiving, work & money pressure, health challenge, grieving). Each record: Video ID, Master download (media.publit.io), Preview, Partner caption (copy exactly; own words only after; paid-partnership + AI labels ON; IG/TT bio link = pastures.ai/?src=<video-id>). Flow: download Master → request pre-approval in Content Rewards (video ID + posting accounts) → post file exactly as delivered. No claim button in the library itself.

## Already-joined producers (context)

FundingPips (budget out 2026-10-20), Kyle Kirshner, Antoine Sallis, Boxabl x ASG (DEAD — budget out 2026-10-20), Warhammer 40K (PixelPlays), Arena Club x ClipFarm, Please Like Me.

## Action needed (small)

- **SeedThoughts bio link**: Bobby Chandler campaign requires Oceans.com link in the posting account's bio. The channel's API grant is upload-only (channels.update → 403), so this needs a manual Studio edit (Channel → Customization → About: add https://oceans.com) or a re-auth with broader scope. Checked at campaign review (~10 days), not at submission — not blocking tonight's submit.

## Honest flags

- Faith campaigns are 3,000–5,000-view unlocks → payout slow; joined per Bishal's reach logic. THE SEER is not in the catalog.
- Bobby Chandler ($248) and ZEDS DEAD ($213) budgets may exhaust before clips validate.
- YoungLA YouTube budget is fully spent — cannot earn on YT there.
- Ryan Zofay pays nothing on YouTube — deprioritized.
- Dashboard baseline: real verified submitted total is 46/100 (Bishal's count); board stamp pending his tap on the offer.

## Pipeline (per campaign)

join → brief captured → SupoClip clip task → download MP4 → Drive backup → custom caption (campaign rules + YouTube Data API research) → publish via SupoClip → Whop submit within 30 min.

## 2026-10-21 06:15 IST — ClipArena run shipped 0
- YouTube Data API quota exhausted (429 hard stop until 12:30 IST reset, verified by live probes 00:41–03:57 IST).
- Arena Club on-disk footage exhausted: BTS Joe Burrow range overlaps shipped 10-17 audio; Giannis [0,26.08] setup-only, quarantined.
- RECOVERY OWED: 5 Arena Club clips live on YouTube were NEVER submitted (c3-RC_U7IPY, TfGaF9pYM4o, SvrKe46KiZE, 1SjvXP-KZck, GGpOJy9pxyM) — windows expired → must RE-POST (new video_ids) + submit after quota reset.
- Fresh Arena Club Drive footage needed before tomorrow's run.

## 2026-10-21 08:05 IST — ClipHustle run: 0 shipped (runtime restart killed factory)
- Factory re-run started manually 08:05 IST (proc_dfd41b41bf9c) for Boxabl Official source (994MB complete on disk) → clips will stage ahead of upload windows.
- Note: ClipHustle rolling 24h cap is 10/10 saturated — oldest slot frees 16:28 IST (independent of the 12:30 project-quota reset).

## 2026-10-21 08:05 IST — Founder Codex run: 1 upload (defective), Antoine staged
- Kyle upload G7qB7KnLxMw (07:05 IST) has description literally "test" — missing mandatory CTA line; API cannot edit (403). NEVER submit this video_id (ledger: DUPLICATE-DO-NOT-SUBMIT).
- Fix ready: source file identified = founder-codex/batch-20261021-manual/kylekirshner-clip-01.mp4 (50s); correct description + CTA captured from manifest. Re-upload + submit after quota reset (~12:30 IST).
- Antoine: 6 clips cut (batch-20261021-antoine/, all manifests uploaded:false) — verified nothing landed (no videoId/outbox, quota at zero). Upload all 6 after reset, 65-min spacing like yesterday's pair.

## 2026-10-21 09:00 IST — ClipHustle factory recovery COMPLETE
- 8 Boxabl Official clips cut and staged in cliphustle/batch-20261021-boxabl-official/ (hook-scored, titles linted).
- Upload blocked: ClipHustle rolling 24h cap 10/10 until 16:28 IST; project quota reset 12:30 IST. First upload at 16:28.
