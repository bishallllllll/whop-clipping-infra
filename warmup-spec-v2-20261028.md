# Warm-Up Spec v2 — REVISED 2026-10-28 (rewire)

Revised version of `warmup-protocol.md` (original preserved as
`warmup-protocol.md.bak-20261028-rewire`). This file does not overwrite
the original. Ownership model from v1 stands (Warm-Up owns checklist /
lane / account / queue / log; main is the hands in the signed-in browser;
a planned-but-not-executed session is MISSED, never progress; submits
always win over warm-up).

## Redefinition

Warm-up = niche research + account hygiene + repeat sessions. It is NOT
a distribution lever, NOT a one-and-done gate, and NOT a promise of
views, seed audience, monetisation, or protection from suppression.
No official YouTube warm-up protocol exists (research finding, not a
gap in this spec). Any claim of the form "YouTube requires X days / Y
watches" is UNVERIFIED folklore — durations in circulation conflict
(2–3 / 5 / 5–7 / 7 days) with no official tie-breaker. Do not quote
one as a rule.

## Per-account reality (the round-1 overstatement, corrected)

- Watch history is per GOOGLE ACCOUNT, not per channel. Jade Henry
  (your-email@example.com) owns 8 channels; bishalsarkar443 owns the
  rest. Round 1 logged 13 "per-channel" sessions, but sessions sharing
  one account share one history — 8 Jade Henry sessions are not 8
  channels' worth of distinct signal.
- From v2, the log's primary key is ACCOUNT + lane, with channels
  listed under it. A session counts once per account-lane, however many
  channels share that account and lane. Reporting "13 channels warmed"
  from round 1 is retired; the honest round-1 statement is: 2 accounts
  received first sessions, with the quality defects below.
- Where two channels on one account have DIFFERENT lanes, their
  sessions must be lane-separated and logged separately — mixed-lane
  browsing on one account dilutes the lane signal it was meant to build.

## Dose (v2 — repeat sessions over days)

Round 1 dose (one thin session per channel: 12–29 min, 4–6 videos,
0 comments) is a baseline, not a completion. v2 dose per account-lane:

- **Frequency:** repeat sessions over days (not one session and done).
  Minimum cadence for an active lane: 3 sessions/week until the lane
  has shipped 10 lane-pure Shorts, then 1–2/week maintenance. These
  numbers are a PROPOSED operational routine (UNVERIFIED as a YouTube
  requirement), set so sessions are consistent and loggable.
- **Session shape:** 20–30 min, in-lane originals only, autoplay OFF,
  watch full videos (not skims), genuine engagement only (a real like /
  comment where genuinely earned — 0 comments in round 1 is a thinness
  signal, not a target; mass, copy-paste, or sub-for-sub engagement is
  banned, as is any fake-engagement practice).
- **Originals, not reposts:** watch the creator's originals, not
  re-uploads or clip compilations of the same material.
- **Different titles per channel:** a session that repeats another
  channel's titles (SeerSays round 1 repeated SeedThoughts titles)
  does not widen the seed — it duplicates it. Each channel's session
  list must be checked against the sibling channel's list before
  execution.
- **No spillover counting:** autoplay spillover (≥7 round-1 sessions)
  does not count as watched. Only deliberately chosen, in-lane videos
  count. If autoplay ran, the session log must say so and exclude
  spillover titles from the count.
- **Lane-label vs campaign match:** the session's lane must match the
  channel's CAMPAIGN, not just its map lane label. LedgerLens round 1
  warmed trading while its campaign is Jacob — that session counts for
  trading research, not for Jacob lane preparation, and is logged as
  mismatched, not as a Jacob session.

## Round 2 (does not exist yet — schedule it, do not assume it)

Round 2 = repeat sessions under v2 rules for every active lane,
lane-separated per account, with the round-1 defects fixed
(autoplay off, no repeated titles, campaign-matched lanes). Blocked
channels (ClipCrave: no lane; RipVault: no route) cannot warm up in a
random niche — their status stays BLOCKED, reported weekly, never
filled with off-lane browsing.

## What warm-up explicitly does NOT promise

- Views, seed audience, or expansion of any specific Short.
- Monetisation, protection from suppression, or recovery of a
  zero-view channel.
- Any exemption from the per-clip spec, the QC gate, or the lane rules.
- A substitute for shipping lane-pure, original-value clips and
  measuring them. If warm-up sessions happen but no clips ship, nothing
  has been learned about distribution.

## Log format (v2 — replaces per-channel rows)

```
date_ist | google_account | lane | channels_covered | videos_deliberately_watched
(in-lane originals, titles) | autoplay_spillover_excluded | genuine_engagement
| sibling_title_overlap_check | lane_campaign_match | signal_after (homepage only —
never claimed as distribution cause) | verdict (VALID / THIN / MISMATCHED / MISSED)
```

An unlogged session did not happen. A THIN or MISMATCHED session is
logged as such and repeated, not upgraded in retrospect.


## HOTFIX 2026-10-28 — Seed widening & lane locks (Bishal order)
- SeerSays Round 2+ sessions: exclude all SeedThoughts Round 1 titles listed in channel-campaign-map.json seersays.warmup_seed_rule; a session repeating another channel's titles does not count as widening.
- ClipArena warm-up seed: gaming/G2G ONLY; the sports/cards seed profile is retired.
- PixelPlays alias: 'pixelpay' (@pixelplassss) = PixelPlays, ID UC0c-KeITm4FA0ELBoBV76nQ.
