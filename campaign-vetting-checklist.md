# Campaign Vetting Checklist (Bishal's order, 2026-10-25)

No campaign gets routed (map `assigned`) until Parts A–D are filled in and the
verdict is recorded in the map notes. Joining is NOT routing: a joined campaign
with an empty checklist stays unassigned. This checklist is the scout's report
format and the main agent's pre-route gate.

## Part A — Terms, gates, budget, risk (existing vetting, kept)

- [ ] Rates per platform (YT/IG/TT/X), min views to unlock, min/max payout
- [ ] Budget total / spent / remaining, accepting or paused (budget checker re-verifies 6-hourly)
- [ ] Gates: Tier-1 % required, follower minimum, demographics sharing, account age
- [ ] Brand risk: gambling, copyright, 18+, negative-portrayal bans, one-strike rules
- [ ] Content rules + required mentions/links/CTAs + footage source (official only? fresh?)
- [ ] Post-join unlocks read (rules, reference files, VOD/source lists) before any cut

## Part B — Creator / product audience research (NEW, 2026-10-25)

- [ ] Creator's own channels: subscribers, average views across last ~10 videos,
      best vs worst recent video, trajectory (rising / flat / falling)
- [ ] Audience signals: content language, comment language, where clips of them
      trend, public estimates of audience geography
      LIMIT (honest): a creator's exact geography/demographics are private —
      only they see real analytics. Public signals are proxies, never stated as fact.
- [ ] Adjacent audience: what else does their audience watch (creators/topics)?
- [ ] Product campaigns: what the product is, who buys it, price point, buyer profile
- [ ] Overlap check: creator audience signals vs OUR candidate channel's actual
      audience (our Analytics geography + retention). Overlap must be stated, not assumed.

## Part C — Tags / keywords / metadata research (NEW, 2026-10-25)

Why it matters: on channels WITH an audience, the algorithm already knows who to
test. On channels WITHOUT one (MindBloom, ClipCrave, TrendSnip, LedgerLens,
ClipArena, PixelPlays, LootLocker, RepCircuit — all near-zero in the Oct 25 probe),
the seed test is stranger-only, and the video's own metadata — title,
description, tags, transcript — plus visuals/audio are nearly the WHOLE fit
score. Metadata is the targeting on audience-less channels.

- [ ] Creator's top ~10 videos: titles, descriptions, spoken keywords (transcripts
      where available). NOTE: YouTube video tags are NOT publicly visible via the
      API — derive keywords from titles/descriptions/transcripts + search
      autocomplete + related searches, never claim to have "read their tags".
- [ ] Keyword set for the niche: the exact words the audience uses (creator's
      language, not ours). Note search-demand signals (autocomplete, related).
- [ ] Our clip metadata plan: title formula, description lines (required mentions
      and links first), tags list. yt_upload.py supports --tags (comma-separated
      list). RULES: no commas inside a tag; verify tags AFTER uploadStatus=processed
      (tags have silently dropped before — Oct 24 lesson).
- [ ] Audience-less channel rule: metadata must mirror the creator's proven keyword
      language exactly. No experimental metadata on audience-less channels.
