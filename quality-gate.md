# Quality Gate — Whop Clipping Production (2026-10-24)

Standing gate for every clip before upload. Two layers: a **hard gate** (any failure = do not upload) and a **100-point scorecard** (score decides ship / hold / bin). Built under the Master Prompt (Decision F: no quota-filling with weak clips; volume ceiling ~42–45 eligible clips/day during the 7-day sermon experiment).

## Hard gate — ALL must pass, no exceptions

1. **Originality / reused-content:** the edit must be materially transformative vs the source and vs every other clip we have published — different moment OR materially different cut (hook, structure, pacing, on-screen text, zoom/cut pattern). Never the same or near-identical video on two channels. YouTube's reused-content policy applies even with creator permission; the 1 Oct 2026 update deprioritises aggregation/re-uploads without significant changes.
2. **Campaign compliance:** every item on `campaign-requirements-checklist.md` for that campaign verified for THIS clip — bio link, required tags/mentions/CTAs in caption AND description, pinned comment, disclosure toggles (paid partnership + AI label where applicable), community joins, pre-approvals, geo gates (Tier-1 audience % where the campaign demands it).
3. **Budget gate:** campaign is live and accepting with budget remaining per the latest `campaign_budget_check.py` run. Dead / paused / $0 = no production (yt_upload.py BUDGET_BLOCK enforces this in code).
4. **Channel fit:** the clip's niche matches the channel's lane in `channel-campaign-map.json`. No parking finished clips behind a capped channel while a same-lane channel has room.
5. **No duplicates:** title + source segment checked against `submit-outbox/submitted/`, the guard log, and the ledger (`entries` key) before upload. One upload → one submission.
6. **Source legality:** footage comes only from the campaign's permitted source(s) (e.g. Bobby: the single permitted video only).

## Scorecard — 100 points

| Criterion | Points | What earns them |
|---|---|---|
| Hook strength (first 2s) | 30 | Strongest moment opens mid-action; burned-in text hook visible in first 2s; no slow build, no intro |
| Payoff clarity | 20 | One clear payoff moment; clip ends within ~1s after it; no trailing dead air |
| Pacing / visual change | 15 | Zoom or cut every 3–5s; punch-ins on hook and payoff |
| Title + first caption line | 15 | Title carries the hook; first caption line repeats/extends it; campaign-required tags present |
| Moment distinctiveness | 10 | Moment is not a generic segment — specific claim, story beat, or reaction a viewer would share |
| Technical quality | 10 | 1080p H.264, captions legible, audio clean, correct aspect (9:16 Shorts) |

**Thresholds:** ≥70 ship · 55–69 hold for re-cut (hook-first pass) · <55 bin. During the sermon experiment, Arm B clips are re-cuts of lower-scored moments and must reach ≥70 after the re-cut to ship.

## VVSA QC pass — pre-upload (adopted 2026-10-25 from viral-youtube-shorts)

After the scorecard, before upload, every clip runs `vvsa-checklist.md`:
first frame is the hook, 3–5 word burned hook text on frame 1, mute-readable,
clean first line where the cut allows, escalation beat at 5–8s where the
moment allows, pacing target every 2–3s (floor: no static stretch >~5s).
Fail any first-3s item = hold for re-cut, same as a scorecard hold.
Exceptions (campaign requirements outrank the skill): loop-back design
does NOT apply where a campaign mandates an end-card or end CTA (Bryan,
ClipArena, Bobby); the skill's long-form funnel and monetization items are
not part of this pass. Length is a soft flag only — never cut a moment
mid-payoff to hit 30–45s. Open items carried from the audit: hook y=140
(top) vs the skill's middle-third safe-zone rule (verify against real
Shorts UI before moving hooks); VVSA availability via the Analytics API
path (unverified — probe wiring pending).

## Enforcement notes

- The old pipeline "virality score" (segment length/extraction heuristic) is NOT a selection basis — it was demoted 2026-10-22 when the hook-first edit standard (`edit-standard.md`) became standing.
- Caps in `upload-caps.json` are enforced by yt_upload.py in code; the quality gate sits BEFORE the cap check — a capped slot is never a reason to lower the score threshold.
- Any clip that fails the hard gate is logged with the failing item, not silently dropped.
