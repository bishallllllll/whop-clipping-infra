# Whop Clipping Performance Review — 2026-12-14

Run: 2026-12-14 11:36 IST, 48h review loop. Analysis + fixes only; nothing uploaded or submitted. Previous editions (2026-12-12, 2026-12-10) retained below.

## Measurement status: MEASURED signed-in for the first time (Content Rewards)
- Content Rewards IS signed in (bishalsrkr), read-only browser 11:36–11:51 IST, no code triggered, no state change: Clips 419, Approved 13, Pending 358, Rejected 48, Deleted 0. Campaign/date/views transcribed for all 419; video IDs captured 13/13 approved, 48/48 rejected, 24/358 pending (rest not captured, not guessed). 97 cards showed no view count = unmeasured, never counted as 0, never averaged as zero.
- Analytics all-time: 10.9K views displayed, $0.00 earned, 419 submissions, 13 approved (YouTube 418 clips · 10.8K; Instagram 1 clip · 70). Last 30 days: 155 views, $0.00. Earnings page: lifetime/today/week/month/balance/queued/arriving/received all $0.00. Whop.com signed in: balance $0.00, activity still only +$20.00 Content Rewards Payments Oct 20 and -$18.50 Oct 22 — the $20-vs-$0-lifetime tension is unresolved; do not attribute it per-clip.
- YouTube OAuth probe (yt_upload.py access_token(), this run): 19/20 HTTP 400, only icetingle (non-clipping) OK. Every clipping channel token still dead — no Studio/API views, no API uploads. Content Rewards is now the measurement source; Studio analytics remain blocked.
- Result: performance/views-2026-12-14.json (temp-then-copy, read back: 419 clips, 322 shown views summing 10,862, mean 33.7, median 4, max 1,256, 234/322 ≤10, 19 ≥100, 3 ≥750). Sum-of-shown 10,862 vs analytics 10.9K displayed is consistent (97 not-shown cards excluded).
- LEDGER IS STALE, signed-in governs: ledger 388 entries (333P/11A/30R) vs signed-in 419 (358P/13A/48R). Two Bobby clips ledger-Pending are Approved (xaTnnoTdDfQ 1,256 views, r2E31sHCHfQ 1,011, both "Pays when brand resumes"); all 18 Reuben submissions are Rejected (ledger: Pending); early Boxabl x ASG (29 pending signed-in vs 9 ledger), GATTOUZ0 (9), Arena Club (14) submissions are largely absent from the ledger. Dashboard/ledger counts must not be quoted as current until main reconciles.

## What changed since 2026-12-12 review
- Measurement unblocked on Content Rewards (was login wall Dec 10+12); OAuth unchanged dead. Zero new clipping uploads/submits since 2026-11-02 (guard log + dashboard 2026-12-14 11:27 IST uploaded_today=0, submitted_today=0): 42 days frozen. Dec 10 SeerSays-Bryan binding and V4 still have no post-fix shipped data — the Nov 2 Bryan clips measure 18 and 11 views pending, Jacob Nov 2 clip 23 pending. Last-30-days views 155 across 60 clips is residual tail, not growth.
- Production queue replanned 2026-12-14 05:20 IST: same 80 clips, "LAUNCH-READY". With measured data now in, that target is indefensible as written: 48 of its 80 clips (Jacob 12 + Manson 12 + Mr. Pa 12 + Reuben 12) belong to campaigns rotated out below; Bryan 12 sits under a 3,000-view unlock with 0/33 historical clips at unlock; Boxabl 8 under ~2,000 unlock with max 151; Higgsfield 12 on n=1 unmeasured. Main must replan the queue — this review did not edit the planner's queue file.

## What worked (numbers, signed-in)
- Sermon lane is the fleet: Bryan (33 pending, sum 3,112, mean 94.3, median 57, max 682, 9 ≥100) + Bobby pending (33, sum 1,625, mean 58.0, median 8, max 723) + Bobby approved (2, 2,267) = 7,004 of 10,862 shown views (64%) on 68 clips. Bryan median 57 vs fleet median 4. This confirms the Dec 10/12 sermon verdict with signed-in data, and Bryan is materially stronger than the Oct 24 checkpoint suggested (it had no measured Bryan subset then).
- Only 3 clips ever ≥750: Bobby approved 1,256 + 1,011 and one GATTOUZ0 pending 1,236 (Oct 16, campaign not in map/ledger, no current route). Approved 13 = Bobby 2, FundingPips 4 (sum 505, median 75.5, max 258), Antoine 4 (sum 12), G2G 3 (sum 91). Approval does not equal payment: lifetime earned $0.00, 6 approved cards "Pays when brand resumes".
- Boxabl celebrity cohort is the only non-sermon signal: Oct 30–31 clips 151 + 141 views vs campaign mean 13.0/median 3 (50 pending, sum 377, 29 shown). Directionally supports the celebrity-hook rule; still 13x under its ~2,000 unlock at best clip.