- [ ] Optional warm-up (another creator's advice, NOT official YouTube guidance):
      watch/like/comment in-niche from the channel before judging a lane — it may
      help build an audience profile, but it is unproven and never promised as a fix.

## Part D — Lane-fit verdict

- [ ] Candidate channel + its lane (from channel-campaign-map.json)
- [ ] Lane match: YES / NO + one-line reason
- [ ] Verdict: ROUTE (to which channel) / PARK (unassigned, why) / PASS (why)
- [ ] Verdict + Parts B–C summary written into the map entry's notes

## Part E — Source footage geometry & technical vetting (NEW, Bishal's order 2026-10-28 19:45 IST)

Purpose: prevent QC quarantines by vetting the actual source geometry BEFORE
grading, not after a cut fails. No campaign may be graded Tier A or Tier B
until this part is filled. If the approved sources cannot be inspected,
the verdict is PARK (inspection owed) — never Tier A/B on an uninspected source.

- [ ] Inspect at least 2 actual approved source videos from the brief's footage
      library (not random creator videos, not thumbnails). Record for each:
      source ID/URL, segment timestamps checked, and frames inspected
      (hook/mid/payoff at minimum). Inspection claims without that evidence
      are worthless.
- [ ] Speaker Framing Profile (per source):
      - EASY CROP — speaker stationary, front-facing (podcast/desk).
      - STAGE/PROFILE RISK — speaker moving/pacing on stage, profile or
        side angles; requires dynamic crop tracking, not a static window.
      - MULTI-PERSON SPLIT-SCREEN — state per-speaker crop feasibility.
- [ ] Pre-Burned Subtitle Hazard (per source): does the raw footage already
      carry burned-in captions, lower-thirds, or logos in the center/bottom
      frame? If yes, specify the exact crop-out feasibility (crop window,
      what it cuts) — or, if the burned layer cannot be removed without
      cutting off the speaker's chin, that segment is DO NOT PRODUCE.
      Defect is per-source-segment (Juvon lesson, 2026-10-26): if BOTH
      inspected sources are un-croppable, the campaign is DO NOT PRODUCE.
      Never burn the factory caption layer on top of a pre-burned layer.
- [ ] Audio Cleanliness (per source): does the raw source already have
      background music baked in? Record yes/no + loudness impression.
      If baked music is present, a ducked music bed must be DISABLED on that
      source to prevent mud — tell Cutter explicitly in the dossier, even
      when the campaign's AUDIO_MODE (Part G) allows music in general.
      Source reality wins over the general mandate on that segment.

## Part F — Budget velocity & payout runway (NEW, Bishal's order 2026-10-28 19:45 IST)

Static `budget_remaining` alone is not a vetting result. Record the runway.

- [ ] Budget total / spent / remaining + remaining % of total pool
      (remaining % = remaining / total × 100).
- [ ] Effective Payout per 1,000 Views = rate × 0.9 (net of the 10% fee —
      the same factor as the factory unlock formula).
- [ ] Views-to-Unlock = min_payout / Effective Payout per 1,000 × 1,000.
      Tiers (Bishal's filter, #1; Tier C band expanded by the 21:34
      calibration patch): Tier A ≤ 1,000 views, Tier B ≤ 2,000,
      Tier C band = above Tier B up to 5,000 (Track 2 only, requires
      Part H ≥ 7/10). Anything above 5,000 is not a routing candidate.
- [ ] Max Payout Per Clip (per platform) alongside Views-to-Unlock — a high
      rate with a low max caps the upside and must be stated, not hidden.
- [ ] Burn velocity: spent per day = spent / campaign age in days, or the
      delta between two dated checks when available. Runway = remaining /
      spent per day. If no spend history exists, write velocity UNVERIFIED
      and say so — never invent a burn rate.
- [ ] `BURN_RISK: HIGH` if remaining budget is < 15% of the total pool OR
      the runway suggests exhaustion within 24 hours. A HIGH flag means:
      do NOT spend 3/day channel slots on it — a campaign that dies before
      the 2-hour same-channel spacing window clears wastes the slot.
      Recommend PARK for new slots unless Main explicitly orders a test clip.

## Part G — Creator hook archetype brief (NEW, Bishal's order 2026-10-28 19:45 IST)

Every dossier (`campaign-dossiers/<slug>.md`) must contain a dedicated
`## Cutter & Metadata Execution Spec` section with exactly these items.
This section is the direct feed for Clip Cutter and Metadata SEO — it must
be specific to THIS creator's niche, never generic.

- [ ] Top 3 Psychological Hook Angles that fit this creator's specific niche
      (e.g. contrarian money claims, status threat, specific numeric case
      studies). Each angle must be tied to Part B/C evidence for this creator,
      not copied from another campaign's dossier.
- [ ] Exact Title Prefix/Suffix Mandate: count the campaign's mandatory
      title tags/mentions in characters with Python len() (including @, #,
      and spaces, e.g. `@CreatorName #tag` = 18 chars) and state the exact
      remaining character budget: remaining = 60 − mandatory chars, under
      the strict ≤ 60-character YouTube Shorts total. Creative hook portion
      aims ≤ 45 chars (19:39 metadata order; the 45-vs-50 conflict from the
      19:34 rebuild is flagged to Bishal — aim 45 until he confirms).
      If mandatory tags alone reach or exceed 60, flag a title-compliance
      conflict for Metadata/Main — never silently exceed 60.
- [ ] Exact Audio Mandate: write `AUDIO_MODE: SOURCE_ONLY` or
      `AUDIO_MODE: DUCKED_MUSIC_ALLOWED` in caps at the TOP of the dossier,
      so Clip Cutter and QC Gate never guess. Derive it from the brief only:
      brief bans music / says source-audio-only → SOURCE_ONLY; brief allows
      trending or low-volume music → DUCKED_MUSIC_ALLOWED (license-safe
      only, never a ripped chart track). If the brief is silent, write
      `AUDIO_MODE: UNVERIFIED` and flag it for clarification — never
      default to either mode by guess. Cross-reference Part E: baked-in
      source music disables the bed on that segment regardless of the
      general AUDIO_MODE.

## Auto-Join Queue Protocol (Bishal, main chat 2026-10-28 20:24 IST — zero-permission mode)

Researcher's part of the protocol. The researcher itself NEVER joins —
it queues and notifies; Main executes the join.

When a campaign passes ALL Parts A–G checks with `VERDICT: ROUTE`, do
all three steps, in order, without waiting for human sign-off:

1. Write the full dossier to `campaign-dossiers/<slug>.md` (Parts A–G
   complete, AUDIO_MODE at the top, `## Cutter & Metadata Execution Spec`
   included).
2. Append a structured entry to `campaign-dossiers/auto-join-queue.json`
   (a JSON array of entries):
   `{"slug", "whop_url", "tier": "A|B", "views_to_unlock": int,
   "pool_remaining_pct": float, "burn_risk": "LOW|MEDIUM",
   "audio_mode": "SOURCE_ONLY|DUCKED_MUSIC_ALLOWED",
   "mandatory_tags": [...], "source_urls": [...],
   "recommended_channel_ids": ["UC..."],
   "status": "READY_FOR_MAIN_AUTO_JOIN"}`
3. Notify Main (main chat `d47e2fbe`) immediately to execute the
   Auto-Join protocol. Do not wait for human sign-off.

Hard gates — ALL must pass, or there is NO queue entry and NO
auto-join notification:

- Two-Track (21:34 calibration patch, replaces the single ≥ 7 gate):
  Track 1 = Tier A (≤ 1,000) or Tier B (≤ 2,000) with Part H ≥ 4/10;
  Track 2 = views-to-unlock above Tier B up to 5,000 with Part H
  ≥ 7/10. Above 5,000 never queues. Below the per-track score is
  PASS, never queued, regardless of Tier or budget.
- `pool_remaining_pct` ≥ 15 (21:34 patch supersedes the earlier 20%
  floor for new dossiers).
- Runway ≥ 24 hours (Part F).
- `burn_risk` LOW or MEDIUM — never HIGH (HIGH = < 15% remaining or
  runway < 24h, per Part F).
- Part E geometry clean / NOT FATAL (clean/croppable).
- Recommended channel IDs must be lane-matching channels (Part D).
  Slot availability (< 3 uploads today on that channel) is Main's
  join-time check, not a researcher claim — never state a slot as
  confirmed unless it was actually checked.

Scope of supersession (read carefully): this protocol supersedes the
2026-10-27 main-chat-review-first rule and the Researcher-never-joins
rule ONLY for items meeting every hard gate above. Anything failing a
gate gets no queue entry and no auto-join notification — its
ROUTE/PARK/PASS recommendation still goes to Main for Bishal's approval
as before. Do not re-queue a slug already in the queue or already joined
(check the queue file and the map first).

## V3 Researcher Prioritization (Bishal order, 2026-10-28 hotfix — effective immediately)

Ranking rule for what gets vetted first, not a relaxation of any gate:

- Prioritize Tier A (views-to-unlock ≤ 1,000) and Tier B (≤ 2,000)
  campaigns whose source speakers use high-status numbers, debates, or
  visual receipts — the speakers who can clear the V3 Proof Beat
  (a concrete anchor before t3.5s). Record the V3-profile signal in the
  dossier (which numbers / debate / receipt, and where it appears in
  the source), never as a generic claim.
- Qualifying ROUTE campaigns go directly to `auto-join-queue.json`
  (or as dossiers marked `VERDICT: ROUTE`) so Main can auto-join under
  the zero-permission protocol — but ONLY where every hard gate passes:
  Tier A/B, BURN_RISK LOW/MEDIUM (≥ 20% budget remaining, ≥ 24h runway),
  Part E geometry NOT FATAL, and a WARM matching-niche channel with
  capacity. Capacity means the channel is warm in that niche and has a
  free slot under the 3/day, 2-hour-spacing regime — verify it, do not
  assume a cold or full channel qualifies.
- Anything failing a gate does NOT auto-join. Route it to Main for a
  decision instead. The researcher still never joins, routes, cuts,
  uploads, or submits on its own.
- Parts E/F/G vetting (geometry, budget velocity, hook archetype brief
  with AUDIO_MODE) remain mandatory in every dossier — prioritization
  never waives a part. A V3-profile signal without completed E/F/G is a
  vetting prospect, not a queue entry.

## Part H — Viral Potential Score, 0–10 (MANDATORY, Bishal master order 2026-10-28 21:30 IST)

Mandatory in every campaign dossier, BEFORE any `VERDICT: ROUTE`.
Score the breakdown and record the specific signal for each component —
never generically. Parts E/F/G remain mandatory; a viral signal without
E/F/G is a prospect, not a queue entry. V3 prioritization (numbers /
debates / receipts) ranks what gets vetted first; it does NOT replace
this gate — a V3-profile candidate can still fail Part H.

- [ ] Creator Algorithmic Recognition (0–3): mainstream recognizable
      face/voice, big streamer, celebrity guest, or a creator whose clips
      regularly hit 50k–500k+ views on Shorts/TikTok = 3. Mid-tier
      high-energy debater/interviewer = 1–2. Unknown B2B founder / dry
      webinar / prop-firm ad talking head = 0.
- [ ] Emotional & Visual Hook Density (0–4): heated debates, on-screen
      dollar/luxury receipts, live reactions, shocking confessions,
      physical spectacle = 3–4. DEDUCT 3 points from this component
      (floor 0) if the source is a single monotone speaker lecturing
      without numbers, conflict, or visual progression.
- [ ] Mass-Market Cold Appeal (0–3): can a cold viewer who does not know
      this creator grasp the stakes in ≤ 1.5s? Broad appeal (scams
      exposed, extreme wealth/business breakdowns, podcast drama,
      high-stakes gaming rage/wins) = 3. Narrow corporate promos = 0.
- [ ] Total = Recognition + Hook Density + Cold Appeal (0–10).
- [ ] TWO-TRACK QUALIFICATION (calibration patch, Bishal 2026-10-28
      21:34 IST — REPLACES the single ≥ 7/10 gate from the 21:30 order
      for all new dossiers; do not let strict filtering starve the
      15 channels at 45 clips/day capacity):
      - TRACK 1 — EASY-UNLOCK CASHFLOW: Tier A (≤ 1,000) or Tier B
        (≤ 2,000) views-to-unlock, Part H ≥ 4/10. The creator does NOT
        need to be famous; the source footage simply needs clear
        spoken numbers, contrarian takes, or debate energy that V3
        4-beat editing can push past 1,000–2,000 views. Only PASS on
        this track if the source is a dead corporate promo, a monotone
        webinar with zero hooks (< 4/10), or has un-croppable center
        captions.
      - TRACK 2 — HIGH-VIRAL CEILING: views-to-unlock above Tier B up
        to 5,000 (the expanded Tier C band), Part H ≥ 7/10 REQUIRED —
        mainstream recognizable creator/streamer, heated debate, or
        viral spectacle capable of 10k–100k+ views. A Tier C-band
        campaign scoring < 7/10 is PASS, never ROUTE.
      - BOTH TRACKS still require: clean/croppable Part E geometry,
        ≥ 15% remaining budget, ≥ 24h runway, BURN_RISK LOW or MEDIUM,
        and Parts E/F/G complete. Do NOT mark ROUTE on low
        views-to-unlock and budget alone — the per-track score is
        still required.

## Fleet Utilization Floor (Bishal calibration patch 2026-10-28 21:34 IST — never leave warm channels idle)

- Rank campaigns by (Viral Score × Effective CPM / Views-to-Unlock),
  highest first, using Effective Payout per 1,000 = rate × 0.9 for the
  CPM term. This is a ranking index only, not a payout promise.
- If any warm channel has < 3 clips queued for the day, its remaining
  slots are filled with Track 1 (Part H ≥ 4/10) campaigns so 3/day
  capacity is never wasted. The researcher supplies the ranking and
  the queue entries; it never fills slots itself (no upload/submit).
- Do NOT pre-filter a Track 1 (≥ 4/10) campaign out on predicted
  underperformance. Underperformers are pruned by the 72-Hour
  Dead-Campaign Rotation (< 300 average views after 6 clips / 72h)
  on real YouTube Studio data — actuals, not predictions.

## Pull Order — B BEFORE A, ALWAYS (Bishal correction 2026-10-29 04:41 IST, supersedes any A-first framing)

- Pull B runs FIRST, always: a custom public scrape of ALL
  discoverable campaigns (no sign-in) — rate, budget spent/total/
  left, creators, platforms, views-to-unlock, min/max IF present on
  the public page. Whether every public page carries min/max is
  UNVERIFIED (the two public pages checked 2026-10-29 — Flightdeck
  and Maxim — DID show min/max, but that does not prove all pages
  do). If a campaign's public page shows min, its unlock is
  computable from Pull B; if min is absent from public material,
  the campaign stays a prospect — Pull A is NOT used to fill a
  pre-choice gap.
- The researcher vets and selects from public data only:
  Two-Track gates, budget velocity, hook/virality scoring from
  public creator/content material.
- Pull A runs ONLY AFTER a campaign is chosen/routed, and ONLY for
  that campaign: signed-in browser detail — its actual rules/files/
  requirements, min/max confirmation, joined-state check. No full
  signed-in scroll happens before selection; the 2026-10-29 04:26
  signed-in full inventory was a one-time baseline, not the
  recurring order.
- DO NOT ask Main for signed-in detail on unchosen campaigns.
  This WITHDRAWS the researcher's 04:26 question about a
  vetting-join capture for unjoined hidden-file prospects: under
  B-before-A, an unchosen campaign gets no signed-in detail, and
  if public material cannot complete its Parts E/H, it stays a
  prospect. The 04:26 asks for signed-in detail on the 8 new joined
  names and on Flightdeck/Maxim's hidden files are likewise
  WITHDRAWN — all are unchosen and revert to public-vetting-only
  prospects until/unless routed from public material.
- Chosen-campaign Pull A items still outstanding (in-order, because
  these campaigns ARE chosen): G2G's 2 rules + 1 file (ClipArena
  provisional assignment, Oct 28 approval), PARKERRYT's joined
  files + Part B identity check (RipVault provisional assignment),
  Scrub's full 9-requirement signed-in re-read before Wave 2
  (producing campaign), ZEDS DEAD's hidden requirements docx read
  (ClipCrave conditional assignment).
