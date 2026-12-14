# Boxabl Official — 12-clip plan + execution workflow (2026-10-25 20:45 IST)
Supersedes the 8-clip first-wave plan for a FRESH cap day. Today (Oct 25) is already used: ClipHustle 1, ClipArena 3 — so today can only take 8 more. This 12-clip plan = 6 + 6, a full cap day for both channels, no other uploads on those channels that day.

## The 12 clips (distinct moments — never the same moment on both channels)
Sources are Doc-verified (Google Docs, 2026-10-25). Airrack (7rX5cPQrx_s) is HELD: listed in the Doc but not returned by the Data API — do not cut from it until yt-dlp / a live check proves the video still exists. That is why 7 verified sources carry 12 clips (5 sources used twice, different moments each time).

### ClipHustle — 6
1. CH-01 — Enes Yilmazer / Elon — 8JMrfSFQdpo, "Inside Elon Musk's Famous $50,000 Tiny Home" — Moment A: house unfolding / fast-build payoff — Hook (persistent): "This $50K Tiny House Can Be Built THIS FAST?!" — 11–13s
2. CH-02 — FaZe Rug — uu5aORByttg, "Visiting Elon Musk's $50,000 Tiny Home!" — Moment A: hidden-feature reaction — Hook: "FaZe Rug Found Something WILD in the $50K House" — 13–17s
3. CH-03 — Graham Stephan — 0Cdqs2Q1Vis, "Touring Elon Musk's $50,000 Tiny Home" — Moment A: first reaction + whole-home wide — Hook: "Touring Elon Musk's $50,000 Tiny Home" — 11–15s
4. CH-04 — Orkun Isitmak — eS-fnedN2yI (Doc-corrected ID), Elon Musk's box house tour — Moment A: strongest tour reaction — Hook: "Orkun Tours Elon's $50K Box House" — 11–15s
5. CH-05 — 808 — 5Lo54Lx7MCU, folding house in 48 minutes — Moment A: fold/unfold beat — Hook: "This Folding House Goes Up in Minutes" — 11–15s
6. CH-06 — Ellie in Space — KrahQlLAz44, "BOXABL debuts *NEW* 2-STORY DESIGN" — Moment A: 2-story reveal — Hook: "Boxabl's NEW 2-Story Design" — 11–15s