## What didn't (numbers, signed-in)
- Factory baseline verdict stands, now on full data: median 4, mean 33.7 shown (inflated by 3 clips ≥1,000; 234/322 ≤10), 0 clips at any queued campaign's unlock floor. Unlock vs best clip: Bryan 3,000 vs 682; Bobby 3,000 vs 1,256 (approved, unpaid, brand paused/not-accepting); Boxabl ~2,000 vs 151; Jacob 1,250 vs 68; Mr. Pa 1,500 vs 23; Manson ~1,333 vs 6; Reuben 1,000 vs 10 and 18/18 rejected; Higgsfield 1,112 vs unmeasured n=1. $0 earned is arithmetic.
- Dead lanes measured: Jacob mean 7.1/median 4 (n=31), Manson mean 2.4 (n=11, 5 shown), Mr. Pa mean 10.3 (n=9), Kyle mean 4.6 (n=50, already dead/not-accepting), CLASH 2.8, 2 Bears 1.7, Boxabl x ASG 3.6, Antoine 6.3 — all ≥72h old, all <300 avg, 0 at unlock.
- Rejections 48: Reuben 18 (sampled verbatim "Doesn't meet requirement"), Juvon 27 (ledger verbatim "The campaign owner requested a refund of the remaining budget"; sampled card "Budget refunded by brand"), FundingPips 3 (sampled "Doesn't meet requirement"). 45 of 48 reasons not individually opened — do not quote a reason mix beyond the sampled/ledger-verbatim set. Reuben is the first measured quality/requirement rejection pattern at scale; its brief/requirements compliance was evidently never met.
- Duration/hour/hook/V3-vs-V4: still unmeasurable from files (no hook_type/edit_layer fields; pending video IDs mostly not captured, so channel-level split beyond campaign is not defensible this run). No verdict quoted.

## Fixes applied this run
1. performance/views-2026-12-14.json created (above, read-back verified). First signed-in per-clip dataset; supersedes Oct 24 checkpoint for campaign verdicts.
2. DEAD_ROTATE executed in channel-campaign-map.json (backup channel-campaign-map.json.bak-20261214-perf-review; render_map.py re-run; read back verified status=rotated-out, assigned=[] for all four, channel lists updated): jacob-nachinson (view trigger: mean 7.1, max 68, 0/31 at 1,250; unbound ledgerlens), clipfarm-solved-manson (mean 2.4, max 6, 0 at ~1,333; unbound trendsnip+mindbloom), mr-pa (mean 10.3, max 23, 0 at 1,500; unbound motivewave), reuben-a-geimah (rejection trigger: 18/18 rejected; unbound repcircuit). Dossiers for Jacob/Manson/Mr. Pa marked STATUS: ARCHIVED_LOW_VELOCITY (no Reuben dossier existed to archive). No same-lane queued campaign in files passes Tier A/B + Part H ≥7 with signed-in verification, so no binding was invented; replacement scout dispatched to Campaign Researcher side chat (ledgerlens/motivewave/repcircuit lanes + faith ≤1,000-unlock), report-to-main only, no join/bind authority.
3. This review + dated campaigns.md note.

## Fixes NOT applied, and why
- Bryan and Boxabl also fire the literal view trigger (Bryan mean 94.3 <300 and <30% of 3,000, 0 at unlock; Boxabl mean 13.0, 0 at ~2,000) but were NOT rotated: standing Step-3 order shifts capacity TO the proven sermon lane, Boxabl celebrity cohort (151/141) + 2 QC_CLEAR backlog clips are the second proven signal, and the 2026-10-28 calibration patch bars retroactive re-gating of already-queued routes. Instead both are capped by evidence to measured test batches (below), not 12/8-clip volume. If main disagrees, the trigger math above is the rotation case — it is a main-chat call, not hidden.
- Higgsfield (n=1, views not shown) cannot fire any trigger; 12-clip queue target for it has zero measured support.
- No recut/pattern orders to Cutter/Metadata/QC: no hook/duration/edit-layer pattern is measurable yet. edit-standard.md untouched. Ledger/dashboard not edited by this review (main-owned reconciliation; signed-in totals above are the source).

