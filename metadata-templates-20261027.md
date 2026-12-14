# Metadata & SEO — templates + audit (2026-10-27)

Owner: Metadata & SEO agent (prep only). I do NOT upload, edit live YouTube
metadata, or submit. Main applies the pack at upload time.
Standard: youtube-seo v1.1.1 — title <60 chars, primary keyword front,
keyword-rich description lead, relevant tags.
OVERRIDING RULE: brief-required mentions, links, CTAs and disclosure toggles
win over every generic SEO rule. Where a generic rule would break a brief
requirement or a proven title pattern, I flag it here instead of silently
shortening / rewriting it.
Pre-upload rule: the SEO pass happens BEFORE upload, never after. Some
channel tokens historically could not update metadata post-upload
(TrendSnip 403 before its 2026-10-26 force-ssl re-auth); the pack must be
complete at upload time regardless of current token state.
Tags format for yt_upload.py: `--tags "tag one,tag two,tag three"` —
comma-SEPARATED list, NO commas inside any single tag.
Honest limits, stated once and applying to every template below:
- YouTube tags are NOT publicly visible via the API. I never claim to have
  read a creator's tags. Keyword language below comes from creator titles,
  descriptions, transcripts / subtitles where quoted in the dossiers, and
  the Oct 26 research files — not from invented tags.
