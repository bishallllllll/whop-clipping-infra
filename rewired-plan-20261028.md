# Rewired Operating Plan — Whop YouTube Shorts Clipping (2026-10-28)

**Status: OPERATING PLAN, not a live-config change.** Nothing in this file edits
`channel-campaign-map.json`, `upload-caps.json`, `yt_upload.py`, or
`submissions-ledger.json`. Contradictions found are listed as DECISIONS NEEDED in
`reconciliation-decisions-needed-20261028.md` — they are NOT silently resolved here.
Original checklists were preserved first: `quality-gate.md.bak-20261028-rewire`,
`clip-cutter-checklist.md.bak-20261028-rewire`,
`warmup-protocol.md.bak-20261028-rewire`,
`metadata-templates-20261027.md.bak-20261028-rewire`.

**Evidence labels used throughout:** PROVEN = YouTube official source.
REPORTED = credible measurement / community measurement, not official.
LORE = unverified creator claim. GUESS = planning assumption, labelled as such.
Any number without a label in this plan is either copied from a file named in
the same line or is a working threshold this plan itself defines (labelled
WORKING THRESHOLD).

## 0. Goal — views, not submissions

- Account state (verified findings supplied for this rewire): 339 Whop submissions
  (301 Pending, 8 Approved, 30 Rejected), lifetime earnings $0.00.
- Oct 23 baseline: median 0 views, 262/294 clips at ≤10 views. Best recent ship:
  147 views. Payout unlocks at roughly 1,500–3,000 views per clip depending on
  campaign (see §7 for the per-campaign figures that are actually verified),
  then ~10 days validation + a $10 withdrawal minimum.
- **The break is distribution/views, not submission volume.** A clip that is
  uploaded and submitted but never seed-tested by YouTube earns nothing, and
  more such clips do not fix the break. From now on a clip counts only when it
  has been measured (Studio pull, §7), not when it has been submitted.
- Success metric, in order: (1) shown-in-feed > 0, (2) chose-to-view rate,
  (3) retention shape / % viewed, (4) engaged views, (5) unlock threshold
  reached. Headline views alone are the last thing to celebrate, never the first.

## 1. The distribution model, in plain language

1. **Every Short gets a small seed test** (PROVEN model: YouTube tests a video
   with a small, interest-matched audience first). Expansion happens only if
   that audience stays instead of swiping. Subscriber count does not grant
   the initial test — a channel with 0 subscribers and a channel with
   subscribers both start from the seed test.
2. **There is no official shadowban mechanism found.** Do not diagnose
   "shadowbanned" — diagnose with the order in §2. A channel can fail the seed
   test for boring, unclear, or mismatched reasons without any penalty state.
3. **Since March 2025 any play counts as a view** (PROVEN change). Headline
   views therefore overstate real attention. Track engaged views,
   shown-in-feed, viewed-vs-swiped, and % viewed — not headline views.
4. **Warm-up does not buy distribution.** Watch history shapes what the
   *viewer* sees, not what strangers see when your Short is tested (see §6).
   Warm-up is research and hygiene, not a lever you pull to get views.
5. **Consistency supplies data, it does not rank.** Posting regularly gives
   more seed tests to learn from; it is not a proven ranking boost by itself.

## 2. Diagnostic order — use it for every Short, in this order

Do not skip to retention or to "the channel is dead" before step 1.

1. **Shown-in-feed** (Studio only). 0 across 5+ clips on a channel → STOP that
   channel and investigate seed/technical (title/classification clarity,
   lane mismatch, processing/visibility state, duplicate/reused flags). See
   experiment stop rule in `experiment-7day-20261028.md`.
2. **Viewed-vs-swiped in the first 2 seconds** (Studio: chose-to-view).
   Low here = the first frame / first 1–3 seconds failed, not the middle.
   Working threshold for the experiment: <50% = fix the hook (WORKING
   THRESHOLD — YouTube publishes no official cutoff; do not quote 50% as
   YouTube's number).
3. **Retention shape** (Studio retention curve + API averageViewPercentage /
   averageViewDuration). A cliff mid-clip = a reset/payoff problem; a flat
   low line = the topic or the cut never earned attention.
4. **Topic ceiling.** If steps 1–3 are healthy but views plateau low, the
   topic itself may have a small audience. That is a lane/campaign decision,
   not a reason to re-cut the same clip harder.

**Timing (practice, not a YouTube rule):** first diagnosis at 48–72h, re-check
at day 7. Do NOT judge a Short finally at 48h. Search-matched clips may be
left ~30 days before a final call (practice, not a rule). Analytics API data
lags ~48h; Studio is the source for shown-in-feed / chose-to-view.

## 3. Lane + original-value rules

### 3.1 Lane purity — one topic per Short, one lane per channel
- Every clip must match its channel's lane in the map. No off-lane filler to
  hit a cap. A cap of 3/day is a ceiling, never a quota.
- Paired/overflow channels get distinct edits of distinct moments. The same
  exact file on two channels remains FORBIDDEN. The same *moment* re-cut for
  a second channel is allowed only where the campaign dossier allows it and
  the duplicate gates (§5) clear it — Bobby's strictest reading (no shipped
  moment cut again, in any edit) overrides this until its clarification lands.