## Proposed / parked
- PROPOSED to main chat: replan the 80-clip queue now — remove Jacob/Manson/Mr. Pa/Reuben (48 clips, rotated), Bryan/Boxabl/Higgsfield as ≤3-per-channel measured test batches only after re-auth, 72h views pull before any volume target. Scout priority: faith-lane ≤1,000-view unlock (sermon median 57 / best 682 still cannot clear 3,000; even ≤1,000 needs the Bobby-class tail, 2/68 sermon clips ≥1,000).
- PROPOSED (unchanged): hook_type + edit_layer fields in ledger/manifest schema; reconcile ledger to signed-in 419 (Bobby approvals, Reuben rejections, ASG/GATT/ARENA backfill) before quoting fleet counts.
- PARKED: Bryan/Boxabl rotation decision (trigger math recorded above), duration/hour/hook verdicts — await test-batch data with IDs captured.

## Needs Bishal / main agent
- YouTube re-auth for the clipping fleet (19/20 tokens HTTP 400) remains the upload blocker — physical auth only. Content Rewards sign-in is now live; keep it signed in for the 48h loop. No other Bishal decision needed from this review; queue replan + Bryan/Boxabl cap are main-agent calls on the numbers above.

---

# Whop Clipping Performance Review — 2026-12-12

Run: 2026-12-12 11:36 IST, 48h review loop. Analysis + fixes only; nothing uploaded or submitted. Previous edition (2026-12-10) retained below.

## Measurement status: STILL BLOCKED for per-clip views (unmeasured, not zero)
- Content Rewards: NOT signed in 2026-12-12 11:37–11:38 IST. Login wall at contentrewards.com/login: "Enter your email and we will send you a 6 digit code" + "Continue with Google". No code triggered in this detached run (Dec 9 OTP authorization was for that check only). 0 submission rows inspected.
- Whop.com IS signed in (Bishal Sarkar @bishalsrkr): balance $0.00; activity = 2 rows only: +$20.00 "Content Rewards Payments" Oct 20 (transfer tra_4uV1QvL7nS4t7sYqC6rXkJ5w) and -$18.50 Oct 22. NEW vs Dec 10 review: dashboard earned_usd=0.0 everywhere does NOT capture that $20 transfer — recorded earnings are understated/incomplete in files. Do not attribute the $20 to any clip/campaign without Content Rewards sign-in; held/pending not shown.
- YouTube OAuth probe (yt_upload.py access_token(), this run): 19/20 channels HTTP 400; only icetingle (non-clipping) OK. Every clipping channel token is dead — no API views, no uploads, until re-auth. This remains the binding constraint, unchanged since Dec 10.
- Result: performance/views-2026-12-12.json (temp-then-copy, read back: 388 clips, current_views=unmeasured for all, 0 invented). Stale measured subset unchanged: 2026-10-24 checkpoint, 200 ledger clips, 2,001 views, median 0, mean 10.0, max 720, 183/200 ≤10, 4 ≥100, 0 ≥750.

## What changed since 2026-12-10 review: effectively nothing in performance
- Ledger identical: 388 entries (333 Pending, 11 Approved, 30 Rejected, 8 DUPLICATE-DO-NOT-SUBMIT, 4 Blocked, 2 HOLD). Approved still FundingPips 4 / Antoine Sallis 4 / G2G 3. Rejections still 27 Juvon verbatim "The campaign owner requested a refund of the remaining budget" + 3 FundingPips resource-change/wrong-campaign — zero quality-based rejections recorded.
- Zero new clipping uploads/submits: guard log last clipping upload 2026-11-02 (SeedThoughts Bryan x2, LedgerLens Jacob x1); dashboard 2026-12-12 11:27 IST uploaded_today=0, submitted_today=0. So the Dec 10 fixes (SeerSays Bryan route) and V4/retention-first changes still have NO post-fix data. They did not "fail to move numbers" — they were never shipped/tested. Blunt version: 40 days since last clipping upload; the loop is reviewing a frozen fleet.
- Production queue replanned 2026-12-12 05:20 IST: same 80 clips (12 each Bryan/Manson/Jacob/Mr. Pa/Reuben/Higgsfield + 8 Boxabl), all needs_source_check, "LAUNCH-READY". With all clipping OAuth dead, launch-ready is false for upload purposes until re-auth; and at Oct 24 rates (mean 10/clip, 0% unlock) 80 clips project ~800 views / $0. Queue target still has no measured support.
- Scout added 3 finds Dec 11 (CoreBoys x Gentle Monster, Dune Awakening Wave 2, Freecash Christmas) — unvetted, unjoined, unrouted; no lane assignment made by this review.

