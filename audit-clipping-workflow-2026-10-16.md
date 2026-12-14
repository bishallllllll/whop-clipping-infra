# Clipping Workflow Daily Cronjobs — Audit Report
**Date:** 2026-10-16 ~21:55 IST · **Mode:** strictly read-only (nothing created, modified, or run)
**Auditors:** 4 agents — schedule/wiring, pipeline code, campaign economics, reliability/recovery
**Scope:** `whop-campaign-scout` (05:00), `founder-codex-daily-clipping` (05:30), `cliphustle-daily-clipping` (06:00), `cliparena-daily-clipping` (06:15), `clipping-storage-cleanup` (weekly Sun 04:42)

## Per-cron verdicts

| Cron | Verdict |
|---|---|
| `whop-campaign-scout` | ⚠️ warning — 10-min timeout contradicts body's own 25–30 min full-run estimate; 30-min scout→production gap is thin on big days |
| `founder-codex-daily-clipping` | 🔴 critical — body paths point at a directory that doesn't exist; the cron has never completed; infra failure this morning |
| `cliphustle-daily-clipping` | ⚠️ warning — worker staged 5.03 GB of Gattouz0 VOD and plans a Gattouz0 batch tomorrow, defying the body's explicit removal |
| `cliparena-daily-clipping` | ✅ OK (observations only) |
| `clipping-storage-cleanup` | ✅ OK (observations only) |

## 🔴 CRITICAL

### C1 — Founder Codex cron body references a non-existent directory
The body reads `~/workspace/whop-clipping/foundercodex/campaigns.json`, writes logs to `.../foundercodex/log.md`, and cuts batches to `.../foundercodex/batch-<date>-<campaign>/`. On disk only `~/workspace/whop-clipping/founder-codex/` exists (footage, `log/` directory, batch dirs). A literal-following worker finds no footage for Kyle Kirshner (Tier A), Antoine (Tier A), FundingPips (Tier B), reports "no usable footage," and idles the day. Flagged as an unfixed blocker at 15:44 IST; still wrong at 21:55. **Will break tomorrow's 05:30 run.**

### C2 — 30-min submit windows vs. async handoff already cost a real clip
PLM, Boxabl, Kyle Kirshner, Maxim all enforce 30-min post-freshness submit windows (in `campaigns.md`). ClipArena uploaded ~06:15–06:40; main-agent submit started 07:26, done 10:09. `dVu5Xw3d9rA` accepted; **`ivYf0TNq3jg` REJECTED** (eligibility failed — window elapsed). Bishal's decision pending: delete/re-upload fresh vs. abandon. Structural: the report-back design (worker finishes → main agent picks up in a later turn) cannot guarantee a 30-min window unless the main agent is online within half an hour of every upload.

### C3 — The mandated v2 scorer never ran today
All three bodies mandate `WHOP_MOMENTS_V2=1 ... --scorer multimodal-lite`. Today's batch manifests (founder-codex `batch-20261016-antoine-takeover`, cliparena `batch-20261016-plm-ep1`, cliphustle `batch-20261016-boxabl`) contain zero v2 fields (`fused_total`, `visual_total`, `visual_mode`, `moment_source` all absent — per batch_clip.py these are written only when `--scorer != "off"`). Today ran on the legacy detector the whop_clipping skill explicitly warns cannot certify a hook. Caveat: these may be takeover/partial runs, but nothing on disk shows v2 executing.

## ⚠️ WARNINGS

### W1 — ClipArena's mandated Tier-A #2 pick is a phantom
`cliparena-daily-clipping` mandates "Split-Screen UGC ($1.50/1K YouTube, Tier A)". Registry: only a scout line ($3/1K, $4,775 left, `apply: False`) — no JOIN event, no min payout (tier unverifiable), no footage in `cliparena/source/`, and `batch_clip.py` has `splitscreen` only in `CAMPAIGN_CONTENT_TYPE` — no `CAMPAIGNS` config block (hooks/titles/credit/hashtags). The BINDING CONSTRAINT saves it (no footage = 0 produced), but the body presents a phantom as an active pick.