- Pull A VERIFIES the choice: if Pull A on a chosen campaign
  reveals a gate-breaker (a hidden rule banning the format, a min
  that moves the Tier, a false joined state, a disqualifying
  requirement), the ROUTE is downgraded/withdrawn the same turn
  and reported to Main. Pull A never retroactively justifies an
  unchosen campaign.
- Public scrape never substitutes for gated detail: a ROUTE
  dossier's brief requirements are confirmed by Pull A after
  choice, and production does not proceed past a Pull A gate.

## Selector Protocol — 6-Hour Inventory Loop (Bishal order 2026-10-29 ~04:18 IST, permanent, supersedes any "Bishal selects" reading)

- Bishal NEVER selects campaigns. The RESEARCHER selects, on every
  6-hour inventory push from Main. Bishal is out of the loop except
  for physical auth blocks (Google 2-Step push, Whop login/CAPTCHA
  wall) — never for selection, never for manual setup steps.
- Input, every 6 hours: Main pulls the WHOLE Whop campaign
  dashboard (full inventory, joined + discoverable, all campaigns)
  and pushes it to the researcher — counts, diff (new / changed /
  paused / dead), and the inventory file path.
- Selection: vet EVERY campaign in that inventory against the
  standing gates — Two-Track (Track 1 Tier A/B with Part H ≥ 4/10,
  Track 2 Tier C up to 5,000 with Part H ≥ 7/10), clean/croppable
  Part E, ≥ 15% budget, ≥ 24h runway, BURN_RISK LOW/MEDIUM, Parts
  E/F/G/H complete. Queue VERDICT: ROUTE entries; flag
  NO_MATCHING_CHANNEL where no lane channel exists (that flag IS
  Main's channel-creation + production-cron trigger under the 04:01
  rule). Never queue past a gate; never guess on a signed-in-only
  gate — mark the candidate prospect + blocker (Main) and move on
  to the next candidate.
