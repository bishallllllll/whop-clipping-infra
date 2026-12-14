# BEST EDIT QUALITY PLAN — Whop clipping (draft for Bishal's judgment, 2026-10-31)

## Starting point, stated plainly
No — the crop fix is not the best we can do. It is the single biggest proven defect, but best
quality is a rebuild of the edit itself, not one fix. Current bar: V3 spec (2026-10-28) targets
>110% APV and >72% VVSA, but shipped reality is metronome punch-zooms on single continuous
windows, one fixed crop per clip, one sine pad bed everywhere, and QC retention scores of 7/10.
Baseline that forced V3 (2026-10-22): 160 submissions / 30 days → 2.6K views, ~16/clip, median 6,
best 200, zero clips clearing even the 750-view minimum. Successful clippers average ~7,400/clip.
YouTube's 1 Oct 2026 original-Shorts update deprioritises low-transformation crop+caption
template edits. That is the category our current output sits in.

## 0. Measurement first — without it, "best" is faith
Per-clip views are currently unmeasured (only 15 of 334 ledger entries carry a views field, 9 days
stale). No quality plan is verifiable without a view loop.
- Pull per-clip views (Studio/Whop) on a fixed schedule: 24h, 72h, 7d after publish.
- Record against clip: campaign, channel, edit version (renderer + spec version), hook, moment type.
- Seed-test tracking: the 200-view pool is the first gate — a clip that fails it is a failed edit,
  not a failed campaign. Rotation and edit decisions read this file, not vibes.
- No edit change ships as "better" until its batch beats the previous batch's median on the same
  channel. Everything below is a hypothesis until the loop says otherwise.

## 1. Moment selection — the edit starts before the render
- One clip = one moment. The single strongest moment opens the clip, on screen, inside 3s — not
  hook text over a slow open (V3 items 1 + 10, still violated by windows that open on setup).
- Multi-moment assembly where the source allows: hook moment + proof + payoff may come from
  different timestamps, joined by HARD cuts only. A single continuous window is the fallback, not
  the default.
- Hard reject: any window containing a >1s stretch with no face in frame (except intentional
  B-roll) is not a candidate window — pick another moment or another angle. This is the
  elon-three lesson generalised: faceless blur is not a clip.
- Proof beat before 3.5s stays (number, name, dollar figure, visual proof). Zero throat-clearing
  between 0.0s and 3.5s. Pauses trimmed to ≤0.12s, word endings preserved.

## 2. Visual — speaker-following crop, hard cuts only
- Speaker-following crop: face centre re-computed at least every 0.5s (V3 already mandates this;
  renderers never implemented it). Crop switches are HARD jumps at sentence boundaries.
  Never a smooth pan or zoom ramp — a smooth move reads exactly like the "blend" look.
- Eyes 28–42% from top, head top never above 12% under punch-in. Face inside the 30–70%
  horizontal safe box at every sampled frame, not just at t0.
- Punch-ins on emphasis words only — not a metronome every 2.5s. The current metronome is part
  of why clips feel templated: the picture pulses on a timer whether the speech earns it or not.
- B-roll / cutaway inserts where the source allows (product, home, factory, reaction shots),
  cut in on speech beats, never as filler wallpaper. Single-window talking heads with no cutaway
  are the lowest-transformation form and the first thing to upgrade.
- Zero dissolves, zero crossfades, zero blur transitions, anywhere, in any renderer. Hard cuts
  only — this is now a lint rule on render code, not a preference.

## 3. Captions — keep the approved demo, resolve one open question by test
- Approved by Bishal 2026-10-25 ("now these is good"): persistent top hook, one-word-at-a-time
  bold captions, hard cuts, proof punch-in, b-roll, outro with song forward. Cool variant: ALL
  CAPS, one yellow keyword per phrase, spoken-word size pop, no karaoke inversion.
- Caption spec locked: lower-middle safe zone Y 68–76%, base size 56, active-word pop 78–84,
  max 2–3 words per line, high-contrast stroke + shadow, colour-pop on numbers/power words,
  zero overlap with pre-burned source subtitles (check the source segment first; double-caption
  layers are a known shipped defect class).