### ClipArena — 6 (all different moments from ClipHustle's)
7. CA-01 — Enes Yilmazer / Elon — 8JMrfSFQdpo — Moment B: Elon interview quote (not the unfold in CH-01) — Hook: "Elon Musk's $50K House — The Part Nobody Expected" — 11–13s
8. CA-02 — FaZe Rug — uu5aORByttg — Moment B: timer / final-build payoff (not CH-02's hidden feature) — Hook: "THE FINAL TIME WAS INSANE" — 10–13s
9. CA-03 — Graham Stephan — 0Cdqs2Q1Vis — Moment B: different reaction + whole-home shot (not CH-03) — Hook: "Graham Didn't Expect This $50K House" — 11–15s
10. CA-04 — Orkun Isitmak — eS-fnedN2yI — Moment B: different tour beat (not CH-04) — Hook: "Orkun's Boxabl Moment" — 11–15s
11. CA-05 — Irina Dee — 3plLxp_7Jlo, "Is the Boxabl Casita ACTUALLY Affordable?" — Moment A: price / affordability reaction — Hook: "Is the $50K Casita ACTUALLY Affordable?" — 11–15s
12. CA-06 — 808 — 5Lo54Lx7MCU — Moment B: different fold beat (not CH-05) — Hook: "Watch This House Fold Flat" — 11–15s

## How I'm going to do it — step by step
### Step 0 — Pre-flight (before any cutting, main agent, no VM needed)
- Budget check: Boxabl Official live + budget left (was $63,620 on Oct 25; re-check the public page that morning).
- Caps check: upload-guard-log.json — both channels at 0 for the new day, caps file at 6/6.
- Moment baseline: pull all prior Boxabl batch manifests + submitted ledger titles + cliphustle/source/boxabl-official/used.json (Enes ranges already used: 556–620.9, 633.2–669.8, 677.3–724.4). Any planned moment overlapping those ranges or a submitted title is cut from the plan before rendering.
- Requirements checklist per clip: pre-approved source only, celebrity face first frame, whole-home shot in clip, BOXABL on screen/out loud, @boxabl, #Boxabl #Casita #TinyHome, positive, no Kanye, no stock/ticker, no raw rip.

### Step 1 — VM + sources (spot VM openshorts-spot-worker, asia-east1-b)
- Start the VM only when Step 0 passes. Stop it the moment the last submit verifies — no idle VM.
- Download the 7 verified sources with yt-dlp (1080p where available) to the VM / batch dir. Airrack is NOT downloaded until verified.
- Transcripts (yt-dlp subtitles / auto-captions) for each source to find the exact moment + caption words, instead of scrubbing blindly.

### Step 2 — Moment hunt + manifest (the step that decides everything)
- For each of the 12 slots, pick ONE moment: celebrity face + payoff, 11–17s long, with a whole-home shot inside it. Log source video ID, start, duration, hook line, and why it's the best moment in a batch manifest (boxabl-celebrity-12/manifest.json).
- Run moment_check.py on that manifest against prior batches + submitted ledger. Any QUARANTINE (title match to a submitted clip, or moment match ±5s to a prior submitted cut) kills ONLY that clip — it is replaced with the next moment from the same source, never the whole batch.

### Step 3 — Cut + captions (SupoClip + ffmpeg, not SupoClip alone)
- Why not SupoClip alone: its task parameters do not enforce exact duration or a persistent hook line (told to Bishal 2026-10-25). So: SupoClip pipeline for the base cut + karaoke caption burn (white/yellow, word-by-word, same family as the winners), then ffmpeg for the two things SupoClip won't guarantee: (a) trim to exactly 11–17s, (b) burn the hook line persistently on screen for the whole clip, top, ALL CAPS.
- Render: 9:16 vertical, 1080x1920. No end card, no outro — end ~1s after the payoff.
- QC per clip, frame-checked: first frame = celebrity face? Hook line visible at 0s, mid, and last second? Whole-home shot present? BOXABL spelled correctly in captions? Title/description/tags match the manifest exactly (no $ mangling through shell — titles with $ go through a Python driver, never shell-quoted, per the 2026-10-24 lesson)? If any check fails, re-cut that clip only.

### Step 4 — Drive first, then upload (Drive-first pipeline rule)
- Copy all 12 finished clips to Drive. Drive copy is the master. Uploads come from Drive, never from a temp VM file that can vanish on preemption.
- Upload via yt_upload.py --campaign boxabl-official, one channel at a time, guard ON (cap 6, spacing 30 min per channel). No --ignore-guard for this plan — caps and spacing are the point of the 12-clip day.

### Step 5 — Ship one, submit one (the 30-min window, repeated 12 times)
- Per clip, in order, interleaving channels so no channel waits idle: upload → main agent submits via browser task within 30 min → verify Pending on Whop's submissions page → write ledger entry → move to next clip.
- Timeline per channel: upload at T, submit by T+~5 min, next upload at T+30 min (guard spacing). 6 clips per channel = ~2.5–3 hours of shipping per channel, run in parallel across the two channels.
- If a clip ages past 30 min: NEVER retry the old URL. Fresh re-post (new video_id) + submit in the new window, and that re-post counts against the cap.
- After the 12th Pending verification: stop the VM, re-run the dashboard feed check, report the 12 URLs + submission IDs to Bishal. A clip is not "done" until its ledger row is verified Pending AND its requirements checklist (bio link @boxabl, tags, caption) is ticked.

## What this plan deliberately does NOT do
- No factory-tour-only clips, no Casita Tour / Factory Update / NYSE standalone clips, no Airrack until verified, no reuse of the 8 held factory clips, no same file or same moment on both channels, no --ignore-guard, no VM left running after the last submit.
