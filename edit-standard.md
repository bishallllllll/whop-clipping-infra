# EDIT STANDARD — Whop clipping (upgraded 2026-10-22, Bishal's order 12:32 IST)

Supersedes the old crop+caption template standard. Applies to every new cut in every lane.

## The standard
1. **Hook-first selection.** Pick the single strongest moment of the source and OPEN the clip on it, mid-action. No slow build, no context lead-in. Judge hook strength from the transcript: a surprising claim, a reaction, a reveal, a number, a conflict. The old pipeline "virality score" (segment length / extraction bonus / duration window) is a deterministic heuristic, NOT a quality judgment — it is no longer the selection basis.
2. **Text hook in the first 2 seconds.** Burn in one short line that states the payoff or the curiosity gap. It sits alongside burned-in subtitles, not instead of them.
3. **Punch-in zooms.** At least one clear punch-in on the hook moment and one on the payoff.
4. **Pacing.** A visual change (zoom or cut) every 2–3 seconds (target). The hard floor stays: no static stretch longer than ~5s. Factory punch-ins are a known gap — a clip that cannot meet the target on pacing scores accordingly.
5. **Escalation beat at 5–8s.** A turn, a stakes raise, or a specificity injection — not a plateau. Where the source moment allows, deliver it through edit choices (zoom pattern, caption emphasis); pure cuts cannot invent a beat the source doesn't have.
6. **End on the payoff.** Cut within ~1s after the payoff lands. No trailing dead air, no outro. (Exception: where a campaign mandates an end-card or end CTA — Bryan Oceans.com end-card, ClipArena brand card, Bobby end CTA — the mandated card replaces the clean ending; loop-back design does not apply there.)
7. **Hook carries into metadata.** Title and the first caption line carry the same hook (curiosity or payoff), not a generic description.
8. **Pre-upload VVSA pass.** Every clip runs `vvsa-checklist.md` before upload: first frame is the hook, 3–5 word burned hook text on frame 1, mute-readable, clean first line where the cut allows, no subscribe/hey-guys in the first 3s. Fail = hold for re-cut.
9. **MINIMUM+1 LENGTH (Bishal, 2026-10-25 19:29 IST).** Every new cut runs only the campaign's minimum required length + ~1s — e.g. a 20s minimum means a 21s clip. No padding beyond that. Where a campaign states no minimum, the cut still ends within ~1s after the payoff (item 6), never longer.
10. **BEST MOMENT IN THE FIRST 3 SECONDS (Bishal, 2026-10-25 19:29 IST).** The clip's single strongest moment itself — not just hook text over a slower opening — sits inside the first 3 seconds. This strengthens items 1–2: hook-first selection now means the payoff moment opens the clip, on screen, in the first 3s.

## Why (the numbers that forced this)
- 160 submissions / 30 days → 2.6K views total: ~16 views per clip, median 6, best 200. Zero clips cleared even the lowest 750-view payout minimum, so earnings were mathematically $0.
- Verified successful clippers average ~7,400 views per clip.
- Crop+caption template edits are the category YouTube's 1 Oct 2026 original-Shorts update deprioritises (low transformation). Hook-first edits + pattern interrupts are the fix within every live campaign's rules.

## ARCHITECTURAL REBUILD — Bishal's order 2026-10-28 19:34 IST (supersedes conflicting earlier rules)

**Roster:** Editor Planner chat archived — main owns factory-team-plan.md directly. Standalone Attention Psychologist chat archived — merged into QC Gate, now **QC & Retention Gate**, one gate, one verdict file (qc/verdict-<date>.json). No split-brain: a retention SEND BACK can never be a CLEAR.

**Inspection bundle (mandatory per final, Cutter):** <batch-dir>/inspect/<clip-id>/ with (a) keyframes t0.0s, t0.5s, t1.0s, t2.0s, t_mid, t_payoff, t_end_minus_0.2s; (b) <clip-id>-whisper.json (Whisper word-level transcript); (c) <clip-id>-audio.json (ffmpeg astats/ebur128 + silencedetect: speech onset <=0.10s, integrated LUFS, bed ducking delta, peak dB with no clipping >-0.1dB, dead-air gaps >0.15s). QC & Retention reads this bundle (sha256-verified against the final) instead of re-running Whisper/ffmpeg. Generator: factory/make_inspect_bundle.py. No bundle or hash mismatch = HOLD.

**Retention audit (inside QC & Retention, 4 zones):** 0-1s scroll-stop (hooked within 1.0s); 1-3s dual-layer lock-in (text + speech together, no word repetition, stakes/open loop); 3s-mid dopamine pacing (exact timestamps for monotony/dead air >0.15s); final beat (payoff delivered, snap-cut ~0.2s after final punch word, zero outro bleed, mandated end-cards excepted). Hook Score + Retention Score 1-10, flaw by timestamp, mandatory actions. Zero fluff: greeting/context/slow breath in first 1.5s = auto-reject + exact new start frame. SFX brief-compliant only, never over source-audio-only briefs.