## What worked / didn't (numbers, stale subset labelled)
- Worked: sermon lane SeerSays (Studio Nov 4: 9,632 views/28d, 95.3% feed; Oct 24: 978 views/9 clips, max 720) and ClipHustle/Boxabl celebrity lane (Studio 2,059/28d, 76.1% feed, 62.1% avg viewed). Bobby campaign = 1,247/2,001 checkpoint views (62%, slug variants combined). FundingPips best median (58, n=7) but dead/refunded.
- Didn't: factory baseline unrepaired (median 0, mean 10.0 vs baseline ~16/clip median 6; 0/200 at 750). Queued campaigns' checkpoint subsets: Jacob median 0 mean ~0.4 (n=14 slug variants), Boxabl pre-celebrity-rule median 0 mean ~1.1 (n=18); Bryan/Manson/Mr. Pa/Reuben/Higgsfield unmeasured in checkpoint. Unlock floors (Bryan 3,000; Mr. Pa 1,500; Manson ~1,333; Jacob 1,250; Higgsfield 1,112; Reuben 1,000; Boxabl ~2,000+) all exceed best measured ledger clip (720). 0% at unlock is arithmetic, not luck.
- Duration/hour/hook/V3-vs-V4: still unmeasurable/confounded (60s+ mean 49.1 = SeerSays sermons; no hook_type/edit_layer field in ledger). No verdict quoted.

## Fixes applied this run
1. performance/views-2026-12-12.json created (above, read-back verified).
2. Earnings-record correction flagged in this review + campaigns.md note: $20 Oct 20 Content Rewards transfer + $0.00 Whop balance (signed-in, Dec 12) vs dashboard earned_usd 0.0 — main agent to reconcile after Content Rewards sign-in; this review did not edit dashboard-data.json (checker-generated) or ledger earnings fields (no per-clip attribution evidence).
3. This review + dated campaigns.md note (temp-then-copy / append, read back).

## Fixes NOT applied, and why
- No DEAD_ROTATE: view triggers need measured views (all unmeasured; only subset is 49 days old, pre-celebrity-rule/V4). Budget triggers from public/dashboard figures alone never rotate per standing rule. Juvon (27 refund rejections, ≥2-rejection trigger) is already not-accepting/unrouted in map — nothing left to rotate. Founder Codex→Kyle (dead, $0), ClipCrave/LootLocker/Fortnite (no route) remain idle lanes; no same-lane queued campaign in files passes Tier A/B + Part H ≥7 with signed-in verification, so no binding was invented. Replacement scouting/vetting is main-agent/Researcher work on the Dec 11 finds, not a blind bind.
- No recut/pattern orders to Cutter/Metadata/QC side chats: no new measured pattern exists since Dec 10; ordering recuts on Oct 24 data would repeat the Dec 10 parked verdicts. edit-standard.md untouched.

## Proposed / parked (unchanged from Dec 10, still awaiting measurement)
- PROPOSED to main chat: add hook_type + edit_layer (V3/V4) to ledger/manifest schema; first resumed batch = measured test batch (≤3/channel/day), views pull 72h after first ship before treating 80-clip target as justified; scout priority = faith-lane ≤1,000-view unlock for SeerSays over Bryan Tier C 3,000.
- PARKED: DEAD_ROTATE on Jacob/Boxabl/Bryan, SeedThoughts hook verdict, duration/hour rules — all await one fresh measured pull.

## Needs Bishal / main agent (physical auth only)
- Content Rewards sign-in (email 6-digit code or Google) for submissions analytics + $20 attribution; YouTube re-auth for clipping fleet (19/20 tokens HTTP 400) before any upload. Main agent collects Gmail OTP itself when Bishal authorizes that check; this detached run triggered no code. No other decision needed from Bishal in this review.

---

# Whop Clipping Performance Review — 2026-12-10

First edition of this file (no previous performance-review.md existed). Run: 2026-12-10 11:36 IST, 48h review loop. Analysis + fixes only; nothing uploaded or submitted.

