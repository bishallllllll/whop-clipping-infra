# Forensic Audit — Publishing Workflow Workstream

**Scope:** read-only audit, 2026-10-28 ~04:00 IST. No uploads, submits, browser tasks, cron/hook changes, VM start/stop, or destructive changes were made.
**Workstream:** publishing only. Editing quality, creative performance, and campaign economics are other workstreams' scope; this report separates *technical publishing success* (a video is live) from *audience distribution* (views).

## Evidence snapshot (programmatically counted, not transcribed from a rendered view)

- `upload-guard-log.json`: 445 entries. Whop channels: 340 distinct video IDs. Non-Whop (glitch/dread/money-mechanics/empires-fall): 105 entries.
- `submissions-ledger.json`: 308 entries under the top-level `entries` key — Pending 257, Approved 7, Rejected 30, DUPLICATE-DO-NOT-SUBMIT 8, Blocked/HOLD 6.
- `submit-outbox/`: root 0 live triggers at audit time; `submitted/` 260 files (all in ledger); `duplicates-archived/` 34; `expired/` 4; root `expired/` 72 files.
- `channel-campaign-map.json`: 15 channels, 48 campaigns — live 12, vetted 14, joined 4, thin 3, gated 4, not-accepting 6, dead 1, verify 2, brief-read 1, yt-no 1.
- `workflow_doctor.py` latest run on disk: `doctor-run-now.json`, 2026-10-27 21:13 IST — ok=true, fixed=[], issues=[], oauth_dead=[], census 19/19, project uploads that IST day 36, live triggers 0, VM TERMINATED. The older `workflow-doctor-last-report.json` (2026-10-26 04:13, SeerSays dead) is stale and must not be quoted as current.
- Dashboard (`dashboard/dashboard-data.json`, generated 2026-10-28 03:56 IST): 15 channels, 46 campaigns, ledger_total 308. It contains **zero** views / impressions / retention / swipe / CTR fields — it is a publishing ledger, not a performance system (see R11).
- Baseline analytics on disk (`analytics/baseline-2026-10-23-summary.json`): 294 clips, 292 found on YouTube, median views 0, mean 23.2, total 6,769. That is the distribution problem; publishing success alone does not explain it, and this workstream does not re-litigate creative causes.

## What is currently healthy (verified, not assumed)

1. **Single upload choke point exists in code.** `yt_upload.py` is the only writer of submit triggers, refuses Whop uploads without `--campaign` (exit 4), and writes the trigger immediately after a successful PUT. Cron bodies for the three daily clipping crons correctly repeat that rule.
2. **Guard + pacer + budget blocks are wired.** `guard_check()` (calendar-day + rolling-24h caps), `pacer_check()` (per-channel, MAX_OPEN_SUBMIT_WINDOWS=2, fixed 2026-10-26), and `campaign_budget_check()` (dead / not-accepting / $0) run before every non-`--ignore-guard` upload, in that order.
3. **Hook / cron matrix is clean at audit time.** Hooks: `whop-local-submit-trigger` enabled, `whop-submit-queue-watcher` enabled, `whop-quota-watcher` enabled, `whop-submit-trigger` disabled — exactly the doctor's expected matrix for `production_stopped=false`. The three daily clipping crons are enabled. Root outbox is empty; no overdue live trigger.
4. **Auth is clean at the last doctor run.** All 19 `yt-oauth.json` accounts (same GCP client prefix 107393963125) refreshed without error on 2026-10-27 21:13. SeerSays (dead 2026-10-26) and Dread (dead 2026-10-27 17:43) are therefore **resolved at last check, not current failures** — but see R8: rot recurs and re-auth always needs Bishal.
5. **Submit-leak is nearly closed.** Of 53 Whop guard videos with no ledger entry, 51 are explained by `expired/` / `duplicates-archived/` / `submitted/` files. Only 2 remain unexplained (R7).

## Ranked publishing failures