**Manifest ban / Metadata sole authorship:** Cutter's manifest.json may contain ONLY file, sha256, campaign, source_url, source_start, source_end, burned_hook_text, payoff_quote (plus source_video_id and recut_of where applicable for duplicate gating). Cutter writes NO title, description, or tags. Metadata SEO is the SOLE author of title, description, tags, hashtags, caption, pinned_comment in metadata-pack-<date>.json, verified against the actual final + inspect bundle, never copied from a manifest draft. Dossier rules win over generic SEO.

**SETTLED TITLE POLICY:** Every Shorts title <=60 characters including required campaign tags/mentions in the title. If a brief forces a longer mandated element, cap the non-mandated hook portion to <=50 chars (per the 19:34 rebuild order). Title must truthfully reflect the spoken payoff in the final cut. No ships-as-cut 80-char exceptions. LOCKED 2026-10-28 hotfix (Bishal): non-mandated creative hook portion <=45 chars, total title <=60 chars. See V3 section below — this lock supersedes the earlier 50 vs 45 ambiguity.

**Duplicate rules (title matching BANNED):** Never use title similarity in moment_check, QC, or hook workers. Block only on (a) normalized transcript word-trigram cosine similarity >0.65 against submissions-ledger.json['entries'] or any DROPPED.md, or (b) same source video ID + overlapping timestamp window >3.0s, UNLESS flagged recut_of: <quarantined_file_sha256>. Per-clip scoping only. Hook worker verifies ledger under `entries` by video_id and file_sha256 only.

**Channel-ID keying:** upload-guard-log.json is ALWAYS queried by raw YouTube channel_id (UC...), never by slug. yt_upload.py guard history, workflow_doctor.py, and dashboard/check.py were patched 2026-10-28 to normalise legacy slug/display-name entries to raw IDs; unnormalisable entries are uncounted-with-a-note, never slug-matched. New guard entries write both `channel` (slug, legacy) and `channel_id` (raw ID).

**Dashboard (CORRECTED 2026-10-28, same day):** The rebuild order to compact check.py to <10KB was TRIED and REVERTED — stripping url/next/last, budget_asof/videos, page_totals, pipeline array/lanes, and vm checked_at broke the artifact schema and the feed failed twice (19:35, 19:40 ticks; dashboard stuck at the 19:31 snapshot). Required-field payload alone measures ~13.7KB even with videos empty, so <10KB needs an artifact schema change, which is Bishal's decision, not a check.py edit. check.py is back to the proven 14,000B trim (compact 15,436B on the restored run, 127B under the 15,563B cap — fragile, as before) with channel_id keying kept. The 5m -> 15m cron change stands and does cut token burn.

**Batch state:** Every batch dir contains batch-state.json with per-clip states CUTTING -> AWAITING_METADATA_AND_QC -> QUARANTINE_RECUT -> QC_CLEAR -> UPLOADED -> SUBMITTED_PENDING / BINNED. Each agent updates its key on write; pipeline_stall_check.py reads file state directly.

## Campaign-rule compatibility (checked 2026-10-22)
- Hooks are ALLOWED — no live brief bans text hooks, cold opens, punch-in zooms, or pattern interrupts. Bryan Loritts' brief REQUIRES a hook in the first 3 seconds.
- Briefs restrict SOURCE (CLASH: only their 4 provided videos) and CONTENT (CLASH: no swearing), not edit technique.
- A spoken commentary layer is the one element to check campaign-by-campaign before adding — not part of this standard until cleared per campaign.
- All other standing rules unchanged: campaign requirements checklist (tags/CTAs/bio links/pinned comments), upload caps + spacing guard in yt_upload.py, Drive-first backup, report every upload immediately with IST timestamp.


## V3 — ALGORITHMIC VIEW-VELOCITY ENGINE (Bishal order, 2026-10-28 hotfix)
Target: beat the YouTube Shorts 200-view seed test pool — targeting >110% APV (average percentage viewed, i.e. looped replays) and >72% Viewed-vs-Swiped-Away (VVSA). This V3 section supersedes conflicting earlier thresholds in this file (pause, static ceiling, duration, title hook cap). Earlier hook-first, VVSA, MINIMUM+1 principles remain, tightened as below.

