# Autonomous Whop Clipping Pipeline — full workflow spec

Owner: main agent (Bishal's order, 2026-10-26 00:47 IST). Bishal hands over research →
decision → assignment → cutting → hook → spread shipping. He is only pulled in for:
(1) creating a brand-new YouTube channel (his Google sign-in click), (2) a lane pivot
for a channel that already has a lane, (3) a cap override, (4) a brief rule that changes
the deal (e.g. a geo/audience gate that kills the campaign for us).

## Stage 1 — Campaign research (per campaign, from real sources only)

1. Live Whop campaign page first: rate per 1K views (per platform card — the card wins
   over the page headline), min payout, max payout, budget remaining, accepting status.
   Dossier/map numbers never override the live page.
2. Brief: read the full brief doc (Google Docs / campaign page). Record: permitted source
   ONLY, minimum clip length (or "none stated"), required tags/mentions/CTAs, bio links,
   pinned comments, community joins, disclosures, post-lifetime rules, rejection triggers.
   If the brief is locked behind joining, mark it UNVERIFIED — never invent it.
3. YouTube Data API on OTHER clippers (search, videoDuration=short, order=viewCount):
   filter out the creator's own channel, same-name pollution (music videos, lookalikes),
   and off-source clips. Record sample size, median views, counts ≥1,000 / ≥10,000, max,
   median duration, top 10 clips with video IDs. State the filter and how many raw hits
   were dropped. Caveat always: search API returns top/relevant hits, not a random sample.
4. Payout math, shown in full: views to clear min payout gross, and after Whop's 10% fee
   (views = min_payout / (rate_per_1K × 0.9 / 1000)). Same for max payout.
5. Watching pass (main agent, live browser — workers cannot browse): watch the top clips
   and record ONLY what was actually seen on screen: opening frame, hook text (quoted,
   persistent or not), caption style (word-by-word vs phrase chunks, colours, position),
   cuts/zooms/b-roll, ending (abrupt payoff vs end card), tags/handles visible.
   Title-inferred edit details are HYPOTHESIS until watched. Never state a hook as proven
   from titles alone.
6. Output per campaign: analytics/research-YYYYMMDD-<slug>.md + a dossier in
   campaign-dossiers/<slug>.md. Verdict: WORTH SCALING / WORTH TESTING / FAST TEST ONLY /
   DEPRIORITIZE / SKIP, with the numbers and the single biggest risk.

## Stage 2 — Decision (main agent's call, by fixed criteria)

A campaign ships only if ALL of these hold:
- Median filtered clip clears min payout after the 10% fee.
- Budget headroom covers real volume (not a dying budget — a dying budget gets at most
  a fast test, e.g. Arena Club $155).
- Source is available and legal to cut (permitted source only; no reposted content,
  no outside footage where the brief forbids it).
- Brief-fit is verified (moment type fits the brief's topic rules; e.g. Jacob's "uneven
  arm" meme does not ship until its brief-fit is confirmed).
- Lane fit: the campaign's topic matches the assigned channel's lane. Joining a campaign
  is NOT routing it. A campaign fitting no lane stays unassigned until Bishal picks a
  channel, a new dedicated channel is created, or he orders a lane pivot (which restarts
  that channel's 30-Short clock). Never bend a lane to fit a campaign; an empty slot
  beats a muddy fit.

## Stage 3 — Assignment and caps (main agent sets, code enforces)

- Existing channels first, by lane (channel-campaign-map.json is the routing source of
  truth; edit the JSON, re-run render_map.py, never hand-edit the outputs).
- Caps live in upload-caps.json and are enforced by yt_upload.py's guard (exit 3 on
  block). Two caps bind at once: the DAILY cap (e.g. 6/day warmed channels, 3/day
  warmup) AND the 30-minute minimum spacing per channel (rolling ~24h is the real cap).
  --ignore-guard is main-agent-only and is NOT used in autonomous runs.
  Bishal's 2026-10-26 00:56 IST order: the main agent may RAISE daily caps per channel
  autonomously — stepped, logged, and still bounded by YouTube's own per-channel upload
  limit (seen once ~9-10/day/channel); warmup channels stay conservative until warmup ends.
- Joining: Bishal's 2026-10-26 00:56 IST order: the main agent may JOIN new Whop
  campaigns autonomously via the logged-in browser (join, verify the Joined badge,
  record the campaign ID in the map). Joining does NOT bypass lane fit — a joined
  campaign still routes only to a lane-matching channel, and stays unassigned otherwise.
- New channel (only when a lane needs one): main agent prepares lane, name, caps, and
  map entry; Bishal does the one-time channel creation + sign-in click; main agent then
  wires OAuth tokens, caps, and map routing. No production on the new channel until its
  tokens verify alive (18/18 check via workflow_doctor).
- Budget gate: yt_upload.py BUDGET_BLOCKs dead / not-accepting / $0 campaigns, and the
  local submit hook archives such triggers to submit-outbox/budget-blocked/. The budget
  checker (every 6h) refreshes budgets from live campaign pages.

## Stage 4 — Cutting (the clip itself)

1. Source → moments: pick distinct moments (moment_check.py against all prior batch
   manifests AND submitted ledger titles, same campaign — QUARANTINE blocks only that
   clip, never the batch; WARN = prior cut exists but was never submitted, shippable).
2. Best moment FIRST: the clip's single strongest moment itself sits inside the first
   3 seconds — not just hook text over a slower opening.
3. HARD LENGTH RULE: every clip runs only its campaign's minimum required length + ~1s
   (20s requirement → 21s clip). A brief-stated range takes its lower bound + 1
   (Manson 20–60s → 21s). A campaign with NO stated minimum uses the shortest proven
   winner length (Boxabl 11–17s) — never an invented minimum. Sole exception: if the
   idea cannot complete inside that length without a mid-sentence cut the brief forbids,
   extend just enough to finish the idea and flag it. Never pad for "safety".
4. Hook (see Stage 5) is burned in during the same single ffmpeg pass (one encode,
   crf 18 / NVENC final p5+cq18, no double-encodes, no quality loss).
5. Quality gate: main agent frame-reviews the FULL render before it ships. Frame review
   does not cover audio by ear — that limit is stated plainly every time. No video is
   delivered or shipped unreviewed.
6. Drive-first: finished videos go to Drive (master) → upload from Drive.
7. Requirements checklist (campaign-requirements-checklist.md) verified per campaign
   before a submission counts as done: bio links, tags/mentions/CTAs in caption AND
   description, pinned comments, community joins, cross-platform posts where required,
   pre-approvals, disclosure toggles (paid-partnership + AI label where required).
   A clip is NOT done when submitted — every requirement must be completed.

## Stage 5 — The hook (what "hook" means in this pipeline, twice over)

There are two hooks, and both are mandatory:
(a) THE MOMENT HOOK: the strongest moment opens the clip, mid-action, inside 3s
    (Stage 4 step 2). This is selection, not decoration.
(b) THE TEXT HOOK: burned-in text in the first 2s, in the campaign's VERIFIED winning
    style (from the Stage 1 watching pass — e.g. Boxabl winners: hook text PERSISTENT
    the whole clip, one keyword coloured; Manson winners: bold top hook that stays on
    screen, one keyword coloured, bold outlined captions throughout). The text hook
    carries the moment's promise in the creator's proven keyword language — mirror the
    creator's language exactly on audience-less channels, no experimental metadata there.
    Hook-first is the standing edit standard (edit-standard.md): strongest moment opens
    mid-action, burned-in hook in first 2s, punch-in zooms on hook + payoff where the
    verified style uses them (Manson winners used NO punch-ins — split-screen/b-roll
    instead; never copy a technique the watching pass did not see), a zoom/cut every
    3–5s where the style calls for it, end within ~1s after the payoff, title + first
    caption line carry the hook.

## Stage 6 — Spread upload and submission (through the day)

- Shape: PARALLEL PAIRS across channels — two channels can ship at the same time —
  but MAX 1 clip per channel per 30 minutes, always. Each pair is timed to slot-free
  times as daily/rolling caps age out (e.g. ClipArena slots free as yesterday's uploads
  pass 24h). Spread through the day; never stack a channel's whole day into one burst.
- Upload: yt_upload.py with the guard ON, --campaign set (no --campaign = exit 4,
  pre-upload), PACER blocks uploads while ≥2 clips sit inside open submit windows.
  Verify each upload via oEmbed AND compare the title against already-submitted titles
  before any submit — a worker's "uploaded" claim is never taken at face value, and
  duplicates go to submit-outbox/duplicates-archived/ and are never submitted.
  Never the same exact file or moment on two channels; paired channels get distinct edits.
- Submit: MAIN AGENT ONLY, inside Whop's server-enforced 30-minute window
  (upload → submit paired, never batched at day end). Method: paste URL → blur → tick
  checkbox → click Submit directly even if it looks disabled and the checks stay gray
  (the checks are a UI lie in the automated session — verified 2026-10-21); if refused
  with a publish-time error, wait ~3 min and retry once. Verify the Pending card on the
  submissions page, write the ledger entry under submissions-ledger.json `entries`
  (never top level), move the trigger to submit-outbox/submitted/. A clip counts as
  submitted ONLY when a Pending card has been verified on the submissions page.
- Why submits are main-agent-only: scheduled workers and hook workers have NO browser
  access (proven again 2026-10-26 00:01 run — uploads landed, submits could not).
  Scheduled shipping runs therefore upload + write triggers; the submit hooks wake the
  main agent (local trigger 60s fast path, queue watcher 5m guarantee layer at clip age
  ≥8m, CRITICAL ≥20m). Never let a timestamped upload report sit — the 20-minute SLA
  from upload applies. An aged-out clip is dead: recovery is ONLY a fresh re-post
  (new video_id) + submit inside the new window. Never re-attempt an aged-out URL.
- VM discipline: the GPU VM (openshorts-spot-worker) is OFF when no cutting work is
  queued — no "session active" exemption; a session means a connected human (who +
  VNC viewers + load), never a process list. Stop it the moment the last render finishes.
- End of day: dashboard feed (5m) + submission status sweep (10:42) + budget checker
  (6h) + workflow engineer (30m, safe repairs only, escalates the rest) keep the
  record true. Main agent reports shipped/submitted counts and any budget death or
  plan change; silence between reports means running, not stalled.

## Wiring already live (verified 2026-10-26 00:50 IST)

- Crons (all enabled): whop-campaign-scout 05:00, whop-production-planner 05:20,
  founder-codex-daily-clipping 05:30, cliphustle-daily-clipping 06:00,
  cliparena-daily-clipping 06:15, whop-submission-status-sweep 10:42,
  whop-earnings-watch 11:42, whop-requirements-check 11:42,
  whop-joined-campaign-budget-check every 6h, whop-dashboard-feed every 5m,
  whop-workflow-engineer every 30m, supoclip-pipeline-watchdog every 5m.
  supoclip-100-loop DISABLED (retired with the side chat).
- Hooks (enabled, deliver to main): whop-local-submit-trigger 60s,
  whop-submit-queue-watcher 5m, whop-quota-watcher 30m. Old whop-submit-trigger DISABLED.
- Code gates: yt_upload.py (caps + spacing + pacer + budget block), moment_check.py,
  campaign_budget_check.py, workflow_doctor.py, render_map.py.
- Still to wire per new campaign: dossier, map entry, caps entry, production-queue rows,
  and (only for a brand-new channel) Bishal's one-time sign-in click.

## Standing rules this workflow inherits

- Research before stating: never present numbers, limits, or SEO claims without a real
  source; if unresearched, label it a guess or don't say it.
- Titles/descriptions containing `$` go through a Python driver/file, never shell quotes.
- SupoClip cannot make small clips natively (min segment 15s, ideal 25–50s) — small
  durations come only from ffmpeg trim after SupoClip; it cannot burn a persistent hook
  or do campaign logic. GPU (NVENC) for all encodes; Whisper transcription stays CPU
  (CUDA edit failed and was reverted).