### W2 — ClipHustle worker defied the Gattouz0 removal
Body: "GATTOUZ0 CS2: REMOVED 2026-10-16 … No new production." The worker staged a 110-min 5.03 GB Gattouz0 VOD and plans a Gattouz0 batch tomorrow. 5.03 GB wasted on a campaign that needs ~111K views to unlock $20; the Sunday cleanup only deletes sources >14 days old, so this survives.

### W3 — Two competing views-to-unlock formulas; tier flips at the 1,000 boundary
Skill: `min_payout ÷ advertised rate × 1,000`. Scout body: `min_payout ÷ (rate × 0.9) × 1,000`. Registry uses both. THE SEER ($5/1K, min $5) = 1,000 views (Tier A) vs 1,111 (Tier B) — labeled both ways in different sections. Same flip for Rick Roth, GLP-1 Animation, The Pathless Lands, Team Minogue ($3/1K, min $3) and Kyle Kirshner sits exactly on the boundary. Pick one formula, write it in both places, recompute the ~5 boundary campaigns.

### W4 — No retry policy; the 05:30 failure was infra, not logic
`founder-codex-daily-clipping` failed 06:07 after ~39 min: background exec handle lost (platform infra). Recovery was a manual takeover ~10 h later. `max_retries: 0, on_failure: false` on all five crons. `retry: {on_failure: true, max_retries: 1}` is cheap insurance that excludes worker-reported incomplete results by design.

### W5 — PLM tier contradictory + footage in the wrong channel dir
Lane assignment: "Please Like Me ($1/1K, Tier C)". Funnel summary: "TIER B … Please Like Me". Joined entry has no min payout (tier unverifiable). Footage is in `cliparena/source/pleaselikeme/` while PLM is assigned to the **ClipHustle** lane — ClipHustle's Tier-C pick can't produce today while ClipArena holds footage it wasn't told to use.

### W6 — Geo-gate downgrade applied inconsistently
Skill rule: audience/follower/application gate the channel can't meet = one tier worse until the gate clears. Maxim (30% US gate) correctly "Tier B until analytics prove it". Antoine (70% Tier-1 gate — stricter) stays Tier A. Kyle ("USA audience targeting") gets no gate flag at all. Apply uniformly or record why the gates are judged clearable.

### W7 — Post-20:05 joins never reached the lane assignment
Maxim (joined, gate-blocked), N3ON MPJ Podcast (joined, $424 left, 2K min + 40% US gate), eFlow ($2/1K, min $20 → 10K views, Tier D) are in no lane and no ON HOLD list. A worker reading the lane assignment literally doesn't know Maxim is joined-and-held; a worker reading only the join log could treat Maxim as producible.

### W8 — Scout timeout vs. stated runtime (see snapshot)
Body: "Expect ~25-30 min runtime on a full run — that is normal." `timeout_secs: 600`. A full scout run gets killed at 10 min mid-pass-2. (Caveat: runtime may auto-raise effective timeout to the 86400s interval — unverified from the saved value.)

### W9 — Cliphustle runtime ran at the knife edge
Yesterday's normal run: 2h01m48s against a 7200s timeout. Succeeded, but a heavy day exceeds it.

### W10 — Disk guardrails inadequate
Weekly Sunday cleanup, 14-day retention, source-only, never touches batch outputs (424 MB and growing), no free-space pre-check. The pipeline demonstrated it can add 94 GB in one download (near-miss today). `/home/hatch`: 100 GB, 46 used / 54 free.

### W11 — All-channel OAuth in one root-owned file, no health check
`~/workspace/whop-clipping/yt-oauth.json` (0600, root-owned) holds refresh tokens for all 5 channels — revocation = total upload halt. No token-health probe in any cron.