### 4-Beat Micro-Retention Architecture
- **Beat 1 — 0.0s to 1.2s (Scroll-Stop & Frame-1 Visual Shock):** Speech onset <=0.08s. Frame 1 opens mid-statement on a high-tension claim, contrarian take, or visual action. Burned hook text (3–5 words max) appears at t0.0s and disappears by t2.2s.
- **Beat 2 — 1.2s to 3.5s (The Proof Beat / Receipt Rule):** Fixes the Kyle clip-02 6.22s failure. Every clip MUST deliver a concrete anchor (hard dollar figure, percentage, named entity, timestamp, or visual proof) before t3.5s. Zero throat-clearing or warm-up clauses allowed between t0.0s and t3.5s.
- **Beat 3 — 3.5s to Payoff (Micro-Pattern Interrupts & Breath Stripping):** Trim all internal speech pauses to <=0.12s (tightened from 0.15s), preserving natural word endings. Visual pattern interrupt every 1.8s–2.8s; hard static ceiling tightened from 5.0s to 3.8s. Alternate 1.0x base crop with 1.12x–1.18x dynamic punch-in on emphasis words, b-roll/screen-share cutaways (where allowed), or subtle SFX transitions (brief-compliant only).
- **Beat 4 — Payoff + Seamless Loop Bridge (The >110% APV Engine):** Fixes the MINIMUM+1 flatline trap. Target duration = max(campaign_min + 1.5s, 18s–26s sweet spot), never padded with dead air. Snap-cut 0.15s–0.25s after the final punch word — AND whenever the source allows, cut the ending on an incomplete connector or rhythmically bridge the final word back into the 0.0s hook phrase so the viewer loops into play #2 before registering the clip ended.

### Codified Framing, Dynamic Crop & Caption Safe-Zone Math
- **Speaker Eyes & Forehead Lock:** Speaker eyes within 28%–42% from the top edge (Y: 540px–800px on 1080x1920), and the top of the head never above 12% (Y: 230px) during 1.15x punch-in zooms (prevents forehead clipping).
- **Dynamic Lateral Tracking (Zero Static crop_cx on Moving Subjects):** Re-compute horizontal face center at minimum every 0.5s (or per scene/sentence cut) with smooth easing, so lateral movement never pushes the face outside the 30%–70% horizontal safe box.
- **Burned Hook Placement (t0.0s–t2.2s):** Centered at Y: 22%–28% (420px–540px) ONLY if speaker head top is below Y: 30%; if speaker head is high, shift burned hook to Y: 55%–62% above main captions — NEVER overlap the speaker's eyes or forehead (Kyle clip-03 v1 rule).
- **Main Captions Standard:** Lower-middle safe zone Y: 68%–76% (1300px–1460px) — clear of YouTube Shorts bottom title/channel UI below 1520px and right-rail icons past X: 920px. Base font size 56, active-word pop 78–84, max 2–3 words per line, high-contrast stroke + drop shadow, color-pop on numbers/power words, zero overlap with pre-burned source subtitles (Part E cover/crop rule).

### Locked Title Formula (V3)
Total len(title) <=60 chars (hard cap). Non-mandated creative hook portion <=45 chars, so mandatory campaign tags/mentions never push a title over 60. Title must pair a Specific Anchor (number, status, or contrarian claim) with an Open Loop, and must NOT duplicate the 3–5 word burned_hook_text on Frame 1 (3-way synergy: Title, Burned Hook, First Spoken Line).

## V4 — SALVAGE CRAFTED LAYER (Bishal order, 2026-11-01: demo approved 11:31 IST, fold ordered 11:36 IST)

Source: the salvage demo (Reuben, 5 rules, audiofix sha 7c82d23a, 43.466s) — Bishal: "These is good." V4 folds the demo's winning elements into the factory standard as a crafted layer ON TOP of V3, not a replacement. V3 beats, framing/caption math, title formula, caps, spacing, twin gates, campaign requirements, atomic submit, 30-min window, manifest ban, inspect bundle, and QC vocabulary all stand. Where V4 names a new rule, V4 governs; where V4 is silent, V3 governs.

### Scope and effective date (read first)
- V4 applies to NEW batches cut from the Nov 2 daily runs onward. Batches already cut and QC-verified under V3 — including Reuben batch-20261101 slots 2/3 and LedgerLens batch-20261101-jacob — ship on V3. Never re-cut a verified pack to retrofit V4.
- V4 does NOT adopt the demo's 43s duration. Duration stays V3: max(campaign_min + 1.5s, 18–26s). The five elements below apply WITHIN that duration.
- Renderer status (honest): no shipped renderer implements V4 elements yet — same standing gap as V3 dynamic crop. Cutter hand-builds V4 elements per batch until renderers catch up. A V4 batch's first clip gets Main frame review plus the V4 QC checks below before any ship.