- Staged stock that contradicts the current lane map (ClipArena Boxabl trio,
  BILF on two channels, gated campaigns holding cap-3 assignments) is NOT
  shippable on the strength of this plan. See the reconciliation file.

### 3.2 The October 2026 original-content update — what counts
- **What changed (PROVEN announcement, Oct 2026):** YouTube announced Shorts
  will further prioritise ORIGINAL content and reduce reach of channels
  mainly aggregating / re-uploading clips without significant changes.
- **What does NOT count as original value:** voice-over merely describing
  on-screen action, minor edits, and template bulk changes. A caption layer
  + zoom pass over someone else's clip, however clean, is in this bucket.
- **What DOES count:** commentary / analysis, unique editing, storytelling.
  In practice for this operation a clip must add at least one of: a genuine
  editorial angle (a claim, a question, a reading of the moment — stated in
  the hook and carried through the cut, not pasted on as text), a story
  structure (setup → turn → payoff, not just a trimmed segment), or a
  transformative edit that changes what the viewer understands (re-ordered
  beats, contrast, a payoff the source segment did not itself deliver).
- **Authorized Whop clipping is NOT assumed exempt.** Sources found for this
  rewire do NOT clarify whether creator permission exempts a clip from the
  original-content deprioritisation. Permission answers the copyright
  question; it does not answer the distribution question. Every clip must
  therefore pass the original-value test on its own merits, permission or not.
- **Do NOT delete + repost identical clips** to chase a second seed test
  (spam risk). A failed clip gets a genuinely different cut or it stays dead.

### 3.3 Sourcing rule
- Moments are WATCHED, not just title/transcript-picked, before cutting.
  Title/transcript-only sourcing is how back-turned, half-cropped, and
  wrong-moment clips shipped. The cutter watches the segment; the independent
  QC reviewer watches the finished clip (see `qc-spec-20261028.md`).
- Boxabl is the exception that proves the rule: only the 14 pre-approved
  URLs in `cliphustle/source/boxabl-official/urls.txt` (21 lines including
  headers/comments; 14 video URLs), celebrity hook only, first 2–3s.
- Cutter STOP rule (now enforced by the specs, not just stated): missing or
  ambiguous dossier = STOP. Do not guess rules from map notes. Dossier gaps
  are listed in §8 and in the reconciliation file.

## 4. Per-clip spec (summary — full specs are the companion files)

- **First frame / first 1–3s:** the strongest moment opens mid-action AND a
  face is visible facing camera where the moment is a person speaking.
  See `hook-first-frame-spec-20261028.md` — a documented face failure
  (back-turned, half-cropped, helmet-top-cropped at t=0/1/2) is a FAIL, never
  a PASS-with-warts. Hook text (3–5 words) is burned in the first 2s and
  inside the safe zone; text alone never passes a clip whose face fails.
- **Hook:** one claim / curiosity gap, unique across the batch, stated in the
  first frame and carried by the cut — not a generic label.
- **Length:** campaign minimum + ~1s, ending ~1s after the payoff — UNLESS
  the brief forbids a mid-sentence cut or the sermon-thought rule applies
  (Bryan Wave 3 ships as-cut: a sermon thought completes, never cut
  mid-sentence to hit a length target). No trailing dead air, no outro
  unless a mandated end-card/CTA replaces the clean ending. Bobby floor:
  ≥15s (brief, verified in its dossier). Mr. Pa: no stated minimum — target
  the shortest proven winner (~11s single-moment cuts; see its dossier),
  never pad, never invent a minimum. Bryan minimum: UNVERIFIED — do not
  copy Bobby's 15s onto Bryan.
- **Loop / payoff:** one clear payoff moment; the clip ends ~1s after it.
  A loop ending (last frame flowing back to the first) is used only where
  it does not fake the payoff or cut a thought short. If the moment has no
  payoff, it is not a clip — bin it, do not ship it hoping the seed test
  forgives it.
- **Captions:** bold, legible, keyword-coloured one-word-at-a-time where the
  factory supports it; word-boundary regex for text fixes (bare lookup
  misses tokens with trailing punctuation, e.g. "boxable."). Never burn a
  caption layer over pre-burned source captions (double-caption defect).
