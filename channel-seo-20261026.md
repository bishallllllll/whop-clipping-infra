# Channel-level SEO — pilot 2026-10-26 (Bishal: "Can you do the channel level seo")

Skill: youtube-seo v1.1.1, `~/.agents/skills/youtube-seo`.
Method (verified live): channel description + keywords live in
`brandingSettings.channel`, NOT in `snippet`. A `channels.update?part=snippet`
call fails 400 `ERROR_PART_UNEXPECTED`. Correct call:
`channels.update?part=brandingSettings` with title + description + keywords +
country preserved, plus the existing `image.bannerExternalUrl` preserved.
Snippet description mirrors brandingSettings after the update (verified on all 3).
Links (e.g. TrendSnip Ep. 344 link) live in the Links section, separate from
description — snippet/brandingSettings-only updates do not touch them. Verified
no link loss on the pilot (links were not in the description text).

## Pilot — applied + verified via API response 2026-10-26
1. ClipHustle (lane: Boxabl)
   BEFORE: "ClipHustle — the best moments from the internet's biggest streams,
   shows & creators, clipped daily." Keywords: viral clips / trending now /
   funny moments / podcast clips / internet viral / best moments / comedy clips...
   AFTER desc: "Boxabl foldable homes, tiny homes and modular housing - the best
   Boxabl moments clipped daily. Elon Musk's $50,000 Boxabl home, Casita tours,
   foldable house builds and housing innovation in under a minute. Subscribe for
   daily Boxabl clips, foldable home news and tiny home tours."
   AFTER keywords: Boxabl, foldable home, tiny home, modular home, Casita,
   Elon Musk Boxabl, prefab home, housing innovation, foldable house, Boxabl home.
2. TrendSnip / TrendSnipp (lane: 2 Bears primary)
   BEFORE: generic "Trending moments, podcast highlights & viral clips in under
   a minute" + hashtags. Keywords: none.
   AFTER desc: "2 Bears 1 Cave highlights - Bert Kreischer and Tom Segura comedy
   podcast clips in under a minute, daily. 2 Bears 1 Cave Ep. 344 moments,
   podcast highlights and viral comedy clips. Subscribe for daily 2 Bears clips
   and comedy podcast highlights."
   AFTER keywords: 2 Bears 1 Cave, Bert Kreischer, Tom Segura, comedy podcast,
   podcast clips, 2BearsWeekly, viral comedy, podcast highlights.
3. ClipArena (lanes: Boxabl + Arena Club — TWO lanes, see flag)
   BEFORE: generic "best moments on the internet... Gaming, sports, viral moments".
   Keywords: trending clips / viral highlights / best of internet / funny clips...
   AFTER desc: "Boxabl foldable homes and Arena Club sports cards - the best Boxabl
   moments and sports card pulls clipped daily. Boxabl Casita foldable homes,
   tiny homes and modular housing in under a minute, plus Arena Club card pulls.
   Subscribe for daily Boxabl clips and Arena Club highlights."
   AFTER keywords: Boxabl, foldable home, tiny home, Arena Club, sports cards,
   Casita, modular home, card pulls.
   FLAG: two unrelated lanes dilute channel SEO — Boxabl-first was chosen because
   Boxabl is the live budget ($63k) and Arena is dying (~$155). A lane call for
   ClipArena would sharpen this further.

## Not yet done — rollout blockers
- Token scope: only ClipHustle / ClipArena / TrendSnip are verified force-ssl.
  Every other channel needs a tokeninfo scope check first; readonly+upload-only
  tokens will 403 on channels.update and need a Bishal re-auth (same flow as
  TrendSnip 2026-10-26).
- Lane decisions needed before SEOing: ClipCrave (lane UNDECIDED — do not SEO
  until lane is set), MindBloom (PAUSED — do not touch), RipVault (parked),
  SeerSays (token DEAD — re-auth first; its 7,106 views make it the highest-value
  rollout target after re-auth).
- Honest limit: channel description/keywords help search and channel-page
  discovery; Shorts feed discovery is still driven mainly by video-level
  metadata + retention. Channel SEO alone will not fix a failing seed test.