### R1 — HIGH / HIGH confidence — The 30-minute submit window is a structural single point of failure, and it is main-agent-only
- **Evidence:** Whop's window is server-enforced against the YouTube publish timestamp (rejections proven on Boxabl, Please Like Me, Kyle Kirshner, FundingPips, Antoine Sallis, Arena Club, 2026-10-18/19; recovery is only a fresh re-post with a new video ID). `expired/` holds 72 triggers and `submit-outbox/expired/` 4 more. The 2026-10-22 recovery batch (Jacob ×3, Kyle ×3, Bobby ×11) was refused on post-age. Submit is browser-only and main-agent-only (side chats / cron workers cannot drive the signed-in browser), so every upload creates a 30-minute deadline that only one human-paced actor can meet. Batch-at-end reporting on 2026-10-17 cost 8 clips (6 ClipHustle + 2 FundingPips aged out).
- **Files:** `yt_upload.py` (trigger write, `window_minutes` default 30), `~/hooks/scripts/whop-local-submit-trigger.sh` (expires + archives), `~/hooks/scripts/whop-submit-queue-watcher.sh` (wakes main at age ≥8 min).
- **Fix (safe, operational):** never start an upload unless main can submit within 20 minutes; pace by submits, not by the clock; keep the per-channel pacer. This is already the standing rule — enforce it in every run plan, do not relax it.
- **Fix (needs Bishal approval):** any change to *who* submits (e.g. a dedicated Upload Executor / submit delegation). That changes the standing main-only submit order and must not be done silently.