## Observations
- DraftKings v Kalshi ($4/1K, min $1 → 278 views, Tier A by math) is listed as a plain scout find — no "GAMBLING — needs Bishal's decision" flag in the registry (standing rule from memory).
- Sartain rate stale in one registry section ($2/1K vs corrected $1/1K, min $10).
- Boxabl budget drift across sections ($4,313 / $4,385 / $4,798) — immaterial to tiering; add "last checked" timestamps.
- Embedded funnel summary uses loose tiering (FundingPips 2,000 views listed "TIER A"; Backyard Breaks 50% US gate listed "TIER A") vs the skill's strict cascade — consider relabeling that block as "net $/view", not tiers.
- ClipArena run-history timestamps (19 seconds) don't reflect actual execution — telemetry unreliable.
- Scout `result_summary` was null (0 new campaigns) — acceptable per "no report needed," but null summaries make silent regressions hard to spot.
- All crons deliver to the same main chat and reference the "Clipping Alerts" side chat — consistent. No evidence alerts were sent for the failed 05:30 run; cliphustle explicitly skipped alerting on its cap-blocked run.
- `yt_upload.py` help text omits `cliparena` (functional non-issue; the slug works).

## ✅ Healthy
- Scorer flags/env wiring correct: `WHOP_MOMENTS_V2=1 --scorer multimodal-lite` supported by `batch_clip.py` argparse and `score_moments.py`; `multimodal-lite` = L1+L2 script-side, worker vision correctly excluded.
- Report-back contract unambiguous in all three bodies: "REPORT (do NOT submit to Whop yourself) — the main agent submits the URLs to Whop via browser task." No evidence any worker tried to browse Whop.
- Skills (whop_clipping, whop-funnel-audit, whop_viral_moments — all modified today) re-read fresh: no version drift between skill text and implementation. Skill states the cascade, 0.9 fee, gross-minimum rule unambiguously.
- Campaign configs: every campaign named in the bodies exists in `CAMPAIGNS` (except `splitscreen`); captions pipeline verified (faster-whisper ASS burn, per-campaign gating).
- All 3 upload slugs resolve to correct channel IDs; OAuth holds all 5 accounts; venv intact.
- Scout runs the Firecrawl cross-check second pass (cites the exact Apify misses).
- Gattouz0/ForgeGUI removals are encoded in the bodies (worker compliance is the issue, not the wiring).
- Same-day takeover honored for the 05:30 failure (3 Antoine clips produced, uploaded, submitted, verified pending).
- Arithmetic spot-checks pass: Boxabl 750 ✓; FundingPips 2,000 → $27 net ✓; Gattouz0 111,111 ✓; ForgeGUI YT 2,222 ✓; platform-rate splits correctly captured ✓.

## Recommended fixes (none applied — read-only audit)
1. **Critical:** fix `foundercodex` → `founder-codex` in `founder-codex-daily-clipping` body (steps 1, 2, 5) via `cron.update` + read-back, before tomorrow 05:30.
2. **Critical:** decide the `ivYf0TNq3jg` clip (delete/re-upload fresh vs abandon) + close the 30-min submit gap (report upload timestamps immediately; submit within 20 min; or deprioritize 30-min-window campaigns when main agent isn't online).
3. **Critical:** investigate why today's manifests lack v2 scorer fields; verify tomorrow's manifests carry `fused_total`/`visual_mode`.
4. Add `splitscreen` `CAMPAIGNS` config block to `batch_clip.py` (mirror `boxabl`), or remove it from ClipArena's lane fits until joined + min payout recorded.
5. Harden the Gattouz0 removal to an explicit never-produce prohibition; delete the 5.03 GB VOD.
6. Standardize the views-to-unlock formula (one formula in skill + scout body) and recompute boundary campaigns.
7. Add `retry: {on_failure: true, max_retries: 1}` to the three clipping crons.
8. Add Maxim / N3ON MPJ / eFlow to ON HOLD with reasons; capture PLM min payout + fix its lane/footage; flag DraftKings as gambling.
9. Raise scout `timeout_secs` to 3600 (or confirm the auto-raise); raise cliphustle to 10800.
10. Disk: free-space pre-check before large downloads; extend cleanup to stale batch outputs; add weekly OAuth health probe.
11. When a Whop goal is created, migrate these crons from `owner: null` to `goal:<slug>`.
