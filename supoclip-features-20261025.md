# SupoClip — feature inventory (checked live, 2026-10-25 20:49 IST)
VM openshorts-spot-worker: started 2026-10-25 20:48 IST (was TERMINATED), status RUNNING, tunnel healthy (localhost:18000/health = healthy, MCP localhost:19100). Backend SupoClip API 0.2.0, self_host plan, can_create_task=true, max source/upload duration 5400s (90 min), no quota limit shown.

## MCP tools: 17
health, list_caption_templates, list_transitions, broll_status, list_fonts, billing_summary, create_clip_task, create_clip, list_tasks, get_task, wait_for_task, list_clips, download_clip, export_clip, cancel_task, resume_task, delete_task.

## What SupoClip can do
- Download a YouTube URL or direct video URL and auto-generate viral short clips (async task, virality score per clip, e.g. top score 92 seen on a past task).
- Processing modes: fast / balanced / quality.
- Output formats: vertical / vertical_pan / vertical_split / original.
- Burn subtitles with 7 caption templates: default (white #FFFFFF + yellow #FFE000 karaoke, THEBOLDFONT 32), hormozi (green highlight), mrbeast (yellow + red pop), minimal (fade, TikTokSans), tiktok (pink pop), neon (cyan/magenta), podcast (amber highlight).
- Subtitle styling overrides: font_family / font_size / font_color (fonts list includes Anton, THEBOLDFONT, TikTokSans, and many system fonts).
- Clean-up: cut_long_pauses (default on), remove_filler_words um/uh (default on).
- Transitions: 2 only — circle_transition, flat_transition_1.
- Clip management: list/get/wait/cancel/resume/delete tasks, list/download/export clips, num_clips per task (batch pipeline uses num_clips, default 2).
- Local upload: POST /upload (via upload_to_supoclip.sh, scp to VM then localhost POST — tunnel multipart from sandbox fails).
- Backend REST extras (NOT in MCP, so not in our current pipeline): clip editor (split, merge, captions patch, regenerate), share links, social connections/posts + metrics, performance metrics, dead-letter list.

## What SupoClip CANNOT do (verified gaps)
- B-roll: broll_status configured=false, provider=null. No automatic B-roll overlays.
- Exact duration: NO parameter for clip length. It cannot be told "make it 11–17s" or "minimum+1". Duration is whatever its moment detector picks.
- Specific moment / celebrity-first: NO parameter to force a moment, timestamp, or face-first ordering. It picks moments by its own virality score — which edit-standard.md demotes (no longer the selection basis).
- Persistent hook text: NO parameter for a hook line that stays on screen the whole clip.
- No campaign logic: no budget check, no lane fit, no moment_check vs ledger, no duplicate check, no requirements checklist.
- No YouTube upload with campaign guard, no Whop submit (browser only, main agent only), no ledger, no Drive master copy (download lands locally; Drive upload is our local script).

## Handover assessment for the 12-clip Boxabl plan
Fully hand over to SupoClip:
- Source download (7 verified YouTube URLs)
- Auto moment generation as a CANDIDATE pool (not final selection)
- Vertical cut + karaoke caption burn (default template matches the winners' style)
- Pause/filler cleanup, export/download

Partially hand over (SupoClip base, we finish):
- Moment selection: we pick the final 12 moments from its candidates (or pre-cut the moment locally and feed SupoClip the segment) — its virality score does NOT decide
- Duration + persistent hook: ffmpeg after SupoClip (trim to 11–17s, burn hook line persistently)
- Caption template: template choice only, no per-word custom colours beyond the template

Must NOT hand over (stays with main agent / local code):
- Pre-flight: budget, caps, requirements, moment_check, duplicate check
- QC: first-frame celebrity, whole-home shot, BOXABL spelling, title/description/tags, $ handling
- Upload: yt_upload.py guard (6/day, 30-min spacing, pacer), Drive-first master
- Submit: Whop browser submit + Pending verification + ledger (main agent only)
- VM/tunnel lifecycle

Bottom line: SupoClip can carry roughly half the end-to-end job — the heavy cutting and captioning — but it cannot carry the decisions that make a clip a Boxabl submission (which moment, how long, hook persistence, campaign compliance, upload, submit). Handing it the whole 12-clip task unsupervised would reproduce the old failure: long factory-style clips chosen by virality score, not celebrity-first 11–17s clips.
