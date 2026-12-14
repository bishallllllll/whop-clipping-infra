# 20-Channel Clipping Factory — operating plan (2026-10-17)

Owner: Bishal. Agents: Muse (cloud: planning, jobs, Whop submits) +
Antigravity (host: VM deploy, footage, channel provisioning).

## 1. Channels — current state vs target

**LIVE (3):**

| Channel | Lane | YouTube ID | Current campaigns |
|---|---|---|---|
| Founder Codex | finance/AI | UCIymj4XP5SYenXgmn2gs3Ow (@foundercodexhq) | Kyle Kirshner, Antoine Sallis, FundingPips |
| ClipHustle | general | UCR1XKhTMUH3VbX1O9bt-Mzw (@cliphustle-m7d) | Boxabl x ASG, Please Like Me |
| ClipArena | general | UCcQhLwDz4aFReR8cDBg97uQ | Boxabl x ASG, Arena Club |

**TO CREATE (17):** owner-side work — YouTube channel creation under his
Google accounts, then OAuth grants so `yt_upload.py` can publish to each.
`yt_upload.py` CHANNELS map must gain each new slug → channel ID, and the
uploader's GCP project quota is ~100 video inserts/day TOTAL across all
channels — the binding upload constraint at 20 channels × ~10/day.

**Proposed distribution (for owner approval):**
- Finance lane (7): Founder Codex + 6 new — Kyle Kirshner, Antoine Sallis,
  FundingPips rotation; dedicated-page channels for Alpha Futures /
  BenjaminSMC if those get built.
- General lane (13): ClipHustle + ClipArena + 11 new — Boxabl, Arena Club,
  Please Like Me, Split-Screen, Maxim (once 30% US gate clears), plus
  continuous scout intake.

**Hard constraints:**
- ~10 uploads/day/channel (YouTube rolling cap, per-channel).
- Same exact video file on 2 channels = FORBIDDEN (repetitious content).
  Same campaign with separate edits per channel = the established pattern.
- Campaign budgets are finite — 20 channels on the same 6 campaigns
  cannibalize each other. The 05:00 scout must keep feeding new campaigns.
- Per-campaign daily caps override everything (Antoine: max 3/day/platform).
- Footage must exist on the VM (`~/queue` jobs reference it; runner
  downloads per job) — no footage, no production, no padding.

## 2. Active campaigns — compliance & submit SLAs

**IN PRODUCTION:**

| Campaign | Rate (YT) | Submit window | Key compliance |
|---|---|---|---|
| Boxabl x ASG | $2/1K | **30 min** | Pre-approved footage only; tag @boxabl; hook in 2s; bold captions; no Kanye clips |
| Kyle Kirshner | $3/1K | **30 min** | Open Content library only; caption MUST contain "Check out Kyle's 1:1 Coaching Program"; NO auto-generated captions; 2–3 B-rolls + music |
| Antoine Sallis | $2/1K | none found | Content banks ONLY (4 authorized sources); MAX 3/day; tag @antoinesallis + #AntoineSallis; NO AI subtitles; no emojis; 70% Tier-1 audience gate (geo risk) |
| FundingPips | $15/1K | **30 min** (confirmed live) | Content vault only; overlay "10% OFF CODE: FPMOVEMENT"; caption MUST contain "Get 20% on FundingPips funded accounts using Code AF527550"; min 20s; hyper-aggressive hooks |
| Please Like Me | $1/1K | **30 min** | Approved Dropbox assets ONLY; on-screen text every clip; tag @JoshThomasChannel in YT title; #pleaselikeme |
| Arena Club | $1.25/1K | none found | Official Drive ONLY; tag @ArenaClubOfficial; **HARD NO on gambling language** (no odds/probability/pull-chance wording); no competitor mentions; no money/profit claims |

**Internal SLA: submit every URL to Whop within 20 minutes of upload**
(main-agent browser task; the runner pushes results incrementally per upload).

**ON HOLD (do not produce):** Maxim ($5/1K, 30% US gate + demographics
screenshot per submission), Backyard Breaks (50% US), IShowSpeed x Expedia
(geo), Michael Sartain (Tier-1 + 10K views/5d), Alpha Futures + BenjaminSMC
(dedicated-page requirements), Jackelyne (gambling logo mandate — needs
owner decision), FreezerTarps (DraftKings gambling — NEVER produce).

## 3. Job queue (`whop-factory-queue`)

Muse writes `queue/jobs/<batch>.json`; the runner claims → cuts → uploads →
pushes `queue/done/<job_id>.result.json` after EVERY upload. Full schema in
`queue-seed/README.md`. Muse polls `queue/done/` during runs and submits
each URL to Whop within the 20-min SLA.

## 4. L4 GPU pipeline (openshorts-spot-worker, g2-standard-4)

Per job, the runner:
1. Downloads source (`gdrive_folder` via gdown / `youtube` via yt-dlp /
   `http` via curl) to a work dir.
2. Cuts: `WHOP_MOMENTS_V2=1 batch_clip.py --src … --campaign … --n … --out …
   --scorer multimodal-lite` — the v2 three-axis scorer (transcript +
   audio delivery + visual heuristics), campaign-aware hooks/titles/captions
   from `batch_clip.py` CAMPAIGNS (includes gambling-language avoidance,
   per-campaign credit burns, SEO tags).
3. faster-whisper runs on CUDA when available (setup verifies
   `ctranslate2.get_cuda_device_count()`); CPU fallback otherwise. ffmpeg
   NVENC used when present, libx264 fallback.
4. Uploads via `yt_upload.py` (stdlib-only, owner's GCP OAuth, per-channel
   tokens) and records IST timestamps.
5. Pushes result JSON, cleans the work dir, idles → self-shutdown after
   25 min with no pending jobs.

**OpenShorts** is installed via Docker on the VM for the pilot (challenger
to the v2 scorer on identical footage), but is NOT in the automated path
until the comparison validates it. It does not know campaign compliance
rules — the factory scorer does.

## 5. Division of labor

**Muse (cloud):** writes daily batch JSONs → starts VM → polls results →
submits to Whop (20-min SLA) → stops VM if runner hasn't self-shutdown.
Maintains `campaigns.md` registry, runs the 05:00 scout, pushes pipeline
code updates to `whop-clipping-factory`.
**Antigravity (host):** VM deploy (setup script), footage vault staging,
`yt-oauth.json` + `.env` secrets on the VM, deploy keys, new channel
creation + OAuth grants, OpenShorts pilot evaluation.