- **Audio:** source audio is the base; a music bed ONLY where the brief
  allows it, license-safe, ducked under speech, never a ripped chart track.
  Source-audio-only briefs get no bed. Final audio is checked BY EAR by the
  independent QC reviewer, not by waveform or transcript alone.
- **Metadata:** per clip, not per batch — see `metadata-spec-20261028.md`.
  Title keyword-front, ≤60 chars. Description keyword-first + required
  CTA/hashtags including #Shorts. Tags per clip (8–12 where the playbook
  applies), mirroring that clip's moment/creator language — never a copied
  batch set. Post-upload tags/description read-back is mandatory.
- **Heavy editing + music (Bishal, 2026-10-27):** heavy editing is the
  standard; background music goes in wherever the brief does not ban it.

## 5. Duplicate + choke-point gates (what must be wired before upload)

These gates exist as scripts but are NOT wired into `yt_upload.py`. Until
they are wired in code (a code change needing Bishal's approval — NOT made
by this rewire), they are mandatory manual steps, and skipping one is a
ship-blocker:

1. `moment_check.py` on the batch manifest (titles + start/duration vs all
   prior manifests AND submitted ledger titles, same campaign). QUARANTINE
   blocks only that clip, never the batch.
2. `transcript_twin_gate.py` (>65% token/trigram = BLOCK, exit 2).
3. DROPPED / HOLD records consulted — the Kyle twin shipped past a CLEAR
   moment_check because titles differed and a DROPPED.md written 21 minutes
   earlier was never consulted. Title-difference is not clearance.
4. Ledger lookup under the `entries` key (308 entries; a bare
   `ledger.get(video_id)` false-reports "no entry"). 83/308 ledger entries
   lack titles — a title check alone cannot clear a clip; moment + transcript
   checks are required, not optional.
5. Upload choke point (caps / budget / pacer) stays, but it is silent on
   views-costing defects. It must never be treated as a quality pass.
   `--ignore-guard` remains a bypass that must not be used to ship a clip
   that failed any gate above.

## 6. Warm-up, redefined

Warm-up = niche research + account hygiene + repeat sessions. It is NOT a
distribution lever, NOT a one-and-done gate, and NOT a promise.

- **Per-account reality:** watch history is per GOOGLE ACCOUNT, not per
  channel. Jade Henry owns 8 channels; bishalsarkar443 owns the rest. A
  "per-channel warm-up log" overstates signal — log the account, and do not
  count 8 sessions on one account as 8 channels' worth of distinct history.
- **Dose (v2, full spec in `warmup-spec-v2-20261028.md`):** repeat sessions
  over days, autoplay OFF, originals not reposts, different titles per
  channel, no spillover counting. Round 1 (one thin 12–29 min session per
  channel, 4–6 videos, 0 comments, autoplay spillover in ≥7 sessions, a
  SeerSays session that repeated SeedThoughts titles, a LedgerLens session
  that warmed trading instead of Jacob) does not count as "warmed" — it
  counts as round 1 of an ongoing routine. Round 2 does not exist yet; it
  must be scheduled, not assumed.
- **What warm-up explicitly does NOT promise:** views, seed audience,
  monetisation, or protection from suppression. Any such claim is LORE.
- Warm-up NEVER delays a Whop submit, NEVER justifies off-lane filler, and
  NEVER changes a cap.

## 7. Cadence — reconciling submit-pacing with throughput (honest arithmetic)

- **The caps say 45/day** (15 clipping channels × 3/day). **The submit
  bottleneck says far less.** Submits are main-agent-only, inside a
  server-enforced 30-minute post-to-submit window, with a 20-minute SLA
  from upload report to submit. Oct 28 shipped 0.
- **Arithmetic, stated plainly:** 45 uploads/day through one serial submitter
  at a 20-minute SLA is arithmetically unachievable in a day — 45 × 20 min
  alone is 15 hours of pure submit work before any upload, review, or
  failure handling, and the 30-minute window forbids banking uploads ahead
  of submits. Do not plan to 45. Do not upload ahead of submits.
- **Working planning figure (GUESS — replace with a measured rate after day
  1):** plan 6–10 completed submits/day while submits stay single-threaded.
  That figure is a planning assumption, not a measured rate and not a
  promise. Day 1's job includes measuring the real submits/hour and
  re-planning from it.