## Measurement status: BLOCKED (current views unmeasured, not zero)
- Whop Content Rewards submissions analytics: blocked 2026-12-10 11:37–11:38 IST at the embedded Content Rewards sign-in wall on whop.com (email + 6-digit code form, no saved login). 0 Pending rows inspected; totals/earnings not shown. The 2026-12-09 authorization to trigger/collect an OTP from Gmail was for that check only, and two codes expired before entry on 2026-12-09/10 — no new code was triggered in this detached run.
- YouTube Data/Analytics API: all 20 channels in yt_upload.py CHANNELS return HTTP 400 invalid_grant on the real access_token() path (checked this run). This includes seedthoughts and ledgerlens, which uploaded successfully 2026-11-02 — tokens died during the Nov 2–Dec 9 pause. The workflow doctor already flags the same set (last_seen 2026-12-10 11:12). Consequence: no API view pull AND no uploads possible until re-auth. This is the binding constraint on the resumed queue, ahead of any edit question.
- Therefore every clip's current views = "unmeasured" in performance/views-2026-12-10.json (388 ledger clips). Only 18 ledger entries carry any views field, all stale except the 3 G2G clips checked 2026-12-09 (44/44/3 views, $0.00 earned, $0.00 held, $1.50/1K, $2.50 min = 1,667-view unlock — none close).
- Stale measured subset used for pattern analysis, labelled as such: analytics/checkpoint-2026-10-24.csv, 200 ledger clips with views: total 2,001, median 0, mean 10.0, max 720, 183/200 (91.5%) at ≤10 views, 4 at ≥100, 0 at ≥750.
- Studio audit 2026-11-04 (28 days to ~Nov 2) is the freshest channel-level read.

## Ledger state (files, 2026-12-10)
- 388 entries: 333 Pending, 11 Approved, 30 Rejected, 8 DUPLICATE-DO-NOT-SUBMIT, 4 Blocked (Warhammer), 2 HOLD.
- Approved: FundingPips 4, Antoine Sallis 4, G2G 3. Recorded earnings $0 everywhere they are recorded (dashboard earned_usd 0.0 on all campaigns, generated 2026-12-10 11:27 IST; G2G $0.00 paid/held verified 2026-12-09). Current Whop balance unmeasured (sign-in wall).
- Rejected 30: 27 Juvon, verbatim "The campaign owner requested a refund of the remaining budget"; 3 FundingPips ("resources changed please check the updates", "resopurcs has been changed, please chek. the upldates", "wrong campaign"). No quality-based rejection reason is recorded anywhere — rejections so far are campaign-side money events, not edit verdicts.
- Last clipping upload/submit: 2026-11-02 (Bryan x2 SeedThoughts, Jacob x1 LedgerLens). Nothing shipped during the pause; dashboard uploaded_today/submitted_today = 0. The previous fixes (V4 edit layer, retention-first lane locks, Studio-audit ranked fixes) therefore have NO post-fix performance data: V4's first ship was the 2026-11-02 Bryan clip, views unmeasured. Anyone claiming V4 moved numbers is guessing.

## What worked (numbers)
- Sermon lane on SeerSays is the only proven distribution: Studio 9,632 views/28d, 95.3% feed, 39.3% stayed, 52.5% avg viewed. Oct 24 checkpoint: Bobby campaign = 1,247 of 2,001 measured ledger views (62%) across 29 clips, max 720; SeerSays channel subset 978 views/9 clips vs SeedThoughts 269/20.
- ClipHustle/Boxabl celebrity-hook lane is the second working channel: Studio 2,059 views/28d, 76.1% feed, 52.6% stayed, 62.1% avg viewed. (Oct 24 Boxabl clip subset predates the celebrity-only rule: 19 views/18 clips, median 0 — that is the factory-tour failure the rule already killed, not evidence against the current format.)
- Retention when seen is strong on no-feed channels: Reuben 92.2% avg viewed, LedgerLens 87.0%, MindBloom 84.9% (Studio). Edits are not the measured blocker; discovery is.
- FundingPips was the best per-clip campaign in the Oct 24 subset (433 views/7 clips, median 58, max 210) — and it is dead/rejected-out. Best economics and best views both sat in a campaign that refunded.

