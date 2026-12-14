# Higgsfield 20VC Clipping

- **Whop URL:** https://contentrewards.com/c/campaigns/1ccf8238-ca36-4ff3-a6d1-76956d865ada
- **Campaign ID:** 1ccf8238-ca36-4ff3-a6d1-76956d865ada
- **Category:** Podcasts
- **Status (Pull B, 2026-10-29 04:58 IST):** Accepting clips
- **Selected from:** Pull B public board pull (whop-public-inventory.json, 491 campaigns), 2026-10-29. Public data only; signed-in detail (Pull A) pending — see below.

## Part A — Economics (public, Pull B)

- YouTube: $1.00/1K, min $1.00, max $350.00
- Views-to-unlock (derived, ceil): **1,112** → **Tier B**
- Budget: $3,198 left of $4,000 (**80.0% remaining**)
- Creators on campaign: 231 (crowded — see production note)
- Files: 3, rules: count not shown, requirements: count not shown (contents join-gated, never from Pull B)
- Brief (public description): "Clip Alex Mashrabov on the 20VC podcast. Alex built Higgsfield, an AI video company. Find his best moments. You earn money for every view."

## Part B — Lane fit

- **Lane: podcasts → TrendSnip** (channel_id UCKH0lOphhN9ZXgMA7rTHAGw, lane "podcasts" per channel-campaign-map.json).
- No NO_MATCHING_CHANNEL flag: a warm podcast channel exists.
- Slot availability (<3 uploads today) is Main's join-time check, not a researcher claim.

## Part E — Source Footage Geometry (public material)

- Approved source identified publicly: the 20VC episode " $1BN ARR in 18 Months; The Untold Story of Higgsfield | Spending $4M Per Month on Models | Why Moats in AI are BS | Scaling a Content Team to 150 People with Alex Mashrabov" (published 2026-09-28, 69 min, YouTube video jszn8rFtxm4; also on Apple Podcasts).
- Geometry: seated 2-person podcast interview, front-facing, studio format — **EASY CROP** by format. No burned center captions evidenced on 20VC episodes (clean studio video).
- Single long episode, multi-moment (Bobby precedent: single-source campaigns ship). Frame-level burned-caption check remains with Cutter/QC.
- Audio: clean podcast speech. (AUDIO_MODE itself is brief-derived — see Part G.)

## Part F — Budget Velocity

- Effective Payout per 1,000 views: $1.00 × 0.9 = **$0.90**
- Max Payout Per Clip: $350.00 (cap, not unlock target)
- BURN_RISK: **LOW** — 80.0% remaining, Accepting, no death signals.
- Runway: ≥24h inferred from 80.0% remaining + Accepting status. Velocity UNVERIFIED from this pull (no spend history/dates in Pull B); Pull A confirms.
- Tier: B (1,112) → Track 1.

## Part G — Cutter & Metadata Execution Spec

- Top 3 hook angles (from public episode agenda):
  1. "$1B in 18 months — third-fastest ever, behind only OpenAI and Anthropic" (number receipt; Proof Beat candidate)
  2. "Burning $4M a month on AI models — genius or insanity?" (contrarian debate)
  3. "Sold his last company to Snap for $166M — then burned $10M before the pivot that saved Higgsfield" (comeback arc)
- Title: creative hook ≤45 chars, total ≤60 chars hard cap (Python len). Mandatory title tags/mentions: **UNVERIFIED — Pull A pending** (public description states no tags; do not invent @higgsfield/# tags).
- **AUDIO_MODE: UNVERIFIED** — brief silent in public material; never guessed. Pull A confirms (podcast speech suggests SOURCE_ONLY, but that is not a finding).
- Production notes: 231 creators are clipping this same episode — Cutter MUST pick non-obvious moments and run the transcript-level duplicate check against already-published clips (a benchmarks-gaming Short from this episode is already circulating publicly; do not twin it). Pick moments beyond the circulating clip.

## Part H — Viral Potential Score: 8/10

- Recognition 2/3: 20VC / Harry Stebbings is mainstream in tech/VC; Alex Mashrabov is a $1B AI CEO (niche-mainstream, not general-mainstream).
- Hook Density 4/4: $1B ARR in 18 months, $4M/month model burn, $166M Snap exit, $99/mo → $6M/yr customer, "AI moats are BS" debate, AI-labs-gaming-benchmarks confession.
- Cold Appeal 2/3: "$1B in 18 months" and "$4M a month" land as stakes within ~1.5s; slightly niche (AI/startup audience).
- Total 8/10 ≥ 4 → Track 1 PASS.

## VERDICT: ROUTE

- Track 1, Tier B, Part H 8/10, clean Part E (public-material), LOW burn, TrendSnip lane.
- Queue entry written to auto-join-queue.json (status READY_FOR_MAIN_AUTO_JOIN, recommended_channel_ids [UCKH0lOphhN9ZXgMA7rTHAGw]).
- **Pull A pending (Main, for this campaign only):** signed-in rules/files/requirements, min/max confirmation, joined-state check, mandatory tags/mentions, AUDIO_MODE. If Pull A reveals a gate-breaker, this ROUTE is downgraded/withdrawn the same turn and reported to Main.
- Source URLs: https://www.youtube.com/watch?v=jszn8rFtxm4 (20VC episode); https://podcasts.apple.com/us/podcast/20vc-%241bn-arr-in-18-months-the-untold-story/id958230465?i=1000791979678 (Apple Podcasts episode page).