- **Concrete cadence under this constraint:**
  1. **Priority order, every day:** SeerSays (faith lane, only relative
     healthy channel) first, then Founder Codex, then TrendSnip, then Blind
     Box Hunt (Mr. Pa), then the remaining live lanes. Frozen/gated
     channels (ClipCrave, RipVault, ForgeGUI, Bucket Golf, It's Personal,
     Gym Molly) ship nothing until their decisions land — they do not
     consume submit slots.
  2. **One upload → one submit → next upload, per channel.** Never upload
     clip N+1 on a channel while clip N is unsubmitted. Other channels do
     not jump the queue while a priority channel has a ready, gated clip
     waiting for a submit slot.
  3. **Ready queue, not upload queue.** Cut and QC clips sit READY (not
     uploaded) until a submit slot is free. An uploaded-but-unsubmitted
     clip is a defect, not progress — its 30-minute window is burning.
  4. **Rolling-24h caps add lumpiness — smooth them by staggering:** do not
     burst 3 uploads on a channel in an hour and then idle it for a day.
     Spread a channel's 3 across the submit day; if the submit day ends
     with slots unused, the next day's priority order restarts from
     SeerSays — unused cap does not roll over as an entitlement to burst.
  5. **Submit-pacing does NOT hurt YouTube distribution** (no evidence it
     does — do not claim it does). It hurts throughput only. The fix for
     throughput is a submit-capacity decision (Bishal's call, §8), not
     abandoning pacing and letting clips age out of the window.
- **What would change the arithmetic:** a second authorised submitter, or
  a verified parallel-submit workflow, or a decision to ship fewer channels
  per day at full depth. All three are Bishal decisions, listed in §8 —
  this plan does not assume any of them.

## 8. Measurement + experiment loop

- **Routine:** see `measurement-routine-20261028.md`. Owner: main agent
  (only role with Studio browser access). Cutter never self-reports views.
  First read 48–72h, re-check day 7, search-matched leave ~30 days.
- **Where data lands:** `analytics/performance.csv` — ONLY real pulls.
  Empty stays empty, never zero. The current file has 308 rows with
  views/impressions/retention/Whop-views ALL EMPTY (unmeasured, not zero);
  that emptiness is honest and must not be "fixed" by filling zeros.
  Studio fields (shown-in-feed, chose-to-view, retention shape, engaged
  views) are Studio-only — the Analytics API rejects the impressions
  metric and exposes no shown-in-feed/chose-to-view, so API pulls can never
  substitute for the Studio pull.
- **Experiment loop:** see `experiment-7day-20261028.md`. One variable at
  a time, hook/first-frame first. Inconclusive data extends the sample; it
  does not authorise changing a second variable mid-experiment.
- **Per-clip unlock tracker:** for each shipped clip, record campaign
  unlock threshold vs measured views (Studio/API, never headline-only):
  Bobby 3,000 gross (~3,333 after Whop's 10% fee — dossier); Mr. Pa 1,500
  (dossier: $1.35 min at $0.90/1K); Boxabl Official 2,222 (urls.txt header:
  $1 min at $0.50/1K). Bryan unlock: UNVERIFIED — do not state a number
  until its dossier is closed. Every other campaign's unlock: TBD until
  its dossier states rate + minimum from the brief.

## 9. First shippable batch — PROPOSED ONLY (not cut, not uploaded, not submitted)

See §10 of the delivery report and the full proposal in
`experiment-7day-20261028.md` §5. In brief: **SeerSays, Bobby Chandler x
Oceans.com, fresh moments from the single allowed source
https://www.youtube.com/watch?v=KKJZyEZDQHQ, cut to the §4 spec.**
Prerequisites that must clear FIRST (none waived by this plan): (a) SeerSays
Oceans.com bio link re-verified in Studio before submit; (b) Bobby
"no reposted content" clarification — strictest reading applies until it
lands, so only moments never shipped in any edit qualify; (c) fresh budget /
accept-state check (map: $263.74, thin, asof 2026-10-27 — one checker cycle
from dead); (d) moment TBD pending watched source review — NO timestamps
are invented here, because no verified unused Bobby moment was found in
the files read for this rewire (29 Bobby ledger rows, many title-less);
(e) moment_check + transcript twin gate + DROPPED/HOLD consultation, and
independent QC with a frame-review log. Bryan is second in the lane, NOT
in batch 1, because its minimum length and CTA wording are UNVERIFIED in
its own dossier — closing those is a prerequisite, not a footnote.

## 10. What this plan deliberately does NOT do

- Does not edit live configs, the ledger, or `yt_upload.py` (proposals only,
  in `-proposed` / reconciliation files).
- Does not delete anything, upload, submit, join a campaign, rename a
  channel, start/stop the VM, message side chats, or edit MEMORY.md or
  goals files.
- Does not claim YouTube tags are publicly visible via API (they are not —
  tags are read back via the authenticated API / Studio, never from a
  public page).
- Does not claim submit-pacing hurts distribution, warm-up buys views, or
  Whop permission exempts a clip from the original-content update. All
  three claims lack evidence and are rejected above.