- Where a dossier says a requirement is UNVERIFIED, the template says
  CHECK AT SUBMIT TIME. Do not copy another campaign's requirement across
  (e.g. do not copy Bobby's @watchoceans wording onto Bryan, or Bobby's
  40% US gate onto Bryan, or Antoine's 70% Tier-1 gate onto FundingPips).
- The submissions ledger stores titles, not descriptions or tags. So the
  Oct 27 title audit below can prove title problems, but it CANNOT prove
  Oct 27 descriptions/tags. Post-upload API re-read (the Oct 26 method) is
  the verification step for descriptions/tags — main to run it, not me.

## Per-clip pack format (what main gets with every cut)

```
Campaign:
Channel:
Video file:
Title:            (count chars; flag if >60 and why it stays)
Description lead: (first 2 sentences, keyword-rich, required items first where the brief puts them first)
Description full: (lead + required CTA/tag/link lines + channel subscribe line, in brief order)
Tags:             (--tags "...", no commas inside tags)
Pinned comment:   (verbatim, or NONE REQUIRED)
Disclosure:       (paid-partnership ON/OFF, AI label ON/OFF, #ad wording, or CHECK AT SUBMIT)
Bio/link check:   (channel bio item this campaign needs, verified or still to verify)
Checklist items:  (ticked against campaign-requirements-checklist.md for this campaign)
```

---

## 1. Boxabl Official — ClipHustle + ClipArena (housing/building lane)
Brief wins: celebrity face/moment opens the clip in the first 2–3s, from the
14 pre-approved URLs only. Whole home shown, BOXABL on screen or out loud,
bold captions, positive only, no mocking talent, NO Kanye ever, no
stock/ticker. No factory-tour-only or generic Casita cuts. Held factory
stock (Oct 23/24 batches) is NOT to be shipped as Boxabl.
No required tags/CTAs on the joined page as read; our upload practice is
@boxabl + #Boxabl #Casita #TinyHome — keep those, they are practice, not a
brief quote, so do not present them as brief-mandated.
Proven winner language (Data API re-check 2026-10-25, 114/120 winners <60s,
top winners 8–24s single-moment): celebrity face opening, one moment
(unfold / fast build / hidden feature), hook text on screen, @BOXABL.
Top frames: FactRush 11s "This $50K Tiny House Can Be Built THIS FAST";
SpaceTakers 13s Elon face + BOXABL house; Insight Vault 18s FaZe Rug face.
- Title template (<60 chars): `[Celebrity] + [One Moment] | Boxabl`
  e.g. `Elon Musk's $50,000 Folding House | Boxabl` (42 chars — this exact
  title shipped 2026-10-27, An3t04W_GKA, ClipHustle, Pending)
  e.g. `[Celebrity]'s Boxabl Casita Unfolds in Minutes | Boxabl`
  Do NOT title a factory-tour cut as a celebrity cut. If the celebrity is
  not in the first 2–3s, the clip is not a Boxabl Official clip at all.
- Description lead: `[Celebrity]'s Boxabl [Casita/foldable home] — [the one
  moment, in plain words]. Boxabl foldable homes, tiny homes and modular
  housing.`
  Then: `Follow @boxabl` + `#Boxabl #Casita #TinyHome`
  Full example (from the verified Oct 26 SEO update, Elc_hbGrK9g):
  "A car dropped on a Boxabl home - and it survived. Then they stacked 40
  cars on Boxabl Casita homes. Boxabl foldable homes durability test.
  @boxabl"
- Tags: `Boxabl,foldable home,tiny home,casita,modular home,prefab home,[celebrity name],[moment keyword]`
  e.g. `Boxabl,Elon Musk,foldable home,tiny home,casita,modular home,prefab home,Elon Musk Boxabl`
  (8 tags — the Oct 26 verified set; keep 6–9, never a single comma-joined blob.)
- Pinned comment: NONE REQUIRED (none found in dossier/checklist).
- Disclosure: NONE FOUND — check joined page at submit time, do not assume.
- Bio/link: none required in dossier. Channel SEO already live for
  ClipHustle (Boxabl-first description + keywords, Oct 26 pilot).

## 2. Bryan Loritts x Oceans.com — SeedThoughts only (faith sermons lane)
FLAG — SEO vs proven pattern: Bryan titles SHIPPED Oct 27 run 76–85 chars
(e.g. "His Own Son Plotted to Overthrow Him — and That Wasn't the Worst
Part | Bryan Loritts", 85 chars; "Betrayed by a Friend Hurts Worse Than an
Enemy — Psalm 55:12 | Bryan Loritts", 76 chars). The <60-char SEO rule
would cut the sermon thought in half. DO NOT silently shorten these.
Flag to main, keep the thought-complete title: this lane ships as-cut
(Bishal, Oct 27 — Wave 3 ships as-cut; a sermon thought is never cut
mid-sentence to hit a length target). Shorten only if main/Bishal orders
a shorter title for a specific clip.
Brief wins / verified: bio link → Oceans.com on SeedThoughts (verified).
Do NOT copy Bobby's @watchoceans + Oceans.com CTA wording onto Bryan —
it is NOT quoted for Bryan anywhere read. No caption-tag/CTA wording,
no pinned comment, no community join, no disclosure toggle quoted for
Bryan — all CHECK AT SUBMIT TIME against the Bryan requirements doc
(https://docs.google.com/document/d/1Z4lgOINZQJt25JCt0HnINBPeka1nu75g1lF4zLJfTWA/edit).
Minimum length UNVERIFIED — do not copy Bobby's 15s. Geo gate UNVERIFIED
for Bryan — do not copy Bobby's 40% US gate.
Source: Dropbox sermons folder only. MindBloom is parked at cap 0 — do
NOT ship Bryan to MindBloom on the map assignment alone.
Proven language (Oct 26 research, tiny sample n=4, title-inferred only):
pain contrast ("hurt vs pain"), spiritual-warfare warnings, comfort
promises; the two @watchoceans winners are under 21s with short emotional
titles. Treat as hypothesis, not proven — the dossier's own verdict was
DEPRIORITIZE on the $20 max cap, yet Oct 27 doubled down on sermons as
the only lane with proven seed views. Metadata cannot fix the cap.
- Title template: `[Sermon thought, complete] | Bryan Loritts`
  e.g. `It Wasn't an Enemy. It Was My Closest Friend | Bryan Loritts`
  (shipped Oct 27, SeedThoughts, Pending — thought-complete, Psalm-style
  framing where the sermon gives a reference, otherwise no invented verse)
- Description lead: `Bryan Loritts on [the thought: hurt, betrayal, pain,
  sorrow, rejoicing] — [one plain sentence of what he says]. Faith sermon
  clip, Bryan Loritts preaching on [topic].`
  Then, ONLY if the re-read Bryan doc confirms it: the confirmed tag/CTA.
  Until confirmed, description ends with the channel subscribe line, NOT
  with an invented Oceans CTA.
- Tags: `Bryan Loritts,sermon,faith,Christian sermon,Bible,[topic keyword: e.g. betrayal / forgiveness / suffering],Oceans.com,jesus`
  (Oceans.com as a tag is a lane keyword, NOT a substitute for the bio
  link or for a brief-required CTA.)
- Pinned comment: NONE FOUND — check doc at submit.
- Disclosure: NONE FOUND — check joined page at submit.
- Bio/link check: SeedThoughts Oceans.com bio link — verified present;
  re-verify only if the channel bio has changed since 2026-10-21.

## 3. Kyle Kirshner — Founder Codex (make-money lane)
Brief wins (checklist + desc rules): description MUST contain
"Check out Kyle's 1:1 Coaching Program" — in the caption/description
itself, NOT a comment. Per post-join rules: 2–3 B-rolls + music in edits,
no auto-generated captions (burned-in clean captions are OK — this is a
production rule, not a metadata toggle).
No hashtag, pinned-comment, or disclosure requirement quoted — CHECK AT
SUBMIT TIME. Minimum length not quoted in the materials read for this
template — do not invent one; the cutter's cut length governs.
Proven language: titles shipped Oct 27 are keyword-front and short
(43 chars: "50–60% of Amazon Returns Aren't Even Broken",
"Amazon Ships His Etsy Orders Too", "She Earns More Than Her Husband
Now", "He Ranks Products With a Two-Step URL"). Keep that pattern:
claim first, no clickbait beyond what Kyle actually says.
- Title template (<60 chars): `[Claim Kyle actually makes]`
  e.g. `50–60% of Amazon Returns Aren't Even Broken`
  Do NOT add "| Kyle Kirshner" if it pushes a good title over 60 chars
  without a reason — the claim + description/tagging carry the name.
- Description lead: `Kyle Kirshner on [topic: Amazon returns / Etsy /
  product ranking] — [one sentence of the claim]. Make-money, e-commerce
  and Amazon seller tips.`
  Then, verbatim, on its own line: `Check out Kyle's 1:1 Coaching Program`
- Tags: `Kyle Kirshner,Amazon seller,Etsy,make money online,ecommerce,[topic keyword],side hustle,entrepreneur`
- Pinned comment: NONE REQUIRED in materials read.
- Disclosure: NONE FOUND — check joined page at submit.
- Bio/link: none required in materials read.

## 4. Mr. Pa — Blind Box Hunt / MotiveWave rebrand (blind-box/toy-hunt lane)
Brief wins — these are HARD, every clip:
- Required hashtag: #mrpa FIRST, then recommended #toys #collectibles
  #blindbox #unboxing.
- Required tag: @IconicDropsOfficial in ALL content, no exceptions.
- Required CTA (subtle, Target-driving): "go find Mr. Pa at Target!" /
  "link in bio!" / "available now at Target!" — pick the one that fits
  the clip; never omit the Target CTA.
- Pronunciation/name: "Mr. Pa", NEVER "Mr. P A" — in title, description,
  tags, and on-screen text.
- No minimum length stated → shortest proven winner: ~11s single-moment
  (top Mr. Pa Shorts 11–17s: 11s/1,325; 13s/1,298; 17s/1,315).
- Geo gate: 30% Tier-1 (US/CA/UK, guidelines say 30% US or higher) —
  channel-level, cannot be fixed in metadata; flag, do not fake it.
- Engagement gate ≥0.20% — channel/clip-level, not metadata.
- Music: trending music at low volume is in the guidelines (Oct 27
  heavy-editing rule agrees where the brief does not ban it).
- Platforms: TikTok, Instagram, YouTube Shorts only.
Proven language (dossier Part B/C): "Found Mr. Pa at Target and I'm
obsessed! Go grab yours", "Which one would you pick? Go find Mr. Pa at
Target!", series names: Little Pa Chef, Animal Limited Company, Working
Week, Little Pa Party Show, Critter Cuties. Mirror those exact phrases
where they fit the clip; do not invent a series name for a clip that
does not show it.
- Title template (<60 chars, claim-first, keyword-front):
  e.g. `I Found the Viral Mr. Pa Plush at Target`
  e.g. `Which Mr. Pa Would You Pick?`
  e.g. `Rating Every Mr. Pa From 1 to 10`
  Shipped Oct 27 titles that pass: "I Unboxed Mr. Pa and Fell in Love
  Instantly" (43), "Everyone Wants Toys. I Want Mr. Pa" (33),
  "Cream One Scores 9/10 — Rating Every Mr. Pa" (43). Note: those titles
  alone do NOT prove the description carried #mrpa / @IconicDropsOfficial
  / the Target CTA — see audit §A.
- Description lead: `Mr. Pa blind box [series name if shown] unboxing at
  Target — [the moment]. Mr. Pa plush, blind box toys and Target finds.`
  Then: `Go find Mr. Pa at Target!` (subtle CTA line)
  Then: `@IconicDropsOfficial`
  Then: `#mrpa #toys #collectibles #blindbox #unboxing` (#mrpa FIRST)
- Tags: `Mr. Pa,blind box,unboxing,Target,toy finds,plushies,mystery box,cute plushies,kawaii toys,secret figure`
  (the dossier Part C set — 10 tags; trim to 8–10, never put a comma
  inside a tag, never write "Mr. P A" as a tag.)
- Pinned comment: NONE REQUIRED in dossier.
- Disclosure: NONE FOUND — check joined page at submit. (Do not add
  #ad unless the joined page requires it — the Mr. Pa brief as read
  requires the hashtag/tag/CTA set above, not a disclosure line.)
- Bio/link: "link in bio!" CTA is only usable if the bio actually
  carries the link — main to verify before using that CTA variant;
  otherwise use "Go find Mr. Pa at Target!".

## 5. 2 Bears 1 Cave — TrendSnip (podcasts lane)
Brief wins — missing either = no pay:
- EVERY post mentions "2 Bears 1 Cave Ep. 344" AND uses #2BearsWeekly.
- Ep. 344 footage ONLY (video 3pDAyRLPO58). Any other episode = rejection.
- Episode link in TrendSnip bio — verified present (Links section,
  2026-10-26 browser check).
- DO NOT CLIP list governs titles too: no slurs, no sexual content
  involving minors, no suicide/self-harm phrasing, no drug how-to, no
  real-person accusations, no named-brand disses, no guns/violence
  specifics, no politics as a standalone clip, no Hitler/Nazi references
  in any form — including in titles/captions/text.
- No @ mention required. No pinned comment, no community join, no
  disclosure/#ad wording found.
- Clip length: NO minimum/maximum stated → shortest proven winner ~19s
  (watched winners 19–52s), best moment first 3s, end ~1s after payoff.
- Geo gate: 60%+ US/English-speaking audience — channel-level, unverified
  for TrendSnip, risk not a blocker for a test.
Proven language (verified Oct 26 SEO update, all 3 TrendSnip clips
re-read verified): titles kept (all <60, keyword-front); descriptions
+ tags upgraded. Keep that exact pattern.
- Title template (<60 chars): `[Moment claim, host/subject front]`
  e.g. `Mark Zuckerberg's First Guinness` / `Bert Redoes His Street Interview`
  (Oct 26 verified titles: Zuck 35 chars, Redo, Rachael — all kept.)
- Description lead: `[Subject]'s [moment] on 2 Bears 1 Cave Ep. 344 —
  [one sentence]. Bert Kreischer and Tom Segura react.`
  Then: `#2BearsWeekly` (must be present; put it in the description
  lead block, not buried at the end where a truncation could lose it)
  Verified example (Zuck): "Mark Zuckerberg's first Guinness has to be
  real - Bert Kreischer and Tom Segura react on 2 Bears 1 Cave Ep. 344.
  #2BearsWeekly"
- Tags: `2BearsWeekly,2 Bears 1 Cave,Bert Kreischer,Tom Segura,[guest/subject e.g. Mark Zuckerberg],[moment keyword e.g. Guinness],comedy podcast,podcast clip`
  (8–9 tags — the Oct 26 verified sets.)
- Pinned comment: NONE REQUIRED.
- Disclosure: NONE FOUND.
- Bio/link check: Ep. 344 link in TrendSnip bio — verified; do not
  re-add it into every description unless the brief requires it (it
  requires the mention + hashtag per post, the LINK lives in the bio).

## 6. BILF Podcast — ROUTING CONFLICT, DO NOT TEMPLATE AS SETTLED
Read this before any BILF pack: map says TrendSnip; Oct 26 joined-brief
check says TrendSnip FAILS the account gate (30+ days old + prior
non-campaign posts; TrendSnip was 7 days old, all 23 uploads 2 Bears);
Oct 27 decision says ClipHustle, approved Akon EiGykNWhhN0 ONLY. The map
has not been updated and ClipHustle's lane is housing/building, not
podcasts. Main must confirm the route + update the map before I issue a
per-clip BILF pack for a channel. The template below is the METADATA
shape only, channel TBD by main.
Brief wins (dossier, joined guidelines):
- Approved episodes ONLY. Backstage video i7ycAayKHH4 is BANNED — the
  Oct 26 TrendSnip batch (kids, wife, tour) from it is BLOCKED, never
  upload/submit on any channel. The block is on the SOURCE, not the channel.
- "BILF Podcast" on screen in every clip; burned-in subtitles required.
- Tag the show + #bilfpodpartner in caption.
- 9:16, 15–60s: shortest complete moment at/above 15s, ending ~1s after
  payoff, never above 60s.
- Runback Discord join: DONE 2026-10-20 (bishal_sarkarr, onboarding
  complete). No bio-link, pinned-comment, or disclosure requirement
  found — CHECK AT SUBMIT TIME.
- Geo gate 40%+ US/UK/CA/AU; engagement floor 1.0% + ≥1 real comment per
  1,000 views (Oct 20 update, supersedes the old 0.5% figure).
- Title template (<60 chars): `[Akon moment claim] | BILF Podcast`
  e.g. `Akon Is Back: First Album in 20 Years | BILF Podcast`
  (only if the clip is actually from EiGykNWhhN0 and the claim is in it)
- Description lead: `BILF Podcast — Akon [moment in one sentence].
  [Show/topic keywords].`
  Then: `Tag the show + #bilfpodpartner` — the show tag wording must
  match the joined guidelines exactly; the dossier records "tag the
  show" without quoting a handle, so main/QC must confirm the handle
  from the guidelines before the first ClipHustle BILF upload. Do not
  guess a handle.
- Tags: `BILF Podcast,bilfpodpartner,Akon,[moment keyword],podcast clips,interview,hip hop`
  (bilfpodpartner as a tag does NOT replace #bilfpodpartner in the caption.)
- Pinned comment: NONE FOUND.
- Disclosure: NONE FOUND — check joined page at submit.

## 7. Jacob Nachinson — LedgerLens first (trading overflow lane, but Jacob is health/education)
Route first: LedgerLens FIRST. MotiveWave also carries Juvon, whose bio
rule conflicts with Jacob's bio rule below — do not route Jacob to
MotiveWave while that conflict stands.
Brief wins (joined brief, verified 2026-10-26):
- Logo on EVERY video (white/black PNGs in motivewave/source/jacob/).
- Tag @jacobnach on every video.
- Caption MUST begin "@jacobnach on YouTube" — no spam/unrelated text
  on that same line. This is a CAPTION-first-line rule: it governs the
  description's first line, not just a hashtag block at the end.
- Bio must start "Main YT: @jacobnach", include a health/wellness line
  ("Best Health/wellness page out here" or similar natural variation),
  plus clickable link https://www.youtube.com/@jacobnach.
- Minimum clip length 10s → ~11s floor, ending ~1s after payoff.
- Only Jacob's own channel (@jacobnach) footage. Value/education only.
  REJECTED: rizz/aura/glow/skull edits, commentary-style, low-quality /
  AI-slop, reposted edits, duplicate submissions (auto-ban risk).
- Geo gate 40%+ US/Tier-1 — channel-level, seed-dependent, cannot be
  fixed in metadata.
- Post-submit manual step: after 24–48h, send video analytics to the
  Support chat (main's step, not metadata, but the pack must not be
  called complete until main confirms it is diarised).
- Medical-claim caution: BPC-157, TB-500, GHK-Cu, KPV are NOT
  FDA-approved for these uses; no human trial tested the 4-stack
  together. No dosing instructions, no guaranteed outcomes in title /
  description / tags. Preserve Jacob's disclaimer framing. Do NOT title
  a clip "KLOW" — Jacob never says "KLOW" in the ranking video (0 hits
  in subtitles). Cut from the SUBS timeline (KPV ~01:21–01:50,
  TB-500 ~02:47–04:53, GHK-Cu ~06:10–06:45), not the description chapters.
- Title template (<60 chars): `[Peptide/topic + what Jacob actually says]`
  e.g. `KPV: The Master Anti-Inflammatory | Jacob Nach`
  e.g. `TB-500: The Coach, Not the Star Player | Jacob Nach`
  Never: "KLOW" titles, dosing claims, "FDA approved" claims.
- Description — FIRST LINE, verbatim rule:
  `@jacobnach on YouTube`
  Then lead: `Jacob Nach on [KPV / TB-500 / GHK-Cu] — [one sentence of
  the educational point]. Health, fitness and self-improvement.`
  Then: `Follow @jacobnach for more health and wellness content.`
  (Do NOT put a hook sentence before the @jacobnach line — the brief
  says the caption must BEGIN with it.)
- Tags: `Jacob Nach,peptides,KPV,TB-500,GHK-Cu,health,fitness,self improvement,wellness`
  (trim to the peptide actually in the clip + 4–5 lane tags; never tag
  a peptide the clip does not cover.)
- Pinned comment: NONE FOUND.
- Disclosure: NONE FOUND in brief/guidelines as read. Channel banner
  "Educational Content Only - Not Medical Advice" is NOT stated as a
  clip requirement — do not add it as a brief requirement, but main
  may keep it as channel banner text.
- Bio/link check: LedgerLens bio must start "Main YT: @jacobnach" +
  health line + clickable link — VERIFY in Studio before the next
  Jacob submit; the dossier does not record it as verified for LedgerLens.

## 8. ClipFarm x Solved w/ Mark Manson — TrendSnip (podcasts lane; MindBloom parked)
Brief wins (brief doc read in full 2026-10-25):
- Solved Podcast episodes on Mark's official channel ONLY. No other
  Mark footage, no outside sources — instant rejection.
- Mark's face MUST be in the first 5 seconds (edit rule; title must
  not promise a different opening).
- Subtitles on the WHOLE clip, big/readable/accurate.
- Caption MUST tag @solvedpodcast @markmanson (@solvedclips
  @iammarkmanson on YT); write your own caption, lead with the idea,
  no clickbait/misleading captions.
- NO ad reads / sponsor segments; NO brands in frame; NO cut that
  changes/misrepresents what Mark or a guest meant; NO mid-sentence /
  mid-thought cuts.
- Length: brief range ~20–60s (NOT minimum+1 blindly; a sub-20s cut
  fights the "complete idea" rule). End on the payoff line, abrupt,
  no end card.
- Platforms: YouTube Shorts + Instagram Reels. Topic match: YT =
  values/purpose/existential/personal growth; IG = dating/relationships.
  Same episode, different cut per platform.
- Audience 40%+ US/UK/CA/AU; engagement ≥0.20%; likes visible (hidden
  likes = rejected); posts stay up ≥30 days.
- Post-submit: submit on Whop, then open a ticket in Whop/Discord
  support once analytics + audience section has fully loaded (main's
  step; pack is not complete until diarised).
Proven pattern (watched top 6, 2026-10-26): Mark's face frame 1, bold
persistent top hook (keyword coloured), bold outlined captions whole
clip, abrupt payoff ending; split-screen/b-roll when the moment names
a celebrity/subject; word-by-word yellow highlight on split-screen cuts.
Do NOT copy the Lr13 outlier opening (graphic, not Mark's face) even
though it got 340k views — it would fail the brief's face-in-5s rule.
- Title template (<60 chars): `[Hard truth / problem / story point] | Mark Manson`
  e.g. `[One blunt reframing line, in Mark's words] | Mark Manson`
  (Lead with the idea, not with "Mark Manson explains…" filler.)
- Description lead: `Mark Manson on [values / purpose / growth topic] —
  [one sentence of the idea]. Solved Podcast clip.`
  Then: `@solvedpodcast @markmanson @solvedclips @iammarkmanson`
  (all four on YouTube; the brief lists the first two as MUST, the
  parenthetical adds the YT pair — include all four on YT.)
- Tags: `Mark Manson,Solved Podcast,personal growth,values,purpose,[topic keyword],self improvement,motivation`
- Pinned comment: NONE REQUIRED in brief as read (the ticket step is
  post-submit, not a pinned comment).
- Disclosure: NONE FOUND in brief as read — check joined page at submit.
- Bio/link: none required in brief as read.

## 9. Antoine Sallis — Founder Codex (make-money lane)
Brief wins:
- Caption: mention Antoine Sallis + tag @antoinesallis + drive to his
  IG, under ~100 chars (brief). This is a CAPTION constraint — the
  description's follow line must stay short; do not bury the tag in a
  long paragraph.
- Hashtags: 3–5, ALWAYS #AntoineSallis + 2–4 niche tags.
- Page bio tags @antoinesallis — checklist records verified at submit
  for Founder Codex, BUT the Oct 27 push-50 staging note says bio state
  "not re-checked" — RE-VERIFY before the next Antoine submit.
- NEVER: emojis anywhere, AI subtitles (burned captions OK), misleading
  claims, botting (instant permanent ban).
- Minimum 8s+ → ~9s floor, but shipped Oct 27 cuts run 21–26s
  payoff-complete, not padded. Floor is 8s; the cut ends ~1s after the
  payoff, never cut short to hit 9s.
- Daily cap (campaign, binds below channel cap): 1–3 clips/day/platform,
  2–3 hour gaps. Clips must stay live 30 days.
- Geo gate: 70% Tier-1 (US/UK/CA/AU) — hardest gate in this set,
  channel-level, cannot be fixed in metadata.
- Source: Content Banks ONLY (Drive/Dropbox list in dossier). The
  third-party biography file is QUARANTINED — never a source, never a
  metadata source either (do not lift titles from it).
- No pinned-comment, community-join, or disclosure requirement found —
  CHECK AT SUBMIT TIME. Music: no ban found, no explicit permission
  quoted — the Oct 27 pad+pulse bed is production practice, not a brief
  permission.
- Title template (<60 chars): `[Claim / lesson, Antoine's words]`
  e.g. `They Laughed at My Goals — It Fueled Me` (39, shipped Oct 27)
  e.g. `No Job? Projected Income Still Gets Funding` (43, shipped Oct 27)
  (Antoine's name belongs in the description/tag line, not forced into
  every title — the brief's name requirement is caption/tag, not title.)
- Description lead: `Antoine Sallis on [finance / credit / business /
  motivation topic] — [one sentence].`
  Then, short follow line (counts toward the ~100-char caption rule
  in spirit — keep the whole follow block tight):
  `Follow Antoine Sallis @antoinesallis on Instagram`
  Then: `#AntoineSallis #[niche] #[niche]`
  (3–5 hashtags total, #AntoineSallis always first.)
- Tags: `Antoine Sallis,finance,credit,business,motivation,[topic keyword],entrepreneur`
  (NO emojis in tags either — the brief ban covers the description;
  keep tags clean too.)
- Pinned comment: NONE REQUIRED.
- Disclosure: NONE FOUND — check joined page at submit.
- Bio/link check: Founder Codex bio @antoinesallis — RE-VERIFY (see above).

## 10. Reuben A Geimah — Reuben Geimah Clips / RepCircuit (self-improvement lane)
Brief status: public page has NO rules section (verified 2026-10-23):
no content rules, no hashtags, no tagging/pinned-comment requirements,
no follower/account-age minimums, no geo gates, no application step.
Reference materials (1 Google Docs file) are join-gated — CHECK ITS
CONTENT before cutting; this template must be re-issued if that doc
adds rules. Do not invent rules to fill the gap.
Money: YT $1.50/1K, min $1.50, max $150 (1,111 views after fee to unlock);
IG $2/1K; no TikTok tier. Budget ~$3,061 (map).
Proven language (Oct 26 research, title-inferred, NOT viewed):
median filtered clip 1,483 views, median duration 31s; top titles are
service/veteran-framed: "The Part of Service People Ignore",
"Why Vets Are Stuck in 'Survival Mode' After Service",
"The Uniform Comes Off", "Military Broke My Body in Ways Civilians
Don't See", all tagged @ReubenaGeimahOFC + #veterans #VAbenefits
#VAdisability in other clippers' titles. Mirror that language ONLY
where the clip actually is about service/veterans — Reuben's lane is
discipline/service/purpose motivational content, not generic motivation.
Minimum length UNVERIFIED — do not invent one; use the shortest
complete thought (research median 31s is a sample median, NOT a rule).
- Title template (<60 chars): `[Service / discipline point, in Reuben's words]`
  e.g. `The Part of Service People Ignore | Reuben Geimah`
  (If the clip is not service/veteran-framed, drop the veteran framing
  — do not force #veterans onto a general discipline clip.)
- Description lead: `Reuben Geimah on [discipline / service / purpose] —
  [one sentence of the point]. Founder and Army veteran, motivational
  clip.`
  Then: `Follow @ReubenaGeimahOFC for more` — ONLY if the joined doc /
  main confirms that handle is the required tag; the research sample
  shows other clippers using it, which is evidence of practice, not
  a brief requirement. Flag this distinction on the first Reuben pack.
- Tags: `Reuben Geimah,veterans,military,discipline,motivation,self improvement,purpose`
  (trim veteran tags if the clip is not veteran-framed.)
- Pinned comment: NONE FOUND (public page).
- Disclosure: NONE FOUND (public page) — check joined doc at submit.
- Bio/link: NONE FOUND (public page).

---

## Rest of the live map — template status (no invented briefs)

| Campaign | Channel(s) | Status for metadata |
|---|---|---|
| FundingPips | Founder Codex (proven; map assigned [] — main to restore or not) | FULL template below — dossier exists. Budget $46.07, volatile; fresh budget + accept check before ANY pack. Resources-changed rule: re-open campaign page at submit time. |
| ForgeGUI Clipping (Roblox) | ForgeGUI Clips / LootLocker (map: lootlocker; Scrub-or-Die also routed here per Oct 27 memory — keep the two campaigns' metadata separate, never cross-tag) | Template from checklist only (see below). Bio exact-text problem already solved: Studio rejects ">", Bishal approved dash version, published 2026-10-26. |
| Scrub or Die | ForgeGUI Clips / LootLocker (Oct 27: 3 Pending) | NO dossier, NO brief quotes in materials read. Titles shipped Oct 27 are clean ("Truck Leaves in 3 - I Made It Out Spotless \| Scrub or Die", 57 chars). Do NOT issue a full template until Researcher supplies the brief (required tags, min length, source rules). Interim rule: title pattern `[Moment] \| Scrub or Die`, no invented hashtags/tags. |
| Don Benitez Raids | PixelPlays | NO dossier / brief quotes in materials read. Map: $0.50/1K YT only, first-payout. Interim only: no template until Researcher dossier lands. |
| Fortnite Money Roll | Fortnite Money Roll Clips (new, Studio-created Oct 26) | NO dossier in materials read. Map: $1.00/1K, joined. Interim only. |
| La Martingale | (map live, no assigned channel in map) | Checklist only: French content for French audiences only; READ the Clipper Brief before publishing. No template until brief is read. |
| Gattouz0 | (map live, no assigned channel) | CONFLICT: map $0.20/1K vs Oct 26 live-page read $0.40/1K, min $40.00, max $40.01 (~111k views to unlock). Do NOT template as shippable until Researcher reconciles rate/min and supplies a brief. The Oct 26 verdict was SKIP on unlock math. |
| Gym Molly | RepCircuit (map verify) | Checklist only: dedicated page only; post every clip on ALL required platforms per brief. Full brief (Google Doc in join note) not quoted in materials read — no full template until read. |
| Bobby Chandler x Oceans.com | SeerSays (main house) + SeedThoughts (overflow, distinct edits only) | FULL template below — dossier exists. RECOVERY STILL BLOCKED on the "no reposted content" clarification (draft needs Bishal's go-ahead). No new Bobby pack should be treated as shippable until that clarification lands; metadata below is ready for when it does. |
| Juvon | — | CLOSED 2026-10-27: all 27 submissions Rejected, owner refunded remaining budget, campaign absent from Your Campaigns. NO template, NO new packs. Historical audit note only (see §C). |
| Arena Club, Boxabl x ASG, CLASH x HOH, Please Like Me, Daily Pastures, Warhammer | — | NOT live (dead / not-accepting / paused in map). No new templates. Checklist rules retained in the checklist file for any revival. |

### FundingPips — full template (dossier exists)
- Required overlay (on the reel, production): "10% OFF CODE: FPMOVEMENT".
- Caption MUST contain, in the caption NOT a comment (verbatim):
  `Get 20% on FundingPips funded accounts using Code AF527550`
- Minimum 20s → ~21s floor. Hyper-aggressive hook first 1–3s, fast cuts /
  pattern interrupts every 1.5–3s, no looping 3s backgrounds.
- Source: official content vault ONLY. Re-check brief/resources at submit
  time — FundingPips changed resources mid-flight and stale-vault clips
  were rejected twice ("resources changed please check the updates").
- Title (<60 chars): `[Trader / platform / psychology claim]`
- Description lead: `FundingPips [trader interview / platform mechanic /
  trading psychology point] — [one sentence].`
  Then verbatim: `Get 20% on FundingPips funded accounts using Code AF527550`
- Tags: `FundingPips,prop firm,funded account,trading,forex,trader,[topic keyword]`
- Pinned comment: NONE FOUND. Disclosure: NONE FOUND — check joined page.
- Bio/link: NONE FOUND. Demographics sharing required when asked.

### ForgeGUI Clipping — checklist template (brief via checklist, not a dossier)
- Bio (published, Bishal-approved dash version): `The Best AI Tool for Roblox Devs - forgegui.com`
  (Brief's ">" version is unpublishable in Studio — do not re-issue it.)
- CTA in every clip: mention ForgeGUI by name AND show the logo ≥3 seconds
  (production, but the pack must remind the cutter — metadata alone cannot satisfy it).
- Caption/description: natural comment + description mentioning ForgeGUI;
  the comment PINNED where the platform allows.
- Hashtags in EXACT order, #forgeguipartner FIRST after the post text
  (FTC disclosure — wrong placement = automatic rejection):
  `#forgeguipartner #robloxdev #roblox`
- Title (<60 chars): `[What the ForgeGUI demo does] | ForgeGUI`
- Description lead: `ForgeGUI [tool/demo point] — [one sentence]. Roblox dev tool.`
  Then: `#forgeguipartner #robloxdev #roblox` in that exact order.
- Tags: `ForgeGUI,Roblox,Roblox dev,game dev,AI tool`
- Source: provided ForgeGUI footage ONLY, lightly repurposed, actual
  product demo required — never raw re-upload.
- Max 3 posts/day/account; Discord join (BloxClips discord.gg/SGf2ADYjb8)
  is a stated requirement — main to verify join state before submit.
- Disclosure: the #forgeguipartner-first placement IS the FTC disclosure
  mechanism in this brief — do not add a second #ad line unless the
  joined page requires it.

### Bobby Chandler x Oceans.com — full template (for when recovery unblocks)
- Main house SeerSays first; SeedThoughts overflow = distinct edit of a
  distinct moment, never the same file. Fresh moments from KKJZyEZDQHQ
  ONLY; batch8 files are retired duplicates — never re-ship.
- Minimum ≥15s → ~16s floor, but do not cut a sermon thought mid-sentence
  to hit 16s (Bryan precedent in this lane).
- Caption tags @watchoceans + CTA in caption AND first line of description
  (verified on earlier clips). CTA verbatim:
  `To watch the rest of this sermon and see more content like this go to Oceans.com`
- CTA at end of video; on-screen captions in every clip.
- Bio link → Oceans.com: SeedThoughts verified; SeerSays UNVERIFIED in
  map notes despite a Bryan-section checklist record — RE-VERIFY in
  Studio before the next SeerSays Bobby submit (channel bio is
  channel-level, but the map flag stands until re-verified).
- Title (<60 chars, or thought-complete flag as with Bryan if the sermon
  point needs it): `[Sermon point] | Bobby Chandler`
- Description FIRST LINE: `@watchoceans — To watch the rest of this sermon and see more content like this go to Oceans.com`
  Then lead: `Bobby Chandler on [topic] — [one sentence].`
- Tags: `Bobby Chandler,sermon,faith,Christian sermon,Bible,[topic keyword],Oceans.com`
- Pinned comment: NONE FOUND. Disclosure: NONE FOUND — check joined page.
- BLOCKER (not metadata): "no reposted content" scope is unclarified;
  strictest reading applies until Bishal approves the clarification draft:
  no moment that has already shipped, in any edit, gets cut again.

---

## Audit — where recent clips' metadata fell short

### A. Oct 26 API audit (the only full description/tag audit on record)
Source: seo-updates-20261026.md — all 47 ledger submissions dated
2026-10-26 fetched live via API. Titles: ALL 47 already <60 chars, no
title changes needed. That is the good news, and it ends there.
13 clips FIXED (verified by re-read, descriptions 176–233 chars, tags corrected):
- Manson wave 2 ×3 (nzhFAwj4OcI, hKV97_kBWnw, JZLILetb5gA):
  descriptions were EMPTY. Fix added keyword-rich lead + required
  @solvedpodcast @markmanson @solvedclips @iammarkmanson. An empty
  description on a brief that REQUIRES those tags is a brief failure,
  not just an SEO miss.
- Antoine ×3 (SYglfclVKoQ, g1hdMYSFYvY, uIso8cNy0EE): descriptions
  were ONLY the follow line. Fix added keyword-rich lead, follow line
  preserved. Lesson for Antoine packs: the follow line is necessary
  but NOT a description — lead first, follow line after, hashtags after that.
- Reuben v2 ×3 (kBAMPemiS3s, brnx14JmnAI, cFvnk0ddclw): descriptions
  were ONLY the tag string, and tags were a SINGLE item (a comma-joined
  blob, not a tag set). Fix added keyword-rich lead, tag line preserved,
  tags replaced with a 6-tag set. Lesson: yt_upload --tags must be a
  real list — a single string with commas inside it is one broken tag,
  and it also breaks the "no commas inside tags" rule in the other direction.
- Boxabl thin ×4 (1yez-uu9Xvk, iE9ACiaAFTk, LiPuKMVMWBU, Rfv99flbeyw):
  generic one-liners. Fix added keyword-rich lead, @boxabl +
  #Boxabl #Casita #TinyHome preserved.
Already compliant at that audit: most Boxabl, Kyle, Jacob, ForgeGUI, Don,
Bryan, 2 Bears, Manson wave 1. Note the honest limit recorded at the
time: SEO fixes search/discovery metadata only; it does not fix the
Shorts feed test (click/retention + repurposed-content reach penalty),
which the 596-upload audit identified as the actual view bottleneck.
Metadata discipline is necessary, not sufficient.

### B. Oct 27 titles (ledger only — descriptions/tags NOT in ledger, so this is a title audit only)
- PASS (keyword-front, <60, claim-accurate on their face):
  Boxabl "Elon Musk's $50,000 Folding House | Boxabl" (42);
  Antoine "They Laughed at My Goals — It Fueled Me" (39),
  "No Job? Projected Income Still Gets Funding" (43);
  Kyle "50–60% of Amazon Returns Aren't Even Broken" (43),
  "Amazon Ships His Etsy Orders Too", "She Earns More Than Her Husband Now";
  Mr. Pa "I Unboxed Mr. Pa and Fell in Love Instantly" (43),
  "Everyone Wants Toys. I Want Mr. Pa", "Cream One Scores 9/10 — Rating Every Mr. Pa" (43);
  Scrub or Die "Truck Leaves in 3 - I Made It Out Spotless | Scrub or Die" (57).
- FLAG, not a fail (see §2): Bryan Wave 3 titles at 76–85 chars.
  These break the <60 SEO rule but follow the sermon-thought-complete
  pattern and Bishal's ships-as-cut order. Do NOT "fix" them by
  shortening in a pack without main/Bishal ordering it. If a future
  Bryan title CAN be shortened without cutting the thought, do that —
  but the thought, not the character count, decides.
- UNVERIFIABLE from the ledger (main to verify by post-upload API re-read,
  Oct 26 method, before calling any Oct 27 clip metadata-complete):
  - Mr. Pa Oct 27 ×3: do their descriptions carry #mrpa FIRST,
    @IconicDropsOfficial, and a Target CTA? Titles pass; the brief's
    hard items live in the description, and the ledger does not store it.
  - Antoine Oct 27 ×2: do they carry #AntoineSallis + 2–4 niche tags,
    the short follow line, and ZERO emojis? And is the Founder Codex
    bio @antoinesallis re-verified (Oct 27 staging note: "not re-checked")?
  - Kyle Oct 27 ×3: does every description contain "Check out Kyle's
    1:1 Coaching Program" in the description itself, not a comment?
  - Bryan Oct 27 ×6 (Wave 3, incl. clip C, ledger 308): bio link is
    verified, but the Bryan doc's tag/CTA wording is still UNVERIFIED —
    a pack cannot confirm what the doc has not been re-read to confirm.
  - Boxabl Oct 27: "Solving the Housing Crisis with Boxabl",
    "Boxabl Foldable Homes: Assembly Line", "Boxabl: More Than Just a
    Tiny Home", "Boxabl: Modular Homes Like Giant Legos" — these read
    like the pre-reinstatement factory-tour pattern, NOT celebrity-hook
    titles. If the clips behind them do not open on a celebrity in the
    first 2–3s from the pre-approved list, they fail the Oct 25
    celebrity-only rule regardless of title quality. Metadata cannot
    rescue a non-celebrity cut; QC/main must confirm the opening, not me.
- Pre-Oct 26 pattern that must not recur (from memory + checklist):
  titles = burned hook / moment title only, descriptions = one-line
  beat + brief mentions, tags = creator/product names only (5 tags on
  Boxabl, 6 on 2 Bears at the Oct 26 pre-audit baseline), no
  autocomplete/Trends pass, no seo.json. That baseline is exactly what
  the Oct 26 audit had to fix on 13/47 clips. The pack format above
  exists to stop that baseline from recurring.

### C. Historical gaps that are NOT live templates (do not re-open)
- Juvon (closed Oct 27): Oct 25 checker found ALL 6 latest clips
  carrying only "@cantfindjuvon" handle, full link
  https://www.youtube.com/@CantFindJuvon MISSING from descriptions;
  MotiveWave bio ended "Follow @dwnengine for more" (wrong handle);
  no disclosure language in descriptions; dedicated-page rule open.
  The campaign is now closed and all submissions Rejected on the
  owner's refund — these gaps are recorded here so the same checker
  blind spot (description_contains_any handle ≠ full link present)
  is not repeated on Jacob's bio-link rule or any future full-link rule.
- 2 Bears pre-Oct 26: tags were 4–7, descriptions thin — fixed Oct 26
  (8–9 tags, keyword lead + #2BearsWeekly). TrendSnip's token could
  not be fixed post-upload before its force-ssl re-auth — the reason
  the pre-upload pack rule exists.

## What I need from main / other factory agents (not decisions, just inputs)
1. Main: post-upload API re-read of every Oct 27 clip's description/tags
   (Oct 26 method), so §B's unverifiables become verified or fixed.
2. Researcher (now also Scout, merged 2026-10-27 20:59 IST): dossiers for
   Scrub or Die, Don Benitez Raids, Fortnite Money Roll, La Martingale
   (brief read), Gattouz0 (rate/min reconciliation), Gym Molly (brief doc
   read), and the Reuben joined doc — until those land, those campaigns
   get interim/no templates, not invented ones.
3. Researcher/main: Bryan doc re-read (tag/CTA wording, minimum length,
   geo gate, music, disclosure) and BILF route confirmation + show-tag
   handle from the joined guidelines.
4. Main: Founder Codex bio @antoinesallis re-verification; LedgerLens
   bio Jacob rule verification; SeerSays Oceans.com bio re-verification
   (Bobby, when recovery unblocks).
5. Cutter: every pack I issue travels with the cut file — a cut without
   its pack is not ready for main's upload step.

## Sources used
- campaign-dossiers/*.md (Boxabl, Bryan, Mr. Pa, 2 Bears, Antoine, BILF,
  Bobby, Manson, Jacob, FundingPips) + campaign-requirements-checklist.md
- channel-campaign-map.json (routing, lanes, budgets as recorded — map
  warmup numbers are stale vs upload-caps.json for raised channels;
  caps file governs guards, map governs routing unless a newer decision
  in MEMORY/dossiers supersedes it, as flagged for BILF and Bryan/MindBloom)
- seo-updates-20261026.md + channel-seo-20261026.md + youtube-seo v1.1.1
- factory/campaign-desc-rules.json (verbatim CTAs for Antoine, Boxabl,
  FundingPips, Kyle)
- submissions-ledger.json (308 entries; Oct 27 titles listed in §B)
- analytics/research-20261026-*.md (proven-language samples, with their
  own title-inferred / small-sample caveats preserved, not upgraded)
