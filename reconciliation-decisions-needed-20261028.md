# Reconciliation Note — Map vs Caps vs Staging Contradictions (2026-10-28)

**Status: DECISIONS NEEDED. Nothing here is resolved.** Live files were
NOT edited. Where a proposed alignment exists, it is in
`upload-caps-proposed-20261028.json` (PROPOSED ONLY, no effect until
approved) and in the "proposed alignment" line of each item — a
proposal is not a decision, and no clip ships on a proposal.

## 1. ClipArena Boxabl trio vs sports/cards lock
- **Map (channels.clip­arena):** lane sports/cards ONLY, "Boxabl removed
  from ClipArena", "posts NOTHING until a fresh, active funded
  sports/cards campaign is mapped".
- **Map (campaigns.boxabl-official):** assigned [cliphustle] with a
  2026-10-28 Retention-First note "ClipHustle exclusive", but its notes
  still record "ClipArena brought back for Boxabl (Bishal) alongside
  ClipHustle" (2026-10-25) — stale history sitting next to the lock.
- **Staging:** `cliparena/batch-20261024-boxabl-official/` holds a
  Boxabl clip + manifest + a HOLD-celebrity-only-20261025 note.
- **DECISION NEEDED:** confirm the trio stays HELD (never ships as
  Boxabl on ClipArena) or is deleted/archived, and confirm whether
  the 2026-10-25 "brought back" note is struck from the map.
  Proposed alignment: trio stays HELD, map history note struck on
  approval — NOT done here.

## 2. BILF routing — TrendSnip vs ClipHustle
- **Map (campaigns.bilf-podcast):** assigned [trendsnip] only.
- **Standing order (2026-10-27):** "BILF routed to ClipHustle, approved
  source only (Akon EiGykNWhhN0; backstage cuts dead)".
- **Staging:** both `trendsnip/batch-20261026-bilf` and
  `cliphustle/batch-20261027-bilf-push50/` exist (the latter with
  bilf-beyonce / bilf-prison / bilf-million cuts + manifest + moment
  check).
- **DECISION NEEDED:** single home for BILF (TrendSnip per map, or
  ClipHustle per the later order), and disposition of the other
  channel's staged stock. No BILF clip ships until this lands —
  shipping on both channels risks the same-file / same-moment
  duplicate class that already cost a Kyle twin.

## 3. MindBloom cap — map note vs caps file vs warm-up protocol
- **Map (channels.mindbloom note):** "Parked at cap 0 (Decision C)".
- **Caps file:** mindbloom daily_max 3 (note: "Previous: 0",
  2026-10-27 21:39 correction: 3/day for ALL clipping channels).
- **Warm-up protocol:** "NO LONGER PAUSED. Cap restored to 3/day;
  first 3 gated on the diagnosis-fixed lane/metadata plan".
- **DECISION NEEDED:** confirm MindBloom is live at 3/day (caps file
  + warm-up protocol agree; map note is stale) and strike or correct
  the map note — or confirm a re-park. Proposed alignment: 3/day
  stands, map note corrected on approval — NOT done here. Either way,
  MindBloom's first 3 stay gated on a fixed lane/metadata plan, not
  on the cap alone.

## 4. Gated / verify campaigns holding cap-3 assignments they cannot ship
- ForgeGUI (LootLocker/ForgeGUI Clips): status gated — 40%+ Tier 1 +
  demographics sharing required; production waits on the gate.
- Bucket Golf (PixelPlays): status gated — dedicated Bucket Golf fan
  page mandatory (new account, approved pfp, bio requirements).
- It's Personal (TrendSnip): status gated — 3,000+ followers +
  60-day-old account; registry also lists ClipCrave as the later lane.
- Gym Molly (Reuben channel): status verify — dedicated pages +
  all-platform posting to confirm.
- All four channels sit at daily_max 3 in the caps file. Cap ≠
  permission: a cap-3 channel with a gated campaign ships 0 until
  its gate clears.
- **DECISION NEEDED (per campaign):** gate cleared (with evidence) or
  ready-queue-only confirmed, and for It's Personal, which channel
  is the home (TrendSnip vs ClipCrave).

## 5. Fortnite cap 3 unusable (token auth pending)
- **Map:** fortnite-money-roll assigned [fortnite-money-roll-clips],
  status joined, but "PARK - thin budget + crowded" in earlier notes
  and token auth pending per the audit.
- **Caps file:** daily_max 3.
- **DECISION NEEDED:** re-auth / token decision, or confirm Fortnite
  stays parked at 0 effective shipments despite cap 3. Cap 3 with no
  usable token is a paper number.

## 6. ClipCrave + RipVault hard freeze vs warm-up scope language
- **Caps file:** both daily_max 0 (HARD FREEZE 2026-10-28 until a live
  campaign + lane/route are assigned).
- **Warm-up protocol:** both "IN SCOPE at cap 3/day" for tracking
  (a scope statement, not a cap statement) — easily misread as cap 3.
- **DECISION NEEDED:** lane + route for ClipCrave, route for RipVault.
  Until then: 0 shipments, BLOCKED warm-up status, weekly report —
  never off-lane filler. (This is a restatement of the freeze, not a
  new proposal.)

## 7. yt_upload.py defects requiring a code decision (NOT fixed here)
- verify_video() never reads tags back (Oct 24 silent-drop lesson).
- Empty title allowed; no CTA/hashtag validation; categoryId hardcoded
  22 for all lanes; no thumbnail path in normal flow; --ignore-guard
  bypass exists; moment_check + transcript_twin_gate not wired in;
  descriptions rules cover only 6 campaigns.
- **DECISION NEEDED:** approve a yt_upload.py change set wiring the
  duplicate gates + read-back + title/CTA validation (backup first,
  as with the 2026-10-28 forensic backup). This rewire deliberately
  did not touch the code.

## 8. Dossier gaps blocking the cutter STOP rule
- Missing dossiers (9 of 18 assigned campaigns): Kyle, Reuben, Don,
  ForgeGUI, Bucket Golf, Gym Molly, It's Personal, Fortnite, Arena Club.
- Bryan dossier: minimum length UNVERIFIED, CTA wording UNVERIFIED
  (do not copy Bobby's @watchoceans wording).
- Mr. Pa dossier: no stated minimum (target = shortest proven winner
  ~11s, per its dossier — not an invented minimum).
- **DECISION NEEDED:** dossier build order + who closes Bryan's two
  gaps before any Bryan batch. Cutter STOP rule applies to all nine
  missing dossiers until built.

## 9. Submit-throughput decision (the arithmetic in rewired plan §7)
- 45/day cap vs single-threaded main submits at a 20-min SLA inside a
  30-min window is arithmetically unachievable; Oct 28 shipped 0.
- **DECISION NEEDED:** (a) accept a 6–10/day planning rate (GUESS,
  to be replaced by a measured rate) with priority order SeerSays →
  Founder Codex → TrendSnip → Blind Box Hunt → rest; OR (b) authorise
  a second submitter / parallel-submit workflow; OR (c) narrow to
  fewer channels/day at full depth. This plan assumes (a) until told
  otherwise — it does not assume (b) or (c).

## 10. Ledger undercount (record, not a decision to edit by hand)
- Ledger 308 entries vs Whop 339 (undercount 45; Pending off by 44);
  ~47 fragmented campaign spellings; 83/308 entries lack titles.
- **No hand-edit of the ledger is proposed here.** Reconciliation
  must come from a browser-verified Whop sweep (main agent, Pending
  cards seen), not from inference — per the no-reverts-on-inference
  rule. Until then, all duplicate checks must use moment + transcript
  gates, not title or ledger-count alone.
