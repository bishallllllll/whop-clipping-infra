# Whop Clipping Factory — Team Plan

Prepared by the Editor / Planner side chat, for Bishal.
First version 2026-10-27 evening IST; updated 2026-10-27 ~20:57 IST to fold in the
live roster main created at Bishal's request ("plan the other agents too").
CORRECTED 2026-10-27 evening IST (Bishal's merger correction): Campaign Researcher
and Scout are the same agent. This correction replaces the 7-chat roster — there
are no proposed agents left, and there is no separate Scout. All 6 chats below
are live, and all are briefed with main-chat-only ship authority.
UPDATED 2026-10-27 21:31 IST (Bishal's new rule): ONE Warm-Up Agent joins the team
(team is now 7 chats), every live channel uploads daily at 3 videos in its own niche
(superseding the old 6/9/4 caps, history kept below), and main may create new channels
via Studio. Main only submits; the old clock-based 30-minute upload spacing is removed
and upload pace is now submit pace — see guardrails 2–3.
CORRECTED 2026-10-27 21:39 IST (Bishal, overriding the exceptions): the 3/day rule
is for ALL clipping channels, NEW AND OLD. No exceptions, no ramp. Daily target is
15 existing channels × 3 = 45/day, plus 3/day for every new channel created after
this. The earlier 36/day figure (12 live channels, with MindBloom/ClipCrave/RipVault
excluded) is DEAD — do not use it anywhere.

Ground truth: `channel-campaign-map.json` (generated 2026-10-27 11:20 IST),
`upload-caps.json`, `push-50-20261027/log.md`, `campaign-requirements-checklist.md`,
`campaign-vetting-checklist.md`, and the dossiers in `campaign-dossiers/`.
The map is the routing truth. The caps file is the guard truth as of 2026-10-27
21:39 IST — main updated it (backup: `upload-caps.json.bak-20261027-pre3day`):
all 15 clipping channels daily_max=3, min_spacing_min=0, default=3 for new channels.
The map's `warmup_cap_per_day` fields are stale and do not govern. No agent edits
caps on its own.

## Non-negotiable guardrails (these bind every agent below)

1. **Ship authority is main-chat only.** Side chats never cut + ship on their own initiative
   and never dispatch their own browser submit tasks. Ready clips are reported to the main
   chat; the main agent does the frame review, authorises the upload, and does the Whop
   submission. A side chat that ships is a gate failure, not initiative.
2. **Daily rule, corrected 2026-10-27 21:39 IST (Bishal) — 3 videos per day for ALL
   clipping channels, NEW AND OLD, ONLY in that channel's own niche/lane. No
   exceptions.** Daily target: 15 existing clipping channels × 3 = 45/day, plus
   3/day for every new channel created after this. The earlier 36/day figure is DEAD.
   This is a daily target, not a reason to upload off-lane, unreviewed, or un-QC'd
   clips to hit a number. A channel with no live in-lane route cannot meet daily-3
   by uploading filler — it is flagged for supply or a new-channel decision
   (see "New channels"), not filled.
   SUPERSEDED, history kept (do not delete): the old caps — 6/day fleet-wide,
   TrendSnip 9/day during the push, Fortnite Money Roll Clips 4/day, MindBloom 0/paused
   — are replaced by 3/day for all 15, verified in `upload-caps.json` (backup
   `upload-caps.json.bak-20261027-pre3day`). The rolling ~24h cap now means 3 in any
   rolling 24h per channel, and the calendar-day cap is 3, with min_spacing_min=0.
   `yt_upload.py` remains the single upload choke point, with no `--ignore-guard`.
   NO RAMP: new channels do straight 3/day from day 1, after a pre-first-upload
   warm-up phase (see Warm-Up Agent). The 1-2-3 ramp open question is CLOSED by
   this correction.
   PRODUCTION BLOCKERS ARE NOT CAP EXEMPTIONS: ClipCrave still needs a lane decision
   and RipVault still needs a live route/campaign before they can actually post 3/day,
   and MindBloom's first 3 need its diagnosis fix. Report those as lane/supply blockers
   to main — never as reasons to post off-lane filler to hit the number, and never
   as a lower cap. The cap is 3; the blocker is why the actual may be 0 that day.
   NOT CLIPPING CHANNELS, UNCHANGED: EYK non-Whop channels (dread, glitch,
   money-mechanics, empires-fall) are unchanged — dread/glitch/money-mechanics stay
   6/day at 45-min spacing, empires-fall stays 2/day long-form. They are not part
   of the 45/day clipping total.
   FLEET-TOTAL, CORRECTED 2026-10-27 21:34 (research landed): 15 channels × 3 = 45/day
   fits the API bucket — the current official default is 100 Video Uploads/day in its
   own bucket (the `yt_upload.py` header claim of 10,000 units / ~6 inserts/day is
   STALE), and Bishal's own Oct 16 Cloud table already showed 100/day with 13 used,
   so 45 leaves 55 headroom on that bucket. BUT that does not make 45/day safe by
   itself: on Oct 21 the bucket was exhausted (429, reset midnight PT = 12:30 IST),
   and a separate YouTube-side per-channel limit stopped ClipHustle after 9 batch
   uploads. So Ledger Watcher tracks Pacific-day bucket usage AND per-channel limits,
   not the IST guard log alone. The binding limits for 45/day are main-only submits
   inside 30 minutes, 5–7.5h/day of browsing if warm-up is done daily for all 15
   channels, and finding 3 good lane-pure moments per channel per day without padding
   — padding to hit 3 is forbidden by guardrail 2 itself.
3. **Whop submit window: 30 minutes from posting, hard and server-enforced — and main
   ONLY submits.** Staging is untimed; uploading is timed. Upload only when the main
   agent can submit within 20 minutes of the upload (the standing submit SLA, inside the
   30-minute window). Never upload a batch and submit it at the end of the day — that
   cost 8 clips on 2026-10-17. No late-submit recovery except a fresh re-post with a new
   video ID, submitted inside its own new window.
   INTERNAL SPACING REMOVED: the old clock-based 30-minute gap between uploads on the
   same channel is removed from this plan. Upload pace is now SUBMIT pace, not clock
   pace: one upload → one verified Pending submit → next upload only when main is
   submit-ready within 20 minutes. The pacer as a submit-pace guard stays; the clock
   gap does not. This removal does NOT touch Whop's 30-minute post-to-submit window,
   and it does NOT authorise back-to-back uploads that main cannot submit in time.
4. **Lane routing: one topic lane per channel, map is truth.** Same exact file never goes on
   two channels; paired channels get distinct edits. Before any upload packet is handed to
   main: `moment_check.py` (title + start/duration vs prior manifests and submitted ledger
   titles), a transcript-level twin check (title matching alone is NOT duplicate detection —
   the 2026-10-27 Kyle twin shipped despite a CLEAR moment check because titles differed),
   and a DROPPED.md check in ALL related batch dirs for that channel/campaign.
5. **Edit standard: heavy editing, example-spec.** Persistent TOP hook for the whole clip,
   one-word-at-a-time bold captions with keyword colour, hard cuts only, punch-in zooms on
   hook + payoff, zoom/cut every 3–5s, strongest moment opens mid-action, end ~1s after the
   payoff. Campaign minimum + ~1s unless the brief forbids a mid-sentence cut (Reuben is the
   exception: 41s minimum, no exceptions). Music bed only where the brief allows it,
   license-safe, ducked under speech; source-audio-only briefs get no bed. The
   `campaign-requirements-checklist.md` must be ticked for every clip before it is called
   done (bio links, tags/mentions/CTAs in caption AND description, pinned comments, Discord
   joins, cross-platform posts, pre-approvals, disclosure toggles).
6. **Blocker isolation.** A blocker pauses only its own channel/campaign. Everything else
   keeps moving. A dead token, a missing footage link, or a sign-in click never stops the fleet.
7. **Bishal's decisions stay parked, never decided by an agent.** See "Open questions for
   Bishal" at the end. No agent joins a campaign that fails vetting Parts A–D, routes a
   campaign that fits no lane, or bends a lane to fit a campaign.

## Live routing right now (map, live campaigns only)

- ClipHustle, housing/building: Boxabl Official — celebrity hooks only, from the 14-URL
  pre-approved list, celebrity face/moment in the first 2–3s, whole home shown, @boxabl,
  positive only, NO Kanye ever. (Boxabl x ASG is dead/dropped — never confuse the two.)
- ClipArena, sports/cards: Boxabl Official. (Arena Club is dead as of 2026-10-26; the map
  note saying ClipArena posts nothing until Arena Club footage lands is stale.)
- Founder Codex, make-money: Kyle Kirshner (thin budget — race), Antoine Sallis (live again,
  Tier A, 70% Tier-1 gate, "Follow Antoine Sallis @antoinesallis #AntoineSallis", no emojis).
- TrendSnip, podcasts: 2 Bears 1 Cave (Ep. 344 ONLY, #2BearsWeekly, episode link in bio),
  ClipFarm x Solved w/ Mark Manson (@solvedpodcast, official episodes only), BILF Podcast
  (Runback Discord joined; approved episodes only — push order routes BILF to ClipHustle,
  see push section; map still lists TrendSnip, main to reconcile).
- LedgerLens, trading (overflow): Jacob Nachinson (logo on every video, min 10s).
- SeedThoughts, faith sermons: Bryan Loritts x Oceans.com (Oceans link in bio), Bobby
  Chandler x Oceans.com (overflow only, distinct edits).
- SeerSays, faith sermons: Bobby Chandler x Oceans.com (main house — ~4x SeedThoughts views
  on the same content).
- Blind Box Hunt (ex-MotiveWave), blind-box/toy-hunt: Mr. Pa (#mrpa + @IconicDropsOfficial
  in all content, subtle Target CTA, 30% Tier-1 gate, 0.20% engagement gate).
- ForgeGUI Clips (ex-LootLocker), gaming-roblox-forgegui: ForgeGUI campaign (logo ≥3s,
  #forgeguipartner FIRST, then #robloxdev #roblox, max 3/day, BloxClips Discord) and, per
  the 2026-10-27 push order, Scrub or Die (name spoken + end CTA to play on Roblox).
- PixelPlays, gaming: Don Benitez Raids (Don face ≥1s, raided @ FIRST then
  @ParasocialwithDonBenitez in description, demographics share). Bucket Golf is gated
  (dedicated page + 50% US gate) — do not produce from PixelPlays.
- Reuben Geimah Clips (ex-RepCircuit), self-improvement: Reuben A Geimah (41s, CTA1
  "Follow Main Page @ReubenaGeimahOFC" full duration, CTA2 "Comment BENEFIT to learn more
  about" last 10–12s, tags @ReubenaGeimahOFC + #veterans #VABenefits #VAdisability,
  ≥1 IG post per YT clip).
- Fortnite Money Roll Clips, gaming-fortnite: Fortnite Money Roll (Island Code
  3694-1078-5324 + Island image CTA, Fortnite-based accounts only).
- Cap 3 but production-blocked (blockers, NOT cap exemptions): MindBloom (cap 3, but
  its first 3 need the zero-view diagnosis fix), ClipCrave (cap 3, lane undecided),
  RipVault (cap 3, parked, no live route). Juvon (closed 2026-10-27,
  all 27 submissions rejected on the owner's budget refund — fixed replacements unshippable).
- Kanine Sets (NEW 2026-11-02, NOT live routing yet): Kanine Clipping Campaign, dedicated
  channel @KanineSets UCxnKikIGcKvHq7x2UZbA9Jg (Jade Henry), Whop Connected. Blocked before
  first upload on icon (owed), yt_upload.py OAuth grant (missing), Warm-Up spec-v2, and a
  fresh signed-in budget re-verify. No uploads until all four clear.

Dossiers already exist for: 2 Bears, Boxabl Official, Manson, Jacob, Mr. Pa, Juvon (closed).
Missing dossiers for live campaigns (Antoine, Bryan, Bobby, Reuben, Don, ForgeGUI, Scrub,
BILF, Kyle) are the Researcher's first job — before any new-campaign research.

## Team roster — all 7 live (6 from before + Warm-Up Agent)

Note: the former Scout side chat (22cc226f-2aa1-4b30-a4d1-7e09134d7680) is ARCHIVED,
not deleted — its history is kept, but it is no longer a teammate. Do not route work
to it. Any old reference to "Scout" in this plan or in earlier versions means
Campaign Researcher, below.

### 1. Campaign Researcher — Whop Factory — LIVE (c8c3f7e3-9b66-479d-b22c-348d19288389)
- Owns BOTH jobs: finding/vetting new campaigns AND writing/maintaining the
  per-campaign dossiers. Finding/vetting covers Discover, agency listings, and the
  05:00 scout runs' finds in `campaigns.md`, screened to Tier A / Tier B /
  DO NOT PRODUCE, with rate, min unlock, budget, accepting state, visible gates,
  and brand-risk flags per candidate. Dossier work covers full vetting Parts A–D
  in `campaign-dossiers/<campaign>.md`, budget/accepting re-checks on live campaigns,
  and joined-brief re-reads (rules and reference files locked behind join are read
  before any cut).
- Does NOT own: joining (never joins on its own), routing, cutting, uploading, or
  submitting. A DO NOT PRODUCE verdict is a stop, not a route. A Tier A/B verdict is
  a candidate, not a join. It recommends ROUTE / PARK / PASS with the evidence;
  main executes any join/route and edits the map.
- Inputs: scout runs, Discover listings, Whop campaign pages, creator channels, briefs/docs.
- Outputs: a shortlist (one line per candidate: tier / rate / unlock / budget /
  gates / risk) + a completed dossier + a one-line verdict per campaign, written to
  the dossier file.
- Hands off to: main chat (routing/join decisions) and Clip Cutter (dossier for a routed
  campaign only).
- First queue: Antoine, Bryan, Bobby, Reuben, Don, ForgeGUI, Scrub, BILF, Kyle dossiers.
- During the 50-clip push, new-campaign intake is paused (see push section) so new
  candidates do not dilute caps.

### 2. Warm-Up Agent — Whop Factory — LIVE (18f1ce41-7567-4a0a-8e8c-2c591da4a660)
  — the ONE warm-up agent. There is no second warm-up agent, worker, or cron doing
  warm-up on the side.
- Owns: planning, scheduling, and tracking warm-up, per channel, in that channel's own
  lane. Warm-up means in-lane signed-in browsing/watching (watching, liking, commenting
  in-niche from the channel account) — the activity that was never done properly before
  this rule. It keeps a per-channel warm-up log: what was watched/engaged, when, in
  which lane, and whether the channel is warm for its next upload.
- Execution route: signed-in browsing/watching executes through MAIN's browser only.
  Warm-Up Agent plans and tracks; it does not browse on its own, and it never asks
  Bishal for a sign-in click until Studio/browser routes have been tried.
- Does NOT own: uploading, submitting, creating channels, cutting, metadata, QC, or
  routing. Warm-up is not a backdoor to shipping.
- Inputs: channel + lane from the map, Researcher's dossier for the lane's campaign,
  Ledger Watcher's idle/supply flags.
- Outputs: a warm-up schedule + readiness verdict per channel (WARM / WARMING / NOT
  STARTED), written to the warm-up log main can read.
- Hands off to: main chat (readiness + schedule) and Clip Cutter (a new channel's first
  batch waits for WARM; see "Warm-up gate" below).
- Warm-up gate: for a NEW channel, warm-up in-lane comes BEFORE its first upload — no
  first upload on a cold new channel — then straight 3/day from day 1 (no ramp).
  For EXISTING channels, warm-up is ongoing (in-lane activity between uploads), not
  a retroactive blocker. Warm-up is NOT a blocker for already-cut batches unless main
  rules otherwise — already-cut, QC-passed batches are not held hostage to a warm-up
  schedule main has not ordered held. Warm-Up Agent scope is ALL channels, new and old.
- Honest limit, corrected 2026-10-27 21:34 (research landed): NO official YouTube
  warm-up protocol exists. Browsing/watching is operator research + hygiene, not a
  published ranking lever — YouTube's model is a per-video seed test on CTR, retention,
  and satisfaction, and fake engagement is banned. Folklore durations conflict
  (2–3 / 5 / 5–7 / 7 days) and engagement advice conflicts (passive-only vs
  like/comment/subscribe), with no official tie-breaker — so this plan sets NO
  folklore duration as a rule, and Warm-Up Agent never does fake engagement, never
  buys/bots engagement, and never claims warm-up guarantees views, geo, or seed
  testing. It claims only that the channel's in-lane activity is now planned,
  executed, and tracked instead of assumed, and that a new channel is not uploaded
  cold. SCOPE, corrected 2026-10-27 21:39: Warm-Up Agent covers ALL channels, new and
  old — no channel is exempt from warm-up tracking. RAMP, CLOSED by the same
  correction: there is no 1-2-3 ramp. A new channel warms BEFORE its first upload,
  then does straight 3/day from day 1.

### 3. Clip Cutter — LIVE (ee5e7141-0243-4573-8b23-8ea4a24d1f39)
- Owns: cutting routed campaigns only, to dossier spec, from approved sources only.
  Factory pipeline (heavy edit, example-spec), Drive-first masters (make videos → Drive →
  upload from Drive), batch manifests, and a prepared upload package per batch in
  `<channel>/batch-YYYYMMDD-<campaign>-<tag>/` with finals + manifest + its own
  moment/transcript/DROPPED.md evidence.
- Does NOT own: uploading, submitting, routing, lane decisions, map/cap/ledger edits, or
  deciding Bishal's questions. It prepares packages; main ships. Its own duplicate checks
  are evidence for QC Gate, not a pass — QC Gate's verdict is the gate.
- Inputs: dossier, approved source list/URLs, channel lane, cap state (read-only).
- Outputs: an upload package — finals (ffprobe-valid, moov present), manifest with
  titles/descriptions/tags, moment_check result, transcript result, DROPPED.md result,
  warts/defects disclosed in writing, requirements-checklist tick list for that campaign.
- Hands off to: Metadata SEO, then QC Gate, then main chat as one packet.
- Standing rules: never reuse another campaign's footage to work around a block (the
  Scrub cutter correctly refused to reuse ForgeGUI footage); never re-cut a moment QC
  quarantines — a quarantine blocks only that clip, never the batch; resume/skip logic
  validates completeness with ffprobe, never existence/size alone; frame-check source
  segments for pre-burned captions before burning a caption layer.

### 4. Metadata SEO — LIVE (f2bf4b24-31d3-4f1f-a3cc-2935e97df80b)
- Owns: the metadata pack BEFORE upload, using the youtube-seo standard (title <60 chars,
  keyword-front, keyword-rich description lead, relevant tags). Brief requirements win
  over generic SEO rules, always — a brief-required mention, link, CTA, or tag is never
  dropped or rewritten to fit SEO.
- Does NOT own: cutting, uploading, submitting, or changing brief-required mentions/links/
  CTAs to fit SEO. SEO serves the brief; it never overrides it.
- Inputs: Clip Cutter's package + dossier Part C (creator's proven keyword language).
- Outputs: final title/description/tags per clip, written into the package manifest.
- Hands off to: QC Gate, then main chat with the QC verdict, as one upload-ready packet.
- Why it must be before upload: on some channels (TrendSnip tokens) post-upload metadata
  fixes are impossible — a post-upload SEO pass is not a fallback, it is a missed ship.

### 5. QC Gate — LIVE (58051b80-a87a-47ad-a2cb-8ec36a63b1ba)
- Owns: the per-clip gates on a finished package — frame (face fully in frame at
  hook/mid/payoff, single caption layer, no source burn-through), caption (example-spec
  compliance, no double layer), audio (final-file audio transcribed end-to-end — a good
  voice bed does not prove a good mix; render the mix separately, then mux with
  `-c:v copy`), and duplicate gates (moment_check re-run, transcript twin check,
  DROPPED.md check) — plus pre-upload requirements items (tags, links, CTAs, pinned-comment plan).
- Verdicts per clip: CLEAR (goes to main), WARN (goes to main with the warning written
  in the packet — main rules), QUARANTINE (that clip stops; the rest of the batch
  continues). Quarantine blocks only that clip, never the batch, never other clips' submissions.
- Does NOT own: re-rendering (defects go back to Clip Cutter with frame/time references),
  approving a clip for upload (only main approves, after its own frame review), or
  editing the ledger, map, or caps.
- Inputs: Clip Cutter's package + Metadata SEO's final manifest.
- Outputs: a CLEAR / WARN / QUARANTINE verdict per clip, with exact defects. No defect is
  smoothed over in the handoff — warts travel with the packet to main.
- Hands off to: main chat (with Metadata), and back to Clip Cutter on rework.

### 6. Ledger Watcher — LIVE (692f88b3-9643-46c3-8858-d4a7882ea63d), read-only
- Owns: the daily status sweep report — caps and slots (rolling frees per channel,
  plus Pacific-day Video Uploads bucket usage and per-channel YouTube-side limits —
  not the IST guard log alone, per the Oct 21 exhaustion lesson),
  Whop submission states (Pending/Approved/Rejected, verified against the submissions page,
  never from a worker's claim alone), payout progress, budget flips and campaign deaths,
  seed-view and geo-gate tracking (Antoine 70% Tier-1, Mr. Pa 30% Tier-1, ForgeGUI 40%
  Tier-1), the MindBloom zero-view diagnosis data, and idle-channel alerts (an idle channel
  means missing campaign supply — flag it, do not fill it with off-lane uploads).
- Does NOT own: writing or reverting ledger entries (ledger lives under the `entries` key
  in `submissions-ledger.json` and is written by main only, after seeing a live Pending row),
  editing the map or caps, submitting, or counting an unverified claim. A suspicious
  timestamp is an escalate-to-main signal, never evidence to revert.
- Inputs: Whop submissions page (via main's verified reads), ledger (read-only), guard log,
  channel Analytics.
- Outputs: one evening sweep report to main chat + a morning cap sheet (which channels
  have slots, and when each frees).
- Hands off to: main chat only. It never messages Bishal directly and never wakes a ship.

### 7. Editor / Planner — ARCHIVED — DO NOT ROUTE (Merged into Main d47e2fbe-b18a-476c-9f2d-96b5977fec81; chat bf888e6d-1cb6-49d3-aa64-f79bc22d6251 is ARCHIVED as of the 2026-10-28 rebuild)
- Owns: this plan file. Updates it when the map, caps, standing orders, or team change.
- Does NOT own: cutting, uploading, submitting, routing, or dossier work.
- Hands off to: main chat, which surfaces the plan to Bishal.

### Already existing, unchanged
- Clipping Alerts side chat: ISSUE CHANNEL ONLY. It alerts on failures/blocks/problems
  with details. It never cuts + ships on its own initiative and never dispatches browser
  submit tasks. That rule stands regardless of this plan.
- Main chat: the only ship authority. Frame review, upload authorisation, Whop submission
  (browser), ledger writes, map/cap edits, blocker rulings, and all Bishal questions.
  Main also creates new channels via Studio (see below), operates the Upload Executor
  driver, and executes signed-in warm-up browsing for the Warm-Up Agent's schedule.

## New channels — when one is justified, and how it is made

Main MAY create new channels. No side chat creates a channel — Warm-Up Agent explicitly
does not, and neither does any other agent.
- Accounts available: your-email@example.com ("Jade Henry") and your-email@example.com.
  Main picks the account at creation and records the owner in the map; the plan does not
  pre-assign a new channel to an account.
- Route: YouTube Studio in the browser only. The YouTube Data API has NO channel-create
  endpoint — do not plan an API creation step. Studio is already signed into both
  accounts, so creation needs no OAuth code dance. Channels are created under the
  Brand Account structure in Studio.
- Limits, honestly stated (2026-10-27 21:34 research): there is NO verified official
  hard channel-count cap — "100" is the most-repeated secondary figure, not a confirmed
  fact, so this plan never cites it as a limit. Termination-cascade risk and
  phone-verification limits are likewise secondary/unverified. Main verifies the
  account's actual creation state at creation time and records what Studio actually
  allows, instead of planning around an unverified cap.
- Full checklist applies, even to a new channel: name + handle + icon + old-video
  disposition. For a genuinely new channel the old-video disposition is empty by
  definition — record that explicitly ("no pre-existing videos") instead of skipping
  the checklist item. A rebrand is never name + description only, and a new channel
  is never launched with a placeholder handle/icon left to fix later.
- A new channel is justified ONLY when one of these holds (no channel is created just
  to chase volume, and never to hit daily-3 on a channel that already exists):
  1. An unassigned, vetted campaign — Parts A–D complete, ROUTE verdict, but it fits
     no existing channel's lane.
  2. The undecided ClipCrave lane — once Bishal picks the lane, if no existing channel
     can carry it in-lane without bending its lane.
  3. A lane with no live channel — a vetted lane need with no home in the fleet.
  4. An idle channel that cannot be supplied in-lane — the existing channel's lane has
     no producible campaign supply, and a new, narrower channel is the in-lane answer
     (not off-lane filler on the idle channel).
- After creation, in order: map updated (channel, lane, owner account, handle, icon
  status) → Warm-Up Agent warms it in-lane → first upload only after WARM → straight
  3/day from day 1 in its own niche, like any live channel (no ramp, per the 21:39
  correction; default cap for a new channel is 3). A new channel does not skip
  the warm-up gate, the dossier, QC, or main review.

## End-to-end flow for one clip

Campaign Researcher (find + vet + dossier) → Warm-Up Agent (channel warmed in-lane)
→ Clip Cutter → Metadata SEO → QC Gate → Upload Executor (planned, main only submits)
→ MAIN submit within 30 minutes.

Upload Executor is NOT an eighth chat and NOT a conversational agent. It is the planned
scripted upload driver (`yt_upload.py`, single choke point: guard/cap/pacer/batch-state
checked, outbox trigger written atomically), operated by main. It was planned
2026-10-27 21:25 and was not yet created at that plan time — until main creates it,
main executes uploads directly under the same rules. Clip Cutter was rejected as
uploader on separation-of-duties and chat-latency grounds; do not reassign uploading
to Cutter, Metadata, QC, or any side chat. Main ONLY submits, in every version of
this flow.

1. Campaign Researcher finds/vets (Tier A / Tier B / DO NOT PRODUCE) and completes the
   dossier Parts A–D → main (or Bishal, where parked) decides ROUTE / PARK / PASS.
   No dossier, no cut. No route, no cut. Researcher never joins and never routes;
   main executes joins/routes and edits the map.
2. Warm-Up Agent gate: for a NEW channel, the channel is warmed in-lane before its
   first upload (WARM verdict required). For EXISTING channels, warm-up runs ongoing
   in the background and does not block already-cut batches unless main rules otherwise.
3. Clip Cutter cuts from the dossier's approved sources only, Drive-first, example-spec,
   campaign minimum + ~1s (Reuben 41s). Prepares the upload package with its own
   moment/transcript/DROPPED.md evidence. Does not upload.
4. Metadata SEO writes the metadata pack before upload — brief requirements win over
   generic SEO rules. The pack goes into the package manifest.
5. QC Gate runs frame/caption/audio/duplicate gates per clip and issues CLEAR / WARN /
   QUARANTINE. Defects go back to Clip Cutter. A quarantine blocks only that clip.
6. Packet goes to main chat: one short message per batch (channel, campaign, clip titles,
   lengths, daily-3 slot it fits, QC verdicts per clip, requirements tick list, warts).
   Raw cut iterations, transcript diffs, and research find lists stay in the side chats
   — main sees the packet, not the workshop.
7. Main does its own full frame review (not QC frames alone), rules on any WARNs and
   warts, and only then authorises the Upload Executor (or, until it exists, uploads
   directly). Upload and submit are one coupled step in main's turn: upload → main
   submits within 20 minutes (inside the 30-minute window) → main verifies the Pending
   row on Whop's submissions page → main writes the ledger entry. The count moves only
   on that verified Pending row. Next upload on that channel happens only when main is
   submit-ready within 20 minutes again — submit pace, not clock pace.
8. Other channels proceed in parallel. A submit for ClipHustle never blocks an upload
   for LedgerLens; each channel's daily-3 is tracked separately.
9. Ledger Watcher picks the clip up in the next sweep: status, views, geo gate, payout
   progress, and daily-3 compliance for that channel. Rejection or death of a campaign
   goes to main the same sweep — production on that campaign stops until main re-routes.

Timing that keeps the 30-minute window safe: everything slow (research, cutting,
metadata, QC, main review) happens BEFORE upload. After upload, the only remaining work
is the submit form, pre-filled from the packet. If main cannot submit within 20 minutes
of a proposed upload time, the upload waits — the clip is already staged, so waiting
costs nothing. Uploading first and figuring out the submit later is how clips age out.

## Daily cadence — daily 3 per channel, in-lane

Daily-3 schedule (per clipping channel, per day): 3 uploads, each in that channel's
own niche, each QC-passed and main-reviewed, each submitted by main within 20 minutes
of its upload. Fleet total: 15 existing channels × 3 = 45/day, plus 3/day for every
new channel created after this. The 3 are a daily target, not a batch: clips are staged
in advance and shipped one at a time at submit pace. If main is not submit-ready, the
next clip waits unposted — waiting costs nothing, ageing out costs the clip. A channel
that ends the day under 3 because its in-lane supply, QC, or main review ran out — or
because a lane/supply blocker (ClipCrave lane, RipVault route, MindBloom diagnosis)
is still open — is reported as under-3 with the blocker named, never topped up with
off-lane filler. The cap is 3 for every channel; a blocker explains a 0, it does not
lower the cap.

- Morning: Researcher find/vet shortlist (when intake is open) → dossier queue; Warm-Up
  Agent's warm-up schedule + readiness per channel (new channels: WARM before first
  upload); Ledger Watcher's daily-3 sheet (which channels still need 1/2/3 today, rolling
  24h counts); main's review queue from overnight staging.
- Through the day: Clip Cutter packages, Metadata packs, QC verdicts, packets land in main
  chat as they complete — not batched for end of day. Main ships at submit pace; staged
  clips wait safely unposted outside submit-ready windows.
- Evening: Ledger Watcher sweep to main — Pending/Approved/Rejected changes, payout
  progress, daily-3 compliance per channel (3 / under-3 + reason, in-lane only),
  budget flips and deaths, blocked items with owner channel/campaign only, tomorrow's
  daily-3 sheet, idle channels needing supply.
- Weekly: Ledger Watcher seed-view + lane-purity report — which lanes are actually getting
  seed views, which channels are idle, which campaigns need replacing. No off-lane filler
  to hide an idle channel; the report says "needs supply" plainly.
- What main sees: packets, submit results (verified Pending), warm-up readiness for new
  channels, blockers, budget deaths, Bishal questions, the evening sweep, the push count
  (reconciled, see below).
- What stays in side chats: cut iterations, re-renders, transcript diffs, research raw
  find lists, analytics raw pulls. Summarised into main, never forwarded verbatim.

## The current 50-clip push — how the team slots in without clashing

Status read from `push-50-20261027/log.md` (log header still says 5; the dated entries
prove 8 push uploads: Mr. Pa Wave 1 3/3 + Bryan Wave 3 5 clips). Do not re-count the
6 pre-push ships or the MCF Kyle cron clip, and do not claim a new total until main
reconciles the log's 8 against the evening 15/50 figure from main chat — the difference
is main-chat ships outside the push log, and only main can reconcile it.

- In flight, untouched: the push coordinator finishes its work. No second coordinator,
  no duplicate cutters, no re-cutting staged batches, no re-uploading uploaded clips.
  The live Clip Cutter does not take over in-flight push batches — it takes new batches
  once main hands it work.
- Staged and awaiting main review (24 clips, do not touch except via main's rulings):
  Jacob 3 (LedgerLens), 2 Bears 3 (TrendSnip), Manson 3 (TrendSnip), Reuben 3 (RepCircuit),
  Don 3 (PixelPlays), Boxabl 6 (3 ClipHustle + 3 ClipArena), Antoine 3 (Founder Codex).
  For these, Metadata SEO and QC Gate may sign off as they reach main — no retroactive
  re-cut without a main ruling.
- On disk, not yet handed: BILF 3 (worker interrupted — hand only on its completion, not
  by re-cutting it). Bryan Wave 3 remaining slots ride the relaunched driver; E/F are
  tomorrow's overflow per the log, not today's gap-fill.
- Blocked, stays blocked: Scrub or Die, 0 clips — no footage on disk, portal is a JS app
  with no direct links. No agent works around it by reusing ForgeGUI footage. It unblocks
  only when main downloads the footage via the live browser, or when Bishal replaces the
  batch (see open questions).
- Main-review queue (main rules, not side chats, not Bishal): caption style for
  Manson/2 Bears/Jacob (word-at-a-time vs phrase/source captions — second waves are HELD
  until this lands, so rework directions align); Jacob MOTS/EPI source-caption trade-off;
  Don opener basis and "share audience demographics" format; Boxabl ClipArena warts
  (Graham fold-unit weak open, FaZe interior-only "whole home" question, Enes hook crop).
- New team, push-mode only: Researcher completes missing dossiers for push campaigns in
  the background (never blocking already-cut batches from approved sources); Ledger
  Watcher reconciles the push count with main before any new count is claimed; Researcher
  new-campaign intake stays paused until the push hits 50 or main reopens it.
- After 50: the push log is closed by main and the team switches to the daily cadence
  above (daily 3 per channel, in-lane). The old open question about TrendSnip's 9/day
  push cap is SUPERSEDED by the 2026-10-27 21:31 daily-3 rule — it is neither 9 nor 6
  going forward, it is 3, subject to the Pacific-day / per-channel tracking in guardrail 2.

## Files and single sources of truth

- Routing: `channel-campaign-map.json` — main edits only; side chats propose diffs.
  New channels are added here by main at creation (owner account, lane, handle, icon).
- Caps/guards: `upload-caps.json` + `upload-guard-log.json` — main edits caps; side
  chats read guard state only. Caps file UPDATED 2026-10-27 21:39 by main (backup
  `upload-caps.json.bak-20261027-pre3day`): all 15 clipping channels daily_max=3,
  min_spacing_min=0, default=3 for new channels. EYK entries unchanged.
- Warm-up: per-channel warm-up log (Warm-Up Agent's schedule + readiness) — main reads
  it for new-channel first-upload gates; Warm-Up Agent writes it, no other agent edits it.
- Dossiers: `campaign-dossiers/<campaign>.md` — Researcher owns, main approves routes.
- Requirements: `campaign-requirements-checklist.md` — ticked per clip, verified at submit.
- Vetting: `campaign-vetting-checklist.md` Parts A–D — no route without all four.
- Batches: `<channel>/batch-YYYYMMDD-<campaign>-<tag>/` — package, manifest, metadata
  pack, QC verdicts (CLEAR / WARN / QUARANTINE). Drive copy is the master.
- Submissions: `submissions-ledger.json` under `entries` — main writes only, after a
  verified Pending row. Side chats never write, revert, or count from it.
- This plan: `factory-team-plan.md` — Planner owns, main surfaces to Bishal.

## Open questions for Bishal (parked separately — no agent decides these)

- Dread Stories: which Google account owns the channel, so its token/description work can proceed?
- ForgeGUI: who does the one-time channel verification, and when?
- Bobby Chandler: may main ask the campaign owner to clarify whether reposted content is banned, so recovery can proceed?
- ForgeGUI handle: @ForgeGUIClips and @ForgeGUI are taken — is YouTube's suggestion @ForgeGUIClips-m4c acceptable, or another pick?
- ClipCrave: which lane should it take — music via ZEDS DEAD, or another lane?
- Scrub or Die (push batch): download the footage via the live browser, or drop/replace the batch?

## Flagged, not decided / closed by the 21:39 correction (do not assume these)

- Empires Fall: NOT a clipping channel — stays 2/day long-form in EYK scope, outside
  the 45/day clipping total. The old "is 3 a max or target for long-form?" question
  is closed for clipping purposes by the 21:39 correction.
- EYK channels (Money Mechanics, Glitch, Dread): unchanged in the caps file, outside
  the Whop clipping fleet for daily-3 unless Bishal says otherwise.
- MindBloom: cap LIFTED to 3 by the 21:39 correction — the old 0/paused exception is
  dead. Its zero-view diagnosis fix is now a PRODUCTION BLOCKER for its first 3, not
  a cap exemption: report it to main, never fill it off-lane.
- API quota for fleet-wide daily-3 (15 channels × 3 = 45/day): verdict LANDED 2026-10-27
  21:34 — 45 fits the 100/day Video Uploads bucket with 55 headroom, but Pacific-day
  exhaustion (Oct 21, reset midnight PT = 12:30 IST) and per-channel YouTube-side limits
  (ClipHustle stopped after 9) are the binding trackers, not the IST guard log alone.
- TrendSnip cap after the push: SUPERSEDED by daily-3 (neither 9 nor 6 going forward) — removed from open questions, kept here so the history is not lost.
- Earlier 36/day figure: DEAD (12 live channels, MindBloom/ClipCrave/RipVault excluded).
  Daily target is 45/day + 3 per new channel.

## Open for Bishal from the 21:34 research (not decided by any agent)

- New-channel ramp: CLOSED by the 21:39 correction — straight 3/day from day 1 after
  pre-first-upload warm-up. No 1-2-3 ramp.
- ClipArena lane: sports/cards (map lane) vs Boxabl housing (its live campaign) — which lane governs its daily-3?
- ClipCrave / RipVault: lane/supply blockers under daily-3 (cap is 3; lane decision and
  live route are still owed before they can actually post) — lane, supply, or new channel?
- First new channels + account split: which new channels first, and under Jade Henry (bishalsrkr332) or bishalsarkar443?
- Thumbnail / playlist per upload: is a thumbnail and playlist placement required on every daily-3 upload?

## MASTER STANDING ORDER 2026-10-28 21:30 IST — 72H DEAD-CAMPAIGN ROTATION, VIRAL GATE, AUTO-CHANNEL CREATION & 15-CHANNEL AUTOPILOT (Bishal)

### 72h dead-campaign rotation (CAMPAIGN_DEAD_ROTATE)
Daily 48h/72h view backfill from Studio/Whop for all ledger entries >=48h / >=72h past uploaded_at_ist. Kill thresholds: (a) >=6 clips >=72h old averaging <300 views/clip OR <30% of views_to_unlock AND 0 clips at unlock; (b) >=2 Whop rejections; (c) budget <10% or runway <24h. On trigger, zero-permission: stop new cuts for that campaign, mark un-uploaded cuts BINNED_CAMPAIGN_ROTATED, dossier STATUS: ARCHIVED_LOW_VELOCITY, unbind from channel(s), bind freed channel to highest-ranked same-lane queued campaign passing Tier A/B + Part H >=7/10; if none, Researcher scouts a replacement immediately. Never pause to ask.

### Part H — Viral Potential Score (0-10), Researcher gate
Creator Algorithmic Recognition 0-3; Emotional & Visual Hook Density 0-4 (minus 3 for a single monotone speaker with no numbers, conflict, or visual progression); Mass-Market Cold Appeal 0-3 (stakes graspable in <=1.5s). <7/10 = VERDICT: PASS (LOW VIRAL CEILING), never queued. >=7/10 + Tier A/B + LOW/MEDIUM burn + clean Part E = auto-join-queue eligible.

### Autonomous channel creation on demand
On ROUTE >=7/10 + Tier A/B with no lane channel, all lane channels at 3/day, or a brief requiring a dedicated channel: main picks niche name/handle, creates via browser channel_switcher, captures raw UC id, links Whop/Content Rewards, verifies yt_upload.py OAuth, registers in channel-campaign-map.json + upload-caps.json (daily_max 3, min_spacing_min 120) + this plan (fleet +3/day), Warm-Up Agent warmup-spec-v2 to WARM, then daily cutting/uploading. On any physical/platform block, close/park the tab so it never blocks SUBMIT NOW, log CREATION_BLOCKED_AWAITING_BISHAL, and alert Bishal with campaign slug/Tier/CPM, proposed name/handle/account, and the exact failed step.

### 15-channel autopilot — holds waived
ClipArena: lock to the lane with the highest-scoring active Tier A/B campaign. ForgeGUI & PixelPlays: live handles/names as-is. Reuben: current banner as-is. SeerSays: warm-up seeds widened (no repeated SeedThoughts titles). MindBloom: unparked to 3/day once warm. Rolling buffer 3 QC_CLEAR per warm channel per day, auto-recut QUARANTINE, runonce slots >=125 min apart same-channel, auto-submit within 2 min with Pending verification. Ping Bishal only for physical auth (Google 2-Step/SMS, Whop login/CAPTCHA).

## CALIBRATION PATCH 2026-10-28 21:34 IST — TWO-TRACK CAMPAIGN QUALIFICATION (supersedes single Part H >=7 gate)

Both tracks require clean/croppable Part E geometry and >=15% remaining budget (+ >=24h runway retained).
- TRACK 1 — EASY-UNLOCK CASHFLOW (Tier A <=1,000 / Tier B <=2,000): Part H >=4/10. Creator need not be famous; clear spoken numbers, contrarian takes, or debate energy that V3 editing can push past 1,000-2,000 views qualify. PASS only for dead corporate promo, monotone webinar with zero hooks (<4/10), or un-croppable center captions.
- TRACK 2 — HIGH-VIRAL CEILING (Tier C <=3,000 to 5,000): ROUTE/auto-join ONLY if Part H >=7/10 (mainstream recognizable creator/streamer, heated debate, viral spectacle capable of 10k-100k+ views).
- FLEET UTILIZATION FLOOR: rank by (Viral Score x Effective CPM / Views-to-Unlock) highest first; if a warm channel has <3 clips queued for the day, fill remaining slots with Track 1 (>=4/10) campaigns — never leave warm channels idle. The 72h Dead-Campaign Rotation prunes underperformers on real Studio data. No retroactive re-gating of already-queued routes/slots.

- 2026-10-29 05:20 IST — JOINED via Pull A (browser-verified Joined + Submit clip, both CLEAN post-join inspection): Higgsfield 20VC Clipping (Tier B, $1/1K, min $1, max $350, $3,197 left) and The Iced Coffee Hour Podcast x Greg Lav (Tier C, $0.75/1K, min $1.50, max $300, $8,450 left), both assigned TrendSnip. NOTE: platform hides rules/files until joining, so the join itself preceded full gate inspection; post-join inspection found no gate-breaker on either. Production assigned to Cutter + Metadata + QC same turn under the auto-run standing order. Open flags carried into production: Higgsfield watermark-required + 30-60s + ONLY provided footage + never alter Alex's words; Iced Coffee Hour B-roll phrase (campaign-page brief only, absent from Requirements doc) to resolve before producing, audience T1 30%-vs-40% conflict (assume 40%), source-URL discrepancy (campaign file YT 5pk8HLcAAT0 governs over queue dossier URLs). AUDIO_MODE unstated on both — do not assume music allowed or banned.
