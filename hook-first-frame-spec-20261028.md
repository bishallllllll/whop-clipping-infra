# Hook / First-Frame Spec — REVISED 2026-10-28 (rewire)

Supersedes the hook portions of `quality-gate.md` and `clip-cutter-checklist.md`
for all new cuts. Originals preserved as `.bak-20261028-rewire` files; this
file does not overwrite them.

## Why this spec exists

There is NO automated face-at-t=1 check in `factory/batch_clip.py`,
`yt_upload.py`, or any QC file. Hook text burned 0–2s + a punch zoom only
guarantees text, not a face. The push-50 QC marked all 6 clips PASS while
recording clip 4 back-turned at t=1s (speaker never faces camera), clip 3
face half-cropped for the first 2s, and clip 2 helmet top cropped for the
first 2s. Under this spec all three are FAILs. A PASS-with-warts does not
exist for face failures.

## Mandatory human frame checklist (every clip, by the INDEPENDENT QC reviewer)

Extract frames at t=0, t=1, t=2, mid-clip, and payoff. Record each row in the
frame-review log (format in `qc-spec-20261028.md`). The reviewer watches the
finished render, not the source alone, and not QC frames alone — a full
frame sweep across the clip duration is required before delivery (house
rule: a builder's QC claim is never a substitute for a full review).

| Check | t=0 | t=1 | t=2 | Pass rule |
|---|---|---|---|---|
| Face visible, facing camera (person-speaking moments) | ☐ | ☐ | ☐ | Face must be fully in frame and facing camera at ALL THREE times. Back-turned at any of them = FAIL. |
| Face not half-cropped | ☐ | ☐ | ☐ | No half-face, no forehead/helmet-top-only crop at t=0/1/2. A crop that cuts the face = FAIL, even if the speaker is recognisable. |
| Hook text present + legible | — | ☐ | ☐ | 3–5 words, burned in the first 2s, legible at 9:16 on a phone-sized preview. |
| Hook text in safe zone | — | ☐ | ☐ | See safe-zone rule below. Text touching the top/bottom UI zones = FAIL. |
| Strongest moment opens mid-action | ☐ | — | — | No slow build, no intro, no title card before the moment. |

**Verdict rule:** any face row marked FAIL at t=0, t=1, or t=2 = clip FAIL.
Do not downgrade to "PASS with note", "minor crop", or "acceptable".
The clip is re-cut (different crop window / different moment) or binned.
Speaker position must be measured per segment (`crop_cx` or equivalent);
never trust a default centre crop — a centre crop has cut speakers in half
before, and a landscape-source punch-in crop has cut speakers out entirely.
Verify framing on extracted frames at hook, mid, and payoff, not on
caption/margin checks alone.

**Non-face moments (product, action, object):** the t=0/1/2 face rows are
marked N/A with a reason (e.g. "object-only unboxing moment, no speaker"),
and the substitute check applies: the subject (product / action) must be
fully in frame and in motion or mid-action at t=0/1/2. A static, empty, or
half-out-of-frame opening still FAILs.

## Hook text rules

- 3–5 words, stating the payoff or the curiosity gap. Unique across the
  whole batch AND across the channel's recent clips — custom drivers must
  enforce cross-batch hook uniqueness (a prior batch shipped 6/10 clips
  with the identical hook "He said what most pastors won't" because the
  driver bypassed the factory dedupe).
- Persistent top hook for the whole clip where the edit standard requires
  it; the first-2s burn is the minimum, not the whole job.
- Hook text ≠ hook. Text over a slow opening, a back-turned speaker, or a
  generic segment does not pass. The moment itself must be the hook.

## Safe-zone verification (OPEN ITEM — do not claim it closed)

Hook y=140 safe-zone verification is still open from the audit. Until it is
closed by a frame-verified test on a real device-sized preview:
- Keep hook text well inside the top third, clear of the top UI strip and
  the bottom caption/action strip.
- The QC reviewer checks legibility on a phone-sized preview, not only on
  a desktop frame dump, and records the preview size used.
- Any clip where hook text collides with platform UI in the preview = FAIL.

## Original-value check (Oct 2026 update, applied at hook time)

Before the frame checklist, the cutter answers in the manifest, in one line:
what does this clip ADD beyond the source segment — commentary/analysis,
story structure, or transformative edit? "Captions + zoom" is not an
answer. "Voice-over describing the action" is not an answer. If there is
no answer, the moment is not cut. Whop permission does not substitute for
this answer (see rewired plan §3.2).