- Open question, decided by data not debate: V3 says the burned hook disappears by t2.2s; the
  approved demo and the Boxabl renderer keep it persistent all clip. Next pilot batch runs both
  (same moments, hook persistence as the only variable) and the view loop picks the winner.

## 4. Audio — voice first, beds earn their place
- Voice is the product. Final mix transcribed before delivery (elite audio bug lesson: a good
  voice bed does not prove a good mix — voice dropped after 6s on a delivered demo).
- No default bed. The same synthesized sine pad on every clip is sonic sameness — part of why
  clips "blend" together. Bed only where the brief allows AND the moment needs energy, and vary
  it by campaign/moment. Where a brief mandates source-audio-only, no bed, no SFX, ever.
- Real SFX on cuts and punches where brief-compliant (not the pad pretending to be sound
  design). Silence trimming ≤0.12s. Peak never above −0.1dB.
- Audio-by-ear spot check becomes an owned QC step (currently an unowned gap on every batch).

## 5. Packaging — stop the template blend
- One template across every campaign is why the feed reads as one indistinguishable mass.
  Per-lane identity: hook treatment, caption accent, and end treatment vary by lane (sermon,
  finance, faith, product, sports/cards) inside campaign rules. Same quality bar, different face.
- Hook uniqueness enforced across a batch (known defect: 6/10 clips in one batch sharing one
  identical hook). No batch ships with a repeated opener.

## 6. QC — the bar for "best" is 9+, and it is measured on dense frames
- Speaker-in-frame gate: no >1s stretch without a face except intentional B-roll. Fail = recut,
  not a wart note.
- Dense-frame sweep: every ≤1s across the clip, not 7 keyframes. Keyframes miss the exact
  stretches that fail (elon-three's blur sat between keyframes).
- Retention bar: hook 9+ / retention 9+ to earn the "best" tier. 7/10 (current Boxabl trio) is
  ship-acceptable, not best. Anything below 8 gets a mandatory action list, not a pass-with-wart.
- Main's own full review before upload stays (2026-10-25 rule). Bishal judges the pilot demo
  before rollout, same as the Oct 25 demo process — no silent spec change across all lanes.

## 7. Rollout — pilot, then lanes
- Phase 0 (this week): view-pull loop live; renderer lint (no dissolves/pans) across all
  batch renderers.
- Phase 1: speaker-following crop + caption spec alignment in the Boxabl renderer; pilot = one
  fresh batch re-rendered to the new spec, demoed to Bishal for judgment before any ship.
  The queued sixty-k / one-house-minute trio ships on the CURRENT spec (they are already
  QC_CLEAR; holding them for a renderer rebuild would miss their slots).
- Phase 2: multi-moment assembly + b-roll inserts on one lane; A/B hook persistence + bed vs
  no-bed, decided by the view loop.
- Phase 3: winning spec becomes the new standard across lanes; per-lane identity applied.
  STATUS 2026-11-01: Phase 3 PARTIALLY EXECUTED via the salvage demo, not the Phase 1 pilot. Bishal approved the salvage demo (audiofix, 11:31 IST) and ordered the fold (11:36 IST). V4 crafted layer appended to edit-standard.md (splice hook, anomaly beat, silence beat, CTA dual-layer, hardened loop bridge, audio rules). Scope: new batches from Nov 2 runs; V3-verified backlog ships on V3. Renderer implementation of V4 elements still owed (hand-built per batch until then). Phase 1 speaker-following crop + Phase 2 multi-moment/A-B remain open engineering items, NOT superseded by V4.
- Untouched by all of this: caps + spacing, twin gates, campaign requirements, atomic submit,
  30-min window. Quality work never weakens the shipping discipline.

## Decisions needed from Bishal
1. Approve this direction (pilot + measurement loop) or redirect it.
2. Judge the Phase 1 pilot demo before rollout (same as Oct 25).
3. Shipped clips: leave as-is (re-post only on his explicit call per clip). Nothing already
   Pending gets re-rendered on this plan's authority.