### Element 1 — Splice hook (Beat 1, first 1.5s)
The opening hook (3–5 words) may be assembled from non-contiguous source words, spliced at word-level ASR timestamps with ~10ms crossfades, to state the clip's thesis as a conflict or extreme claim in the first 1.5s.
- TRUTHFULNESS GUARD (hard): every hook word must be a word the speaker actually said — no fabricated quote, no invented word. The assembled claim must not reverse or invent the speaker's meaning, and the clip's own body must deliver the context that makes the hook honest (thesis, not fabrication). A hook the body contradicts is a BIN, not a wart.
- Splice cleanliness: boundaries at clean word edges only; the spliced hook window, transcribed from the FINAL file, must return the intended hook words — garbled ASR (wrong words heard) is a QUARANTINE until re-cut.
- Trace: hook words mapped to source timestamps in the batch notes (same form as the demo: word [start,end) per word), so QC can verify each word without re-deriving it.

### Element 2 — Anomaly beat (Beat 1, opening 2s)
ONE visual oddity per clip, inside the opening 2 seconds, executed as a bizarre background zoom or B-roll oddity — NEVER as a false-fact caption mismatch. No caption lies to the viewer.
- Bounds (hard): at most 12 frames (0.4s). The speaker's face may leave frame ONLY inside those 12 frames and must be fully restored on the snap-back frame. Hook text stays legible throughout. One anomaly per clip, never repeated.
- QC: frame check at anomaly mid-frame (oddity visible) and at the snap-back frame (face restored, no lingering crop).

### Element 3 — Silence beat (Beat 3, before the reveal)
ONE designed 0.4s silence per clip, placed immediately before the withheld reveal — voice AND bed both zeroed in the window. This is the single exception to the Beat 3 pause ceiling (<=0.12s); every other pause in the clip still obeys it.
- Designed, not a dropout: the window is disclosed in batch notes with its timestamps, and QC measures it: window RMS at least 20dB below speech neighbours (demo reference: 0.00165 vs 0.02–0.045). An undisclosed quiet stretch is a dropout defect, not a beat.
- Placement bans: never inside the first 3s (proof-beat zone), never over the CTA window, never more than one per clip.

### Element 4 — CTA dual-layer opening (Beat 4 / mandated CTA windows)
No clean transition into the CTA. Where a campaign brief pins a CTA window (e.g. Reuben CTA2 last 11s, CTA1 full duration), the window itself NEVER moves earlier — but its first up to 4s may run dual-layer: the mandated CTA at small size above while climax pacing and conflict captions continue below, before the CTA goes full-size alone for the remainder of the window. Mandated CTA text, size, and total duration requirements still hold in full.
- Where a brief pins NO CTA window, the dual-layer opening may extend the CTA zone's opening by up to 4s on the same terms.
- Brief-pinned CTA windows are inviolable: a bleed that moves, shrinks, or replaces a mandated CTA element is a QUARANTINE.

### Element 5 — Hardened loop bridge (Beat 4)
V3's loop bridge ("whenever the source allows") becomes mandatory whenever the source supplies it: if the payoff ends on a connector word or an incomplete phrase, cut the final frame mid-breath on that connector ("becau—") so the loop resolves into the frame-0 hook. Where the source ends clean with no connector, the V3 snap-cut (0.15–0.25s after the final punch word) stands.
- Loop-tail survival (hard, from the demo's own defect): the tail audio must be present in the final file. Freeze the last frame (tpad) to cover the tail — NEVER truncate audio with -shortest. Tail presence is verified on the final file, not assumed from the design timeline.
- Sync: captions stay timed to the audio master. Video-leading-audio drift from frame quantization is a wart only up to 0.5s; beyond that, re-cut.

### Audio rules (promoted from demo lessons, hard)
- Mix chain: voice + ducked bed is sidechaincompress FOLLOWED BY amix (normalize=0) + limiter. sidechaincompress alone outputs only the compressed main input — shipping that as "the mix" drops the voice entirely (the demo's 10:4x defect, user-caught). Any mix stage that cannot show voice in the final file is rejected.
- Final-file verification (hard): audio is verified by transcribing the FINAL file, never from a pre-mix stem. A stem transcript is not evidence about the delivered file. Bedded-mix ASR returning zero segments is treated as "no speech in file" until proven otherwise by waveform/RMS evidence, not as a known ASR quirk.
- Caption width: phrase widths MEASURED (PIL, Liberation Sans Bold, 960px safe width), never estimated. Hook overflow past either frame edge is a QUARANTINE.

### V4 QC additions (QC & Retention Gate, alongside V3 gates)
Splice trace + hook-window final-file ASR match; anomaly bounds + snap-back frame check; silence designed + RMS-measured + disclosed; CTA dual-layer inside the brief window only; loop bridge present-or-clean-snap-cut + tail audio present in final file; mix chain attested + final-file transcription on record. Existing V3 gates (Proof Beat, Forehead/Eye Collision, speaker-in-frame with the 12-frame anomaly exception, twin gates, title formula) all still apply.
