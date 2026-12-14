# Batch handoff checklist — Whop factory (Bishal's fix order, 2026-10-28)

Root cause of the 2026-10-28 Experiment 1 stall: main assigned the Cutter and
assumed the Cutter → Metadata → QC handoffs would happen on their own.
They do not. A side chat only moves when it is explicitly assigned.
Batch-1 cuts sat finished from ~15:20 IST with no QC verdict and no Metadata
pack, because neither assignment had ever been sent. Nothing woke main about
it, because no scheduled job watches the QC/metadata queues.

## The rule (non-negotiable from now on)

A batch is NOT "in flight" until ALL of these assignments have been sent
by main, each with a returned submission receipt:

1. Clip Cutter — cut assignment (campaign, channel, source, moments, spec).
2. Metadata SEO — metadata pack assignment (same batch, same clips).
3. QC Gate — QC verdict assignment (same batch, same clips).

Main sends all three at batch start. Sequential "I'll assign QC later" is
banned — later never comes, and silence looks exactly like work in progress.

## Stage gates (in order, no skipping)

Researcher (vet + dossier) → Warm-Up gate (new channels only) →
Cutter → Metadata SEO → QC Gate → MAIN full frame review →
MAIN upload → MAIN submit (within 20 min, inside the 30-min window).

No stage is skipped because a previous stage "looked fine". A Cutter
draft title/tag set is NOT a Metadata pack. Cutter frame notes are NOT a
QC verdict.

## Verdicts and packs live on disk, not just in chat

Chat posts are how agents talk; files are how stalls get detected.
From now on every stage delivery also writes a file in the batch dir:

- QC Gate: `qc/verdict-<date>.json` — one entry per clip: file, verdict
  (CLEAR / WARN / QUARANTINE), reason, frame times, check results.
  Chat post still required; the file is what the detector reads.
- Metadata SEO: `metadata-pack-<date>.json` — one pack per clip: title,
  description, tags, pinned comment, disclosures. Chat post still required.
- Clip Cutter: `manifest.json` (already the convention) + finals + transcripts.

## Delivery notification — the hole that bit twice (2026-10-28 17:51)

Assigning all three stages at batch start fixed the batch-1 stall, but
NOT the second stall: the clip-03 re-cut landed 17:21 and sat 30 min with
no QC verdict, because QC had explicitly said "send me the word when the
cutter has actually dropped the new final" — and nobody sent it. Cutter
delivering files is NOT a notification to QC. Side chats cannot see each
other's deliveries; only main bridges them.

SUPERSEDED 2026-10-28 ~17:56 by Bishal's order below: main is OUT of the
bridge entirely. Agents coordinate between themselves; main only
uploads/submits on QC CLEAR and reports to Bishal.

## The new model (Bishal's order, 2026-10-28 ~17:56) — MAIN SUBMIT + REPORT ONLY

Main was the issue: main as bridge AND judge stalled every handoff.
New model: the agents own the pipeline end to end and coordinate between
themselves; main does not sequence, forward-gate, frame-review, or
arbitrate.

- Cutter: delivery files + manifest + handoff note in the batch dir ARE
  the trigger, and Cutter sends its delivery notice directly to the
  Metadata and QC chats. On QC QUARANTINE, Cutter re-cuts per QC's written
  instruction or bins, on QC's word alone.
- Metadata: packs triggered by Cutter delivery files; confirm/revise
  packs against ACTUAL finals; send confirmations to QC directly.
- QC: verdicts triggered by Cutter delivery files; verdicts are
  SELF-RESOLVING — CLEAR = ready for main to upload + submit,
  WARN ends in QC's own accept-or-bin decision with reasons (no "main
  decides" residuals), QUARANTINE carries re-cut instructions to Cutter.
- Main: on QC CLEAR, upload + submit inside the window, then report to
  Bishal. Nothing else. No frame-review gate, no arbitration, no holding
  clips for main's verdict.

## Stall detection

`pipeline_stall_check.py` (same dir as this file) scans every
`*/batch-*/` dir and reports, per batch: cuts done, QC verdict file
present/absent, metadata pack file present/absent, finals age.
Main runs it on every scheduled tick that reaches main chat until all
in-flight batches are CLEAR — it is the replacement for assuming a
handoff happened. A batch with finals older than 60 minutes and no QC
verdict file is a STALL: main chases the assignment the same day, and
tells Bishal if the chase fails.

## ARCHITECTURAL REBUILD — Bishal's order 2026-10-28 19:34 IST

**Roster change:** Editor Planner archived (main owns factory-team-plan.md). Standalone Psychologist archived and merged into QC Gate, now **QC & Retention Gate**. A batch is in flight when Cutter + Metadata + QC & Retention assignments are ALL sent with receipts at batch start. Cutter delivery files trigger Metadata + QC & Retention directly; main does not bridge, sequence, or arbitrate — main uploads + submits on QC CLEAR (or QC WARN self-resolved ACCEPT) inside the window and reports to Bishal.

**New pipeline order:** Researcher (vet + dossier) → Warm-Up gate (new channels only) → Cutter (final + inspect bundle + restricted manifest) → Metadata pack (sole author, <=60 title) → QC & Retention verdict (correctness + 4-zone retention in ONE file, reading the inspect bundle hash-verified) → main upload (guard by raw channel_id) → main browser submit ≤20 min inside the 30-min window → verified Pending → ledger (entries key) → trigger to submitted/.

**Stage deliveries on disk (all required):**
- Cutter: finals + manifest.json (restricted fields only) + <batch>/inspect/<clip-id>/ bundle (keyframes, whisper json, audio json, bundle.json with sha256).
- Metadata: metadata-pack-<date>.json (sole author; title <=60, non-mandated hook portion <=50 per rebuild order, aim <=45 per the 19:39 note until confirmed — see edit-standard.md).
- QC & Retention: qc/verdict-<date>.json — one entry per clip with correctness + Hook/Retention scores + timestamp flaws + mandatory actions + final verdict CLEAR / WARN (self-resolved) / QUARANTINE (per-clip only). A retention SEND BACK is never a CLEAR.
- All stages: batch-state.json updated on every stage change (CUTTING -> AWAITING_METADATA_AND_QC -> QUARANTINE_RECUT -> QC_CLEAR -> UPLOADED -> SUBMITTED_PENDING / BINNED).

**Duplicate gates (title matching banned):** moment_check, transcript_twin_gate, QC, and hook workers block only on trigram-cosine >0.65 or source-overlap >3.0s (unless recut_of). Ledger lookups are ledger['entries'][video_id] (+ file_sha256 where available), never top-level, never by title.

**Pre-rebuild clips:** Already-QC-passed / already-shipped clips keep their verdicts (no retro-blocking). A pre-rebuild final already verdicted does not need a retroactive inspect bundle to use an already-armed slot, but any NEW final rendered after the rebuild does. Revised packs for already-shipped clips are moot — never re-upload a shipped clip on a revised pack.

## What "fixed" means

The system is fixed when: (a) every in-flight batch has all three
assignments sent, (b) every delivered verdict/pack exists as a file the
detector can see, and (c) the detector runs on main's ticks and flags
stalls before Bishal has to. Anything less is the old system with new
wording.