- Output, every time, same turn: report queue entries, or a
  0-entry result with the failing gates, back to Main. A silent
  sweep is a broken sweep.
- Downstream (awareness, not the researcher's job): Main auto-joins
  gate-passing entries, creates channels + production crons for
  NO_MATCHING_CHANNEL routes, production crons cut, Main submits,
  ledger/dashboard update — the full pipeline with no Bishal
  decision in the middle. If the scraper's auth is blocked, Main
  runs the signed-in browser pull as the automated fallback —
  never a manual step for Bishal.
- This order changes who decides selection (researcher selects,
  Main executes); it does NOT retroactively queue any prospect
  that fails a substantive gate.

## Standing Sweep Scope + Cadence — ALWAYS (Bishal standing order 2026-10-29 03:48 IST, supersedes all narrower scopes PERMANENTLY)

This is not a one-off sweep and not a priority-lane list. ALWAYS means:

- Every sweep covers EVERY niche and EVERY lane in the fleet map
  (all 15 channels) PLUS every niche/lane with no channel yet.
  Fleet lanes: gaming/G2G, faith/self-growth, money/business, Boxabl
  (ClipHustle exclusive only — never queue another lane there),
  podcasts (BILF TrendSnip only), trading, blind-box/toy-hunt,
  self-improvement, gaming streamer, gaming Roblox/ForgeGUI, gaming
  Fortnite, music/bass, and any new niche found in scouting.
- For a lane with no channel, vet and flag a passing candidate
  explicitly as NO_MATCHING_CHANNEL (queue entry with
  `recommended_channel_ids` empty + AUTO_CHANNEL_TRIGGER noted in the
  dossier and Main notification) so Main can auto-create a channel
  under the 21:18 order. The researcher never creates channels.
- For gated channels (ForgeGUI, ClipCrave conditional, and any other
  gated channel), vet but NEVER queue past the gate; record the gate
  itself as the blocker.
- For Main-blocked items, vet from public material only and record
  Main as the blocker — never queue past a Main-owned verification.
  Standing Main-blocked items (updated by the 2026-10-29 04:26
  inventory push, CORRECTED by the 04:41 B-before-A order):
  G2G (joined-state DONE — Discover $177/$1K spent, $823
  remaining; remaining Main items are its 2 hidden rules + 1 file
  only — CHOSEN campaign, Pull A in-order) and PARKERRYT
  (joined-file capture + Part B creator-identity check — CHOSEN
  campaign, Pull A in-order). Flightdeck App and Maxim Hair
  Restoration are UNCHOSEN prospects: public vetting only (their
  public pages already gave min/budget); their hidden files are
  NOT requested until/unless one is routed from public material,
  and their analytics gates (40%+ Tier-1 / 30%+ US + screenshot)
  are verified at/after routing, not pre-choice. The 8 new joined
  names from the 04:26 push are likewise UNCHOSEN — no signed-in
  detail requested under B-before-A; public vetting only until
  chosen: Egzod & Allie McIntosh, SKULLPANDA, N3on R3born x
  ClipFarm, SnapDub, Daimon X Syndicate, Backyard Breaks, Alpha
  Futures, Call of Duty MW4 (en Français).
- Gates are unchanged (Two-Track): Parts E/F/G/H complete,
  clean/croppable Part E, ≥ 15% budget AND ≥ 24h runway, BURN_RISK
  LOW/MEDIUM, Track 1 Tier A/B with Part H ≥ 4/10, Track 2 Tier C up
  to 5,000 with Part H ≥ 7/10, rank by (Viral Score × Effective CPM /
  Views-to-Unlock) with Effective CPM = rate × 0.9. Skip failures
  silently, pull the next candidate, never force an entry.
- CADENCE: a recurring all-lane sweep is scheduled by Main every
  6 hours, plus a re-sweep on any Main re-dispatch or rotation
  trigger. Report each sweep's queue entries — or a 0-entry result
  with the failing gates — back to Main the same turn.
- Never re-gate already-queued routes or armed slots.

## 72H Rotation Scouting (Bishal master order 2026-10-28 21:30 IST)

- When Main frees a channel under CAMPAIGN_DEAD_ROTATE (flatline /
  rejections / budget death) and `auto-join-queue.json` holds no
  qualifying same-lane replacement, scout and queue a replacement
  campaign in that lane immediately ON MAIN'S DISPATCH — do not pause
  to ask Bishal. The replacement must pass the same gates: Part H
  ≥ 7/10 + Tier A/B + burn LOW/MEDIUM + Part E clean + Parts E/F/G
  complete. This trigger comes from Main's dispatch; it is not standing
  permission to scout or queue without a dispatch.

## Auto-Channel Creation Trigger (for Main, NOT the researcher) + NO_MATCHING_CHANNEL Creation Packet (Bishal standing rule 2026-10-29 04:01 IST)

- A gate-passing ROUTE campaign triggers MAIN's channel creation
  when: (a) it has NO matching lane channel, (b) all lane channels
  are at 3/day, or (c) the brief requires/rewards a dedicated
  channel. Gates are the Two-Track gates (Track 1 Tier A/B with
  Part H ≥ 4/10, or Track 2 Tier C up to 5,000 with Part H ≥ 7/10,
  plus Parts E/F/G complete, ≥ 15% budget, ≥ 24h runway, BURN_RISK
  LOW/MEDIUM, clean/croppable Part E) — this rule does NOT waive any
  gate. A prospect that fails a gate, lacks E/F/G/H, or is blocked on
  a Main-owned verification stays a prospect and NEVER triggers
  creation.
- Do NOT hold a passing ROUTE candidate back just because no channel
  exists. Flagging it IS the trigger for creation: mark it
  `VERDICT: ROUTE` with an explicit `NO_MATCHING_CHANNEL` flag.
  The researcher still NEVER creates channels, joins, cuts, uploads,
  or submits.
- The dossier for a NO_MATCHING_CHANNEL ROUTE candidate must give
  Main everything needed to create + automate it in one move
  (creation packet, all from verified vetting, never guessed):
  proposed niche name + handle idea (niche-native, not generic —
  a PROPOSAL; Main picks the final name/handle), campaign slug,
  Tier, Part H breakdown (Recognition / Hook Density / Cold Appeal
  with the specific signal for each), rate + Effective CPM
  (rate × 0.9), views-to-unlock, budget % + runway, lane fit,
  source geometry (Part E), and any brief requirement that demands
  a dedicated channel. State the trigger in the Main notification
  too. Do not invent new queue-schema fields for it — the queue
  entry keeps the schema in the Auto-Join Queue Protocol above
  (with `recommended_channel_ids` empty when no matching channel
  exists).
- What Main does on the flag (researcher's awareness, NOT the
  researcher's job): create the channel via browser channel_switcher,
  capture the raw UC id, link it in Whop/Content Rewards, verify
  yt_upload.py OAuth for that UC id, register it in
  channel-campaign-map.json + upload-caps.json (daily_max 3,
  min_spacing_min 120) + factory-team-plan.md, run Warm-Up spec-v2
  to WARM before first upload, assign it the same rebuild-standard
  daily production cron as the existing channels (cut + inspect
  bundle + Metadata/QC file handoff + submit-paced upload trigger,
  Main browser-submit only), then Cutter→Metadata→QC + slot arming.
  Fail-safe, unchanged: on any physical/platform block (Google
  2-Step/SMS, creation limit, OAuth consent, Whop link failure),
  Main parks the tab so it never blocks SUBMIT NOW jobs, logs
  CREATION_BLOCKED_AWAITING_BISHAL, and alerts Bishal with the
  campaign, proposed name/handle/account, and the exact failed step.

## Part I — Standing gates (never waived; formerly Part E, renumbered 2026-10-28 21:30 for the Viral Gate)

- [ ] **NO JOIN ON A BAD VETTING VERDICT (Bishal's order, 2026-10-25): if the
      vetting results are not good, do NOT join.** A weak Part A (bad terms,
      thin/dead budget, hard gates), an unproven Part B (no audience evidence),
      a failed Part C, or a NO lane fit in Part D means the campaign stays
      unjoined — PARK/PASS without joining. A join is not free exploration;
      join only on a ROUTE-candidate verdict or on Bishal's explicit order for
      that specific campaign.
- [ ] 30-minute submit window is hard and server-enforced (fresh re-post only)
- [ ] One clip, one channel, one submission — never the same file on two channels
- [ ] Dead / not-accepting / $0 campaigns never route (BUDGET_BLOCK enforces)
- [ ] A campaign that fits no lane stays unassigned (lane-intake rule, 2026-10-25)
