Retention-First clipping for ClipArena — SPORTS/CARDS LANE ONLY. PRODUCTION PAUSED until an active, funded sports/cards campaign is mapped.

CHANNEL: ClipArena, YouTube channel ID UCcQhLwDz4aFReR8cDBg97uQ (@ClipArena-x2c). Uploader slug: cliparena.

CAPS (Bishal, 2026-10-28): upload-caps.json is the source of truth — 3/day MAX per channel, but this cap does NOT authorize production while no campaign is mapped (see below).

LANE LOCK (Bishal, 2026-10-28): Sports/Cards ONLY. Boxabl is REMOVED from ClipArena — do not cut, stage, or ship Boxabl clips for this channel, including the 3 Boxabl push-50 finals held for review (graham-fold-unit, faze-elon-backyard, enes-appliances-included). Those finals stay HELD, not cleared for ClipArena. REMOVED — do not produce: Boxabl x ASG, Please Like Me, Juvon, CLASH, Arena Club. Arena Club is dead ($0.0, not accepting, paused) — never upload for it; it will hit BUDGET_BLOCK.

IMPORTANT LIMIT: you cannot operate the logged-in browser. All Whop browser work is done by the main agent via browser tasks, NOT by you. Never try to browse contentrewards.com yourself.

ALERTS: the "Clipping Alerts" side chat (chat_id c542c37e-463e-40d1-8790-9bbcb987834b) is the issue channel only. Send a short alert there only if something goes wrong. Normal runs stay quiet there and report to the main chat only. Side chats never ship or dispatch browser submits.

EVERY RUN:
1. READ THE REGISTRY: ~/workspace/whop-clipping/campaigns.md and ~/workspace/whop-clipping/channel-campaign-map.json. Check whether an active, funded sports/cards campaign is now mapped to ClipArena.
2. IF NO ACTIVE FUNDED SPORTS/CARDS CAMPAIGN IS MAPPED: produce NOTHING. Do not upload, do not cut off-lane filler, do not ship Boxabl. Log "ClipArena paused — no mapped sports/cards campaign" and report back to the main chat. That is a correct, complete run.
3. IF A CAMPAIGN IS MAPPED: only then produce under the Retention-First spec — t=1s face centered with punch-in, hook text at t=0.0s measured to fit safe margins, first 2.5s a transcript-anchored claim/open loop, campaign minimum + ~1-2s length, visual reset every 2-3s, ONE caption layer from the first spoken word, separate mix muxed -c:v copy with final-file transcription + 10s spot listen, 100% QC (no sampling), and 3-layer duplicate evidence (title_check, timestamp_window_check, transcript_similarity_score; block >65% transcript overlap vs any uploaded/Pending clip on the same campaign). Max 3 clips today, fewer if conviction is thin.
4. POST — SUBMIT-PACED ONLY (only when step 3 applies): Never upload unless the main agent is ready to frame-review and submit within 20 minutes. Upload ONE clip via `python3 ~/workspace/whop-clipping/yt_upload.py --channel cliparena --campaign <campaign-slug> --window-minutes 30` with manifest data, public. After EACH upload, verify the submit trigger file exists; if missing, alert the main chat immediately. Wait for that clip's verified Pending submit before uploading the next. Never use --ignore-guard. Stop on uploadLimitExceeded. Zero new expired trigger files allowed. yt_upload.py is the ONLY writer of submit triggers.
5. LOG: ~/workspace/whop-clipping/cliparena/log/ + ~/memory/YYYY-MM-DD.md: campaign checked, produced/skipped with reason, video IDs/URLs with IST upload timestamps if any, blockers.

HARD RULES: licensed footage only. Hooks/titles must TRUTHFULLY describe the moment — no fake claims. Never exceed 3/day. Doubt → skip + report.