### R2 — HIGH / HIGH confidence — Cron bodies contradict the caps file and name dead campaigns
- **Evidence:** The three daily clipping cron bodies (dated 2026-10-27 06:45, before the 21:39 caps change) still say "currently 6/day", "DAILY TARGET: 6 uploads/day", and "Space uploads at least 30 minutes apart". `upload-caps.json` (2026-10-27 16:10) says 3/day, `min_spacing_min=0`, for all 15 clipping channels. A worker following the cron body targets 6, hits GUARD_BLOCK at 3, and has a half-planned batch; a worker following the spacing line delays submits for no reason. The same bodies' tier cascades still name dead / not-accepting campaigns as top picks: Boxabl x ASG (not-accepting, $3.65), Please Like Me (not-accepting, $58.23), and ClipArena's lane is written as "general/gaming/sports/entertainment/homes" vs the map's sports/cards. Founder-Codex's body still lists FundingPips as Tier B.
- **Files:** `~/workspace/goals/whop-content-rewards-clipping/crons/daily/cliparena-daily-clipping__daily@06:15:00_user_current.md`, `cliphustle-daily-clipping__daily@06:00:00_user_current.md`, `founder-codex-daily-clipping__daily@05:30:00_user_current.md`; `~/workspace/whop-clipping/upload-caps.json`.
- **Fix (safe — implements Bishal's already-approved 2026-10-27 21:39 order):** rewrite the three bodies to 3/day, spacing 0 / submit-paced, and delete dead-campaign tier picks. Notify Bishal when done; do not silently change the *schedule* (05:30/06:00/06:15) — that is a separate approval.

### R3 — HIGH / MEDIUM-HIGH confidence — `yt_upload.py` never verifies the published video, and a playlist failure silently kills the submit path
- **Evidence (code-read, not a live test — this audit made no uploads):**
  - After the PUT returns an ID, the code calls `guard_record()`, then `add_to_playlist()` (uncaught exception), then writes the outbox trigger. If `add_to_playlist()` raises, the script exits non-zero **after** the video is live and guarded, but **before** the trigger is written — a submit leak by construction.
  - No post-upload check at all: no `videos.list` for `privacyStatus`, `uploadStatus`/`processingStatus`, title, or description. A video that is private, unlisted, still processing, or mis-titled gets a trigger indistinguishable from a clean public Short. The guard record stores only `{channel, video_id, uploaded_at_ist}` — privacy, campaign, and title are not recorded, so visibility/processing failures are **un-auditable from the guard log**.
  - Single-chunk PUT, no retry, no resume: a network drop mid-PUT is a failed upload with no resumable session recovery, despite the upload URL being a resumable session.
  - `access_token()` has no error classification: `invalid_grant`, quota 429, and network errors all surface as an unhandled exception, so workers cannot distinguish "re-auth needed" from "wait for quota reset".
- **Files:** `~/workspace/whop-clipping/yt_upload.py` (`upload()`, `guard_record()`, `add_to_playlist()`, `access_token()`).
- **Fix (safe, code-only):** write the trigger *before* the playlist call (or wrap playlist in try/except and log, never abort the trigger); add a `videos.list` verification (public + processed, or at least public + uploadStatus) before the trigger; retry only network/5xx, never 429/`uploadLimitExceeded`; classify token errors. Test with a dry-run / unlisted probe only if Bishal approves a test upload — otherwise verify by code review + the next real upload's log.

### R4 — HIGH / HIGH confidence — Guard and budget checks have bypassable paths
- **Evidence (code-read):**
  - `guard_check(channel)` does **not** call `_slug_for()`. If a caller passes a raw channel ID instead of a slug, `caps.get(channel_id)` falls through to `default` (3) and the history filter `ch == channel_id` matches nothing — the cap is effectively bypassed. `pacer_check()` does use `_slug_for()`; `guard_check()` does not. This is a latent bypass, not a proven exploited one (all current guard entries are slugs except two legacy display names, which `_norm_channel` maps).
  - `--ignore-guard` is policy-only ("main agent only" in the help text). Nothing in code enforces who may pass it.
  - `campaign_budget_check()` returns None (allowed) for any campaign name that does not exactly match a map slug/name after normalisation — a typo'd campaign (e.g. `boxabl` vs `boxabl-official`) bypasses the budget block and writes a trigger Whop cannot match. Unknown campaigns are allowed by design (comment: "map is routing, not a whitelist") — that design choice is the hole.
  - Gated / verify campaigns are **not** blocked: `bucket-golf` (gated, $944.98), `forgegui` (gated, $26,512.47), `its-personal-podcast` (gated, $1,942.34), and `gym-molly` (verify, $600.33) are assigned to pixelplays / lootlocker / trendsnip / repcircuit and will upload + trigger today, even though their gates are unverified.
  - No lane-fit check and no duplicate check exist in `yt_upload.py` at all. `moment_check.py` and DROPPED.md are policy, not code — a worker that skips them uploads anyway.
- **Files:** `~/workspace/whop-clipping/yt_upload.py` (`guard_check`, `campaign_budget_check`, `upload`), `channel-campaign-map.json`.
- **Fix (safe, code-only):** normalise the channel with `_slug_for()` at the top of `guard_check()`; fail closed on unknown campaign slugs (return a CAMPAIGN_UNKNOWN block instead of None); keep a single allow-list of statuses that may upload.
- **Fix (needs Bishal decision):** whether gated/verify campaigns may upload at all. Blocking them changes production for ForgeGUI / Bucket Golf / It's Personal / Gym Molly — do not silently block; put the question to Bishal with the gate evidence.

### R5 — MEDIUM-HIGH / HIGH confidence — Burst publishing is in the history and spacing 0 + pacer 2 still permits it
- **Evidence:** Guard-log gaps under 5 minutes between consecutive uploads on the same channel: motivewave 14, founder-codex 11, cliparena 10, seedthoughts 10, ledgerlens 8, cliphustle 4 (minute-resolution timestamps, so these are same-minute / few-minute bursts, not clock artefacts). Peak days: 2026-10-20 78 guard entries fleet-wide, 2026-10-23 76, 2026-10-26 68; single-channel days of 10–12 (ledgerlens 2026-10-20: 12, founder-codex: 11, cliparena/seedthoughts/motivewave: 10). MindBloom's first day (5 uploads, 3 within 25 seconds, from a 2-day-old channel) is the documented instance. With spacing now 0, the pacer (max 2 open windows per channel) is the only burst brake — it permits 2 rapid uploads per channel, then a third only after a submit lands.
- **Files:** `upload-guard-log.json`, `upload-caps.json`, `yt_upload.py` (`pacer_check`).
- **Fix (safe):** keep the pacer; add a soft warning (not a block) when a channel's last upload was <10 minutes ago, so a burst is a conscious choice, not an accident. Any return to a hard spacing minimum needs Bishal's word, since he removed spacing on 2026-10-27.

### R6 — MEDIUM-HIGH / HIGH confidence — API quota and per-channel limits are two different ceilings, and both have bitten
- **Evidence:**
  - Project quota (GCP project 1073939631252, `Video Uploads` bucket): exhausted 2026-10-21, HTTP 429 "Quota exceeded for quota metric 'Video Uploads'", verified live twice by probe-only session-init (no bytes sent). Reset is midnight Pacific = 12:30 IST (PDT) / 13:30 IST (PST). The current official default is 100 `videos.insert`/day in its own bucket — **not** the header in `yt_upload.py`, which still says "10,000 units/day (~6 video inserts/day)" and is stale and actively misleading.
  - Per-channel `uploadLimitExceeded` (distinct from project quota, threshold unpublished): ClipHustle after 9 batch uploads on 2026-10-16; founder-codex at 10–11 and cliparena at its rolling cap on 2026-10-21. A failed insert at this limit ends that channel for the day.
  - Current headroom is real but not unlimited: doctor 2026-10-27 21:13 reports 36 project uploads that IST day; guard log shows 37 IST-day entries on 2026-10-27 and 68 on 2026-10-26. The dashboard counts only clipping channels and excludes EYK channels, which share the same GCP project/client — true project usage is Whop + EYK, and an IST day straddles two Pacific quota days, so IST-day counts understate/overstate the bucket at the edges.
- **Files:** `yt_upload.py` (header comment), `dashboard/check.py` (channel counts, EYK excluded), `~/hooks/scripts/whop_quota_check.py`.
- **Fix (safe):** correct the header comment to the 100-insert bucket + Pacific reset; make the dashboard/quota checker report project usage in Pacific time and include EYK channels. Never retry a 429/`uploadLimitExceeded` — that is a hard stop for the day, per the rate-limit rule.

### R7 — MEDIUM / HIGH confidence — Duplicate publishing across channels is real, and the code does nothing to stop it
- **Evidence:**
  - Ledger exact-title duplicate groups: 3. Two are both Pending (unwithdrawable on Whop): Boxabl "inside boxabl's folding home | full tour" on cliphustle twice (`6IYBeIJTokI`, `c-chcPMlXX8`), and Arena "he pulled a wemby and lost it" on ripvault twice (`EkwzxcPmsdE`, `OXD5VyCij2A`). The third is a Founder Codex pair where one is already marked DUPLICATE-DO-NOT-SUBMIT.
  - Known twins outside exact-title matching (title matching is not duplicate detection): Kyle `1xT4xgNUVnc` shipped 2026-10-27 as a word-for-word twin of still-Pending `1wkM9hVAPyA` (DROPPED.md at 06:10 was not consulted); Oct 20 concurrent collisions (`WUsNMfpNlwk`/`c7XIgFEfdYo`, `8EN27Jb6IUE`/`ewlyMEc33PE`) — undeletable twins live on MotiveWave, never to be submitted.
  - Guard-vs-ledger reconciliation: 53 Whop guard videos have no ledger entry; 51 are explained (expired/duplicates/submitted archives); **2 are unexplained: `GK11MQWnIRs`, `Jp1CVC_gEK4`** (the latter was the doctor's submit-leak on 2026-10-24/25). Conversely, 19 ledger entries have no guard entry, including 4 founder-codex Pending entries — consistent with uploads made outside `yt_upload.py` (Studio/manual) that bypass guard, pacer, budget, and trigger logic (doctor state also records an Oct 23 off-script case: seedthoughts real=8, guard=7).
- **Files:** `submissions-ledger.json`, `upload-guard-log.json`, `submit-outbox/duplicates-archived/`, `expired/`, `moment_check.py`, batch `DROPPED.md` files.
- **Fix (safe):** enforce `moment_check.py` + DROPPED.md + transcript-level twin check as a pre-upload gate in the run plan (code-enforcing it inside `yt_upload.py` is also safe, but changes the uploader's contract — test it on a dry run first); investigate the 2 unexplained videos (oEmbed + title compare) before any re-upload of the same moments.
- **Fix (needs Bishal approval):** deleting or privating any live twin. Never delete a YouTube video or a ledger entry on inference.

### R8 — MEDIUM / MEDIUM confidence — Auth rot recurs; the current state is clean but the recovery path is Bishal-only
- **Evidence:** SeerSays invalid_grant first seen 2026-10-26 01:42, reported repeatedly (dedupe: new=false) until re-authorised on 2026-10-26 evening; Dread invalid_grant on 2026-10-27 17:43; both absent from the 2026-10-27 21:13 doctor run (oauth_dead=[]). A separate, still-open owner question: Dread Stories is owned by neither signed-in Google account (Studio "you don't have permission" under both), so its token/description work remains blocked regardless of refresh health.
- **Files:** `yt-oauth.json` (0600, contains `client_secret` on disk — do not copy, share, or log it), `workflow_doctor.py` §9 (token liveness probe), `workflow-doctor-state.json`.
- **Fix (needs Bishal approval):** any re-auth, scope change, credential rotation, or account-ownership change. Studio-first rule applies: never ask Bishal for a consent click until Studio has been tried and failed for that exact job. This audit did not test token refresh live (that would use credentials) — the doctor's 2026-10-27 21:13 result is the evidence, not a fresh probe.

### R9 — MEDIUM / HIGH confidence — Channel / campaign mapping conflicts are unresolved and the uploader cannot catch them
- **Evidence (from `channel-campaign-map.json` itself):**
  - ClipArena: map lane sports/cards, map campaigns `['arena-club']` (dead, $0), but map campaign `boxabl-official` lists channels `['cliphustle', 'cliparena']` — Boxabl housing on a sports/cards channel, two-lane dilution flagged since 2026-10-26.
  - Founder-Codex: map campaigns `['kyle-kirshner']`, but `antoine-sallis` (live, $228.60, $2/1K) has an empty channel list while Antoine clips shipped via Founder Codex in the 50-clip push (ledger 307).
  - MindBloom: lane "faith/self-growth (parked)" yet still assigned `bryan-loritts-x-oceans` + `clipfarm-solved-manson`; caps now 3/day (un-paused 2026-10-27) while the map still says parked.
  - ClipCrave (lane UNDECIDED, no campaigns) and RipVault (parked, no campaigns) both have caps 3/day — cap without a route invites off-lane filler to hit the number.
  - `boxabl-official` is recorded as LIVE in the map vs a "DROPPED 2026-10-22" label in `dashboard/campaigns-meta.json` (listed in the map's own `conflicts_to_resolve`).
  - `lovable-clipping` has no campaign ID on file (status verify, known since 2026-10-23) — budget unchecked, do-not-produce.
  - Ledger channel strings are inconsistent (e.g. `SeedThoughts` vs `seedthoughts`, `MotiveWave` vs `motivewave`, display-name forms) — aggregation by channel in any downstream tool that does not normalise case will split one channel into two. The guard log itself is mostly slug-clean; the ledger is not.
- **Files:** `channel-campaign-map.json` (channels, campaigns, conflicts_to_resolve, unassigned_or_no_yt), `submissions-ledger.json`, `yt_upload.py` (CHANNELS uses legacy slugs lootlocker/repcircuit/motivewave — stable, but display names have since changed to ForgeGUI / Reuben / Blind Box Hunt).
- **Fix (safe):** normalise channel strings to lower-case slugs in every aggregation script; record the map conflicts in one place.
- **Fix (needs Bishal decision):** ClipArena's lane, Antoine's map assignment, MindBloom parked-vs-3/day, ClipCrave's lane, RipVault's route. These are routing decisions, not text edits.

### R10 — MEDIUM / MEDIUM confidence — Concurrent uploads can corrupt the guard log (no lock, no atomic write)
- **Evidence (code-read):** `guard_record()` reads the whole `upload-guard-log.json`, appends, and rewrites it — no file lock, no atomic rename, no append-mode write. Two uploads finishing in the same second (the Oct 20 pattern: 3 uploads at 22:05–22:06, plus main-agent uploads minutes later) can read the same old content and overwrite each other's entry. No proven corruption was found in the current file (445 entries, no duplicate video IDs in the guard log), so this is a latent race, not a confirmed loss — but a lost guard entry undercounts caps and creates a false submit-leak.
- **Files:** `yt_upload.py` (`guard_record`).
- **Fix (safe, code-only):** append-mode or lockfile + atomic rename for guard writes. Test under two concurrent dummy writes before relying on it.

### R11 — MEDIUM / HIGH confidence — Analytics collection is the biggest publishing-workflow gap for diagnosis
- **Evidence:**
  - The dashboard has no views, impressions, retention, average view duration, completion, swipe-away, or CTR fields at all (verified by key scan: campaigns carry only slug/name/rate/budget/earned/submissions/pending/approved/rejected/videos).
  - Analytics collectors exist but are point-in-time, not a feed: `analytics/collect_baseline.py` (2026-10-23 universe) and `collect_checkpoint.py` (2026-10-24) pull `views, estimatedMinutesWatched, averageViewDuration, averageViewPercentage` — no impressions, no swipe-away, no per-video retention curve, and the checkpoint script itself notes "a missing row means not reported, not zero retention" and "Analytics totals lag the Data API lifetime totals" (48h lag). Impressions/CTR are not available via the Analytics API path used (per 2026-10-24 notes) — Studio deep-read is the only source and was blocked on Bishal's 2SV approval.
  - Consequence: the publishing workflow cannot distinguish "uploaded but not yet reported" from "uploaded and seed-tested at zero", cannot correlate hook/length/metadata with retention, and cannot set per-channel thresholds from live data. Every "zero views" claim in the ledger/dashboard is actually "zero *reported* views at last collection", and the dashboard does not say when that collection was.
- **Files:** `dashboard/check.py`, `dashboard/dashboard-data.json`, `analytics/collect_baseline.py`, `analytics/collect_checkpoint.py`, `analytics/baseline-2026-10-23-summary.json`.
- **Fix (safe, code-only):** add a daily analytics collector that writes per-video views/AVD/AVP with its collection timestamp and lag note into the dashboard data (not into the 14KB artifact payload — keep it in a separate file), and record "last analytics collection" on every row it touches.
- **Fix (needs Bishal approval):** any Studio deep-read requiring his 2SV, and any new Analytics API scope/token. Do not expand token scopes silently.

### R12 — LOW-MEDIUM / HIGH confidence — Visibility and processing failures cannot be ruled in or out from current logs
- **Evidence:** No guard, outbox, or ledger field records `privacyStatus`, `uploadStatus`, or `processingStatus`. The doctor's leak check only covers uploads in the last 26 hours; an upload that failed processing, went unlisted/private, or lost its trigger more than 26 hours ago would not be flagged by any current check. No such failure was found in the evidence — this is an *absence of evidence* gap, not a confirmed failure — but the 2026-10-25 dashboard-feed disk-quota failure (check.py exit 1, Errno 122) and the 2026-10-25 budget-check traceback (KeyError 'rate', line 107/149) show that silent tool failures do happen and are only caught when a later pass re-runs them.
- **Files:** `upload-guard-log.json` (schema), `workflow_doctor.py` §1 (26h leak window), `dashboard/check.py`.
- **Fix (safe):** extend the guard record (R3) and extend the doctor's leak window to 7 days for Whop channels, with a "stale trigger" report rather than an auto-action.

## Technical publishing success vs audience distribution — the distinction that matters

Publishing, as a technical act, mostly works: 340 distinct Whop videos reached YouTube via the guard log, triggers are written, the doctor is clean, and the submit-leak is down to 2 unexplained videos. Distribution does not follow from that: the Oct 23 baseline median is 0 views across 294 clips. Nothing in this workstream's evidence supports "uploads are failing" as the main cause of zero views, and nothing supports "shadowban" as a diagnosis either — the failures above waste submissions (expired windows, duplicates, gated campaigns, burst days) and destroy measurability (no retention/impression data, no privacy/processing audit trail), but a live, public, correctly-submitted clip at zero views is a *distribution/creative* outcome, not a publishing failure. Do not conflate the two in the recovery plan.

## Fixes: safe without approval vs needs Bishal

**Safe to implement without new approval (code/config hygiene, no live, credential, account, or destructive effect):**
1. Correct the stale quota header in `yt_upload.py` (R6).
2. Normalise channel via `_slug_for()` in `guard_check()`; fail closed on unknown campaign slugs (R4).
3. Write the outbox trigger before the playlist call; add `videos.list` verification before the trigger; retry only network/5xx (R3).
4. Add file-lock / atomic write to `guard_record()` (R10); add campaign/title/privacy to the guard record schema (backward-compatible) (R3/R12).
5. Rewrite the three daily clipping cron bodies to 3/day, submit-paced, dead campaigns removed — implementing Bishal's 2026-10-27 21:39 order, schedule unchanged (R2).
6. Normalise ledger channel strings in aggregation scripts; extend the doctor's leak window to 7 days as a report, not an action (R9/R12).
7. Add a daily analytics collector (separate file, with collection timestamp + lag note) — no new scopes (R11).

**Needs Bishal's approval (do not do silently):**
1. Any change to who submits (main-only order) (R1).
2. Any cron *schedule* change, any cap change beyond the approved 3/day, any return to hard spacing (R2/R5).
3. Blocking or unblocking gated/verify campaigns (ForgeGUI, Bucket Golf, It's Personal, Gym Molly) (R4).
4. Routing decisions: ClipArena lane, Antoine map assignment, MindBloom parked-vs-active, ClipCrave lane, RipVault route (R9).
5. Deleting, privating, or re-posting any live video; deleting or reverting any ledger entry (R7).
6. Any re-auth, token-scope expansion, credential rotation, channel rename/handle/icon, or account-ownership change (R8).
7. Any Studio deep-read requiring his 2SV, and any test upload done purely to verify a fix (R3/R11).

## Outstanding questions for the parent / Bishal (not decided by this audit)

1. ClipArena lane: sports/cards or Boxabl housing?
2. ClipCrave lane and RipVault route — or accept both stay at cap-without-route?
3. May gated/verify campaigns upload, or are they held until their gates clear?
4. Is a test upload (unlisted, then deleted only on his word) approved to verify the R3 playlist/verification fix, or must verification wait for the next real upload?
5. The 2 unexplained videos (`GK11MQWnIRs`, `Jp1CVC_gEK4`): investigate only, or re-post their moments fresh (new video IDs, new caps, new windows)?

## Limitations

- No uploads, submits, browser checks, or live API probes were made; post-upload verification, token liveness, and YouTube-side processing status are therefore assessed from code + the last doctor run (2026-10-27 21:13), not from a fresh live check.
- Visibility (public/unlisted/private) and processing status cannot be verified from any log on disk — that is itself a finding (R3/R12).
- View/retention data ends at the Oct 23 baseline / Oct 24 checkpoint on disk; no newer per-video analytics file was found, so distribution claims beyond that baseline are out of this workstream's evidence.
- Secrets were not read, copied, or logged: `yt-oauth.json` was inspected for account keys and file mode only.