## What didn't (numbers)
- Factory baseline stands unrepaired: Oct 24 subset median 0, mean 10.0/clip, 0/200 at the 750-view floor vs the baseline that forced V3 (~16/clip, median 6, 0 at 750). On the measured subset the fleet is at or below baseline; there is no newer measurement to claim otherwise.
- Queued campaigns' ledger history (all Pending, all ≥72h old, current views unmeasured): Boxabl Official 50, Bryan 33, Jacob 31, Reuben 18 (12+6 slug split), Manson 11 (7+4 slug split), Mr. Pa 9, Higgsfield 1. Oct 24 measured subsets: Jacob median 0, mean 0.4 (n=14); Boxabl (pre-celebrity-rule) median 0, mean 1.1 (n=18). Bryan/Manson/Mr. Pa/Reuben/Higgsfield have no measured subset in the checkpoint.
- Unlock math vs proven reach: Bryan needs 3,000 views/clip (Tier C, $1/1K min $3) — above the best ledger clip ever measured (720) and above SeerSays' best sermon clip in the Oct 23 baseline (1,184, non-ledger). Jacob 1,250, Mr. Pa 1,500 (YT), Manson ~1,333 (Tier B), Higgsfield 1,112, Reuben 1,000, Boxabl ~2,000+ at $0.50/1K (Tier B per map). No measured clip has ever reached any queued campaign's unlock floor. Earnings $0 is the arithmetic result, not bad luck.
- Duration/hour patterns in the Oct 24 subset are confounded by channel (60s+ mean 49.1 is the SeerSays sermon clips; 12:00–17:59 IST mean 22.5 likewise) — no duration-band or upload-hour verdict is defensible from this data. Hook type and V3-vs-V4 are unmeasured dimensions in the ledger (no hook/edit-layer field); do not let anyone quote a hook verdict from these files.
- SeedThoughts/RipVault/Fortnite swipe leak stands from Studio (72.4%/78.1%/75.5% swiped) with no post-fix data.

## Fixes applied this run
1. Measurement file created: performance/views-2026-12-10.json (temp-then-copy, read back: 388 clips, current views explicitly unmeasured, stale sources labelled). The performance/ directory did not exist before.
2. SeerSays route fix: bryan-loritts-x-oceans bound as an additional SeerSays route in channel-campaign-map.json (backup channel-campaign-map.json.bak-20261210-perf-review), render_map.py re-run, read back verified in map JSON, channel-campaign-map.md, and seersays/campaigns.json. Rationale: Bobby route is not-accepting ($19.04 left, paused, per 2026-12-09 budget check note in map), SeerSays is the proven sermon feed lane, Oceans bio already verified on SeerSays 2026-10-21 (requirements checklist). Caveat recorded in the map note: Tier C 3,000-view unlock still applies; binding is not a volume order.
3. This review + a dated note appended to campaigns.md.

## Fixes NOT applied, and why (DEAD_ROTATE)
- No campaign was rotated out. The 72h DEAD_ROTATE view triggers require measured views; current views are unmeasured for every clip (both sources blocked above), and the only measured subset is 47 days old and predates the Boxabl celebrity-only rule and V4. Rotating Boxabl/Jacob/Bryan on that subset would treat unmeasured clips as failures, which the standing rules forbid, and signed-in data governs over stale/public data. Juvon (27 refund rejections) and Bobby/Fortnite/Juvon-class dead routes are already marked not-accepting/dead in the map/queue — no rotation action remains there.
- The 2026-12-10 production queue (80 clips: 12 each x6 + 8 Boxabl, all "needs_source_check") was NOT edited by this review: it is the planner/main agent's launch artifact, and with all OAuth tokens dead nothing in it can upload until re-auth anyway. Recommendation below stands instead.

## Proposed / parked
- PROPOSED to main chat (edit-standard.md untouched): add hook_type and edit_layer (V3/V4) fields to the ledger/manifest schema so the next review can actually split performance by hook and edit layer; today both dimensions are unmeasurable from files.
- PROPOSED: first resumed batch per lane should be a measured test batch (≤3/channel/day caps already enforce this), with a views pull 72h after first ship before any 12-per-campaign session target is treated as justified. The 80-clip queue target has no measured support: at Oct 24 rates (mean 10/clip, 0% at unlock) 80 clips project to ~800 views and $0.
- PARKED: SeedThoughts hook rework verdict, duration/hour rules, DEAD_ROTATE on Jacob/Boxabl/Bryan — all await one fresh measured pull.
- Scout priority unchanged: a faith-lane campaign with a ≤1,000-view unlock for SeerSays would outrank Bryan Tier C on the standing #1 filter; Bryan binding is a stopgap route, not the answer.

## Needs Bishal / main agent (physical auth only)
- Content Rewards sign-in (email 6-digit code) to read submissions analytics; and YouTube re-auth for the fleet (all 20 tokens invalid_grant) before any resumed upload. Per standing order the main agent collects the Gmail OTP itself when Bishal authorizes that check; this detached run did not trigger a code.
