# Metadata Spec — REVISED 2026-10-28 (rewire, per clip, not per batch)

Revised version of `metadata-templates-20261027.md` (original preserved as
`metadata-templates-20261027.md.bak-20261028-rewire`). This file does not
overwrite the original.

## The defect this fixes

Whole batches shipped identical tag sets (Boxabl: 3 tags × 6 clips; Bryan:
7 tags × 8 clips). 0 of 31 sampled titles contain #Shorts. Descriptions are
not keyword-first. `yt_upload.py` accepts `--tags` but `verify_video()`
never reads tags back — the Oct 24 silent-drop lesson is still unaddressed
in code. Until code is fixed, the read-back below is a mandatory manual
step. Tags have a minimal role in discovery per YouTube Help summaries —
do not over-invest in tags at the expense of title/description wording,
which carry classification and search. That priority order matters: title
first, description second, tags third.

## Per-clip rules (every clip gets its own metadata; batch copy-paste = defect)

### Title
- Keyword-front: the clip's main keyword / claim in the first words.
- ≤60 characters (hard cap in this spec; count it, do not estimate).
- One topic only. No second topic smuggled in after a dash or a slash.
- No empty title — `yt_upload.py` currently allows an empty title; this
  spec forbids it regardless of what the tool permits.
- Mirror the creator's / moment's proven language where research exists;
  do not invent keyword language for audience-less channels (metadata
  carries nearly the whole fit score there).

### Description
- Line 1: keyword-first — the clip's keyword + claim, before any CTA,
  credit, or boilerplate.
- Then, in order: required CTA (verbatim from the campaign dossier),
  required tags/mentions (e.g. @watchoceans for Bobby, @boxabl for Boxabl,
  @IconicDropsOfficial + #mrpa for Mr. Pa), then supporting lines.
- Hashtags: include #Shorts on every clip (0/31 sampled titles had it —
  the gap is systemic, fix it per clip), plus campaign-required hashtags
  first, then 2–4 clip-specific hashtags mirroring the moment. Hashtag
  stuffing (a wall of generic tags) is a defect.
- Campaign-required items must appear in caption AND description where
  the dossier requires both. A dossier item present in only one place
  is a FAIL at QC.

### Tags (via yt_upload.py --tags)
- 8–12 tags per clip where the playbook applies (Mr. Pa dossier pattern);
  for other campaigns, a per-clip set of the same order, never a batch set.
- Each tag must mirror THAT clip's moment / creator language (the specific
  claim, name, or phrase in the cut). No commas inside tags (tool rule).
- Identical tag sets across a batch = QC FAIL and a re-metadata, even if
  every other check passes.

### Category
- `yt_upload.py` hardcodes categoryId 22 for all lanes. This spec flags
  it as a known defect: do not claim category is lane-correct until the
  code change lands (Bishal decision, reconciliation file). Record the
  category used per clip in the metadata log so the fix can be audited.

### Thumbnail
- Thumbnails have NO effect in the Shorts feed (only the frame from the
  video is selectable there); they matter on channel / search / Home
  surfaces. The normal flow currently has no thumbnail path — that is a
  gap for search surfaces, not a feed defect. Where a thumbnail is set,
  record it; where it is not, record "none (feed frame applies)" — do not
  claim a thumbnail exists that was never set.

## Post-upload read-back verification (MANDATORY, every clip)

After upload, before submit, the uploader reads back via the authenticated
API (videos.list) and/or Studio and records:

1. Title as stored (character-for-character vs manifest).
2. Description as stored (first line + CTA + hashtags present?).
3. Tags as stored (count + list vs manifest). **Tags are NOT publicly
   visible via API — never claim tags were read from a public YouTube
   page.** If the authenticated read-back cannot return tags, record
   "tags read-back unavailable via this path" and re-verify in Studio;
   do NOT mark tags verified on an unverified path.
4. Privacy, processing state, and categoryId as stored.

Any mismatch = STOP the submit, fix, re-verify. A silent tag/description
drop that reaches Whop is a metadata failure, not a rounding error.
Record the read-back in the clip's metadata log row:
`video_id | title_ok | desc_ok | tags_ok_or_unavailable | category | thumbnail | verifier | timestamp_ist`.
The verifier must not be the cutter (see QC spec).
