# Measurement Routine — REVISED 2026-10-28 (rewire)

## Owner and cadence

- **Owner: main agent only.** Only main has Studio browser access, and
  shown-in-feed / chose-to-view are Studio-only. The cutter never
  self-reports views; a worker's view claim without a Studio pull is
  not a measurement.
- **When (48h lag respected):** first read at 48–72h after upload,
  re-check at day 7, final call for search-matched clips at ~30 days
  (practice, not a rule). Do NOT judge a Short finally at 48h.
  Analytics API data lags ~48h — a pull inside that window is
  preliminary and must be labelled as such.
- **Cadence:** one Studio sweep per week covering every clip that hit
  a read point that week, plus the day-7 re-checks. No routine, owner,
  or cadence existed before this file — that is why 308 ledger rows
  sat unmeasured. The sweep is a standing job, not a one-off audit.

## What is pulled from where (never substitute one source for the other)

| Field | Source | Why this source |
|---|---|---|
| shown-in-feed | Studio (per-Short analytics) | API exposes NO shown-in-feed. |
| chose-to-view / viewed-vs-swiped (first 2s) | Studio | API exposes NO chose-to-view. |
| Retention shape (curve) | Studio | API gives averages only, not the shape. |
| Engaged views | Studio | Headline views overstate attention since Mar 2025 (any play = a view). |
| views, averageViewPercentage, averageViewDuration | Analytics API | API-supported; use as the cross-check, not the diagnosis. |
| impressions | NEITHER (do not pull) | Analytics API REJECTS the impressions metric. Do not record an impressions number from any other path and label it API. |
| Whop views / status | Whop submissions page (browser-verified) | Ledger status alone is not a view measurement. |

## How it lands in analytics/performance.csv

- Append/overwrite ONLY with real pulls. Columns stay as-is
  (video_id, channel_slug, campaign, ledger_status, uploaded_at_ist,
  collected_at_ist, analytics_lag_note, views_file, impressions_file,
  retention_file, whop_views_file).
- **Empty stays empty, never zero.** The current file has 308 rows
  with views/impressions/retention/Whop-views ALL EMPTY — that means
  unmeasured, not zero, and it must not be "fixed" by filling zeros.
  A zero is a measurement claim; an empty cell is honesty.
- Every pull records `collected_at_ist` and the lag note. A row whose
  collected_at is <48h after upload is marked PRELIMINARY.
- Ledger gap note: the ledger holds 308 entries vs Whop's 339
  (undercount 45; Pending off by 44) and 83/308 entries lack titles.
  Performance rows must be keyed by video_id, never by title alone,
  and a performance row must never be invented for a ledger entry
  whose video_id is unknown.

## Per-clip unlock tracker

For each shipped clip, one tracker row (new file per sweep, or an
appendix section — never by overwriting a measured row):

```
video_id | channel | campaign | unlock_threshold_views | measured_views
(source + date) | engaged_views | shown_in_feed | chose_to_view_pct |
retention_note | unlock_reached (YES/NO) | read_point (48-72h / day7 / day30)
```

Verified thresholds only (from dossiers / brief headers):
- Bobby Chandler x Oceans.com: 3,000 gross (~3,333 after Whop's 10% fee).
- Mr. Pa: 1,500 ($1.35 min at $0.90/1K).
- Boxabl Official: 2,222 ($1 min at $0.50/1K, urls.txt header).
- Bryan Loritts x Oceans.com: UNVERIFIED — leave TBD, do not copy
  Bobby's number.
- Every other campaign: TBD until its dossier states rate + minimum
  from the brief. A tracker row with a guessed threshold is worse than
  a tracker row with TBD.

## Diagnosis from a completed row

Apply the rewired plan §2 order: shown-in-feed first, then
chose-to-view, then retention shape, then topic ceiling. Record the
diagnosis code on the tracker row (SEED / HOOK / RETENTION / CEILING /
HEALTHY) so the experiment loop can count diagnoses instead of
re-arguing individual clips.
