# YouTube SEO on Whop clipping — applied 2026-10-26 (Bishal's order 04:15 IST)

Skill: youtube-seo v1.1.1, `~/.agents/skills/youtube-seo` — the ONLY SEO skill from now on
(house seo-playbook.md retired 2026-10-25; yt-seo pack superseded).
Standing rule from 2026-10-26 04:15 IST: EVERY Whop clipping upload gets a youtube-seo
pass — title <60 chars with primary keyword front, description first 2 sentences
keyword-rich, relevant tags — AND the pass happens BEFORE upload, because TrendSnip
cannot be fixed after upload (see scope blocker below). Brief-required mentions/tags
(@boxabl, Ep. 344 + #2BearsWeekly) always stay; SEO never overrides the brief.

## Scope findings (verified 2026-10-26, tokeninfo + live update test)
- ClipHustle: youtube.force-ssl + youtube.upload + yt-analytics.readonly → videos.update WORKS
- ClipArena: same scopes → videos.update WORKS
- TrendSnip: youtube.readonly + youtube.upload ONLY → videos.update 403
  "Request had insufficient authentication scopes" (proven on 33jWFe_yc6E, original
  metadata untouched). Same class as the MotiveWave 403 lesson.
  Fix paths: (a) YouTube Studio browser edit, or (b) Bishal re-auths TrendSnip with
  force-ssl scope. Until then, TrendSnip SEO must be set at upload time.

## Updated via API 2026-10-26 (verified by re-read)
1. Elc_hbGrK9g (ClipHustle, Boxabl) — title unchanged (Boxabl first, 41 chars).
   Desc: "A car dropped on a Boxabl home - and it survived. Then they stacked 40 cars
   on Boxabl Casita homes. Boxabl foldable homes durability test. @boxabl"
   Tags (8): Boxabl, foldable home, tiny home, casita, modular home, prefab home,
   Boxabl durability, car drop test (was 4).
2. tDCMOzYSHTo (ClipHustle, Boxabl) — title unchanged.
   Desc: "Elon Musk's secret Boxabl home revealed - the story behind his first foldable
   Casita. Boxabl foldable homes, tiny homes and modular housing. @boxabl"
   Tags (8): Boxabl, Elon Musk, foldable home, tiny home, casita, modular home,
   prefab home, Elon Musk Boxabl (was 5).
3. L1_HNWH5mWk (ClipArena, Boxabl) — title unchanged.
   Desc: "Elon Musk's $50,000 Boxabl home - the foldable Casita you can buy for $50,000.
   Boxabl foldable homes and tiny homes explained. @boxabl"
   Tags (8): Boxabl, Elon Musk, foldable home, tiny home, casita, modular home,
   prefab home, affordable housing (was 5).

## Drafted, NOT yet applied — TrendSnip (2 Bears), blocked on scope
4. 33jWFe_yc6E (Zuck) — title unchanged (35 chars, Zuck/Guinness front).
   Desc: "Mark Zuckerberg's first Guinness has to be real - Bert Kreischer and Tom
   Segura react on 2 Bears 1 Cave Ep. 344. #2BearsWeekly"
   Tags (8): 2BearsWeekly, 2 Bears 1 Cave, Bert Kreischer, Tom Segura,
   Mark Zuckerberg, Guinness, comedy podcast, podcast clip (was 4).
5. TIqJ3FAWwk8 (Redo) — title unchanged.
   Desc: "Bert Kreischer redoes his street interview on 2 Bears 1 Cave Ep. 344 -
   second shot, and he was NOT wasting it. Tom Segura reacts. #2BearsWeekly"
   Tags (8): 2BearsWeekly, 2 Bears 1 Cave, Bert Kreischer, Tom Segura,
   street interview, comedy podcast, podcast clip, Bert Kreischer interview (was 6).
6. M9zR5IHKcjw (Rachael) — title unchanged.
   Desc: "Chris Distefano charmed Rachael Ray in one hour - she invited him and his
   wife to her house in Tuscany. 2 Bears 1 Cave Ep. 344 with Bert Kreischer and
   Tom Segura. #2BearsWeekly"
   Tags (9): 2BearsWeekly, 2 Bears 1 Cave, Bert Kreischer, Tom Segura,
   Chris Distefano, Rachael Ray, comedy podcast, Tuscany, podcast clip (was 7).

Note: all 6 titles already passed the skill (all <60 chars, primary keyword in the
first 5–55 chars), so titles were kept. The upgrades were descriptions + tags.
Autocomplete check failed (suggest endpoint returned non-JSON in this sandbox), so
keywords were derived from creator language/titles/transcripts per vetting Part C,
not invented. Thumbnails not changed — Shorts use the video frame; no custom
thumbnail files exist for these clips.

## Update 2026-10-26 ~04:20 IST — TrendSnip re-authed, 2 Bears SEO applied
- Bishal re-authed TrendSnip via the fixed oauth_connect.py (force-ssl scope added
  2026-10-26 before his click). New token verified: force-ssl + readonly + upload.
- All 3 TrendSnip updates verified via API response: Zuck (8 tags), redo (8 tags),
  rachael (9 tags), descriptions as drafted above. All 6 tonight clips now SEO-updated.
- Going forward: oauth_connect.py now requests force-ssl for every new/re-authed
  channel, so this blocker class should not recur.

## Update 2026-10-26 ~20:45 IST — Post-upload SEO audit + fix, all 47 clips submitted today (Bishal approved)
- Fetched live title/description/tags for all 47 ledger submissions dated 2026-10-26 via API.
- Titles: ALL 47 already under 60 chars — no title changes made.
- Already compliant (keyword-rich description lead + tags): most Boxabl, Kyle, Jacob, ForgeGUI, Don, Bryan, 2 Bears, Manson wave 1.
- FIXED 13/13, verified by re-read (description now 176–233 chars, tags corrected):
  - Manson wave 2 x3 (nzhFAwj4OcI, hKV97_kBWnw, JZLILetb5gA): descriptions were EMPTY — added keyword-rich lead + required @solvedpodcast @markmanson @solvedclips @iammarkmanson.
  - Antoine x3 (SYglfclVKoQ, g1hdMYSFYvY, uIso8cNy0EE): descriptions were ONLY the follow line — added keyword-rich lead, follow line preserved.
  - Reuben v2 x3 (kBAMPemiS3s, brnx14JmnAI, cFvnk0ddclw): descriptions were ONLY the tag string, tags were a single item — added keyword-rich lead, tag line preserved, tags replaced with a 6-tag set.
  - Boxabl thin x4 (1yez-uu9Xvk, iE9ACiaAFTk, LiPuKMVMWBU, Rfv99flbeyw): generic one-liners — added keyword-rich lead, @boxabl + #Boxabl #Casita #TinyHome preserved.
- Side finding: founder-codex token DOES carry update scope (Antoine updates succeeded) — no re-auth needed there.
- Honest limit (told to Bishal): SEO fixes search/discovery metadata only; it does not fix the Shorts feed test (click/retention + repurposed-content reach penalty), which is the actual view bottleneck per the 596-upload audit.
