# Whop Content Rewards — Data Layer Brief
Research date: 2026-10-16. Purpose: enable browser-free campaign data pulls
(payout rates, budgets, burn, rules) for the clipping pipeline.

## 1. Site map: two properties, one company

Content Rewards Inc (Delaware corp, Beverly Hills) now runs its own platform at
**contentrewards.com**, separate from Whop Inc (which handles payments/withdrawals).
There is also a legacy Whop-hosted experience inside whop.com. Source:
https://contentrewards.com/terms (Creator Terms, updated 2026-10-04, sections 1 & 3).

URL forms for the same campaign:
- New canonical: `https://contentrewards.com/c/campaigns/<uuid>`
- Legacy Whop app-store form: `https://whop.com/apps/exp_<id>/`
  (the Apify actor's example output uses `campaignUrl:
  https://whop.com/apps/exp_FeigepAu1zjagM/`)

## 2. Public directory (no login needed) — pure HTTP works

All of these are server-side rendered; a plain GET returns the campaign cards
in the HTML (verified 2026-10-16 via text fetch, no JS execution):

| URL | What it shows |
|---|---|
| `https://contentrewards.com/discover` | Mixed clipping+UGC, ~52 campaign cards |
| `https://contentrewards.com/c/discover` | (in sitemap; presumed same as /discover — UNVERIFIED) |
| `https://contentrewards.com/c/discover/clipping` | Clipping only, "100+ campaigns", 100 cards + "Load more campaigns" button |
| `https://contentrewards.com/c/discover/ugc` | UGC only, "100+ campaigns", 100 cards + "Load more campaigns" button |

Each card exposes: brand name, Verified badge, campaign age, title,
spent/total budget (e.g. "$13.2K /$17.5K"), creator count, $/1K rate.

### The Apify actor's trick (fayoussef/whop-clipping-campaigns-scraper)
Per its README (actor is closed-source; apify.com was not fetchable from here,
so this is per-README, not source-verified): "One request, no browser. Pure
HTTP." It GETs the public directory page above and parses the embedded campaign
JSON, then applies all filters/sorting locally. Key README claims:
- Whop serves the directory "publicly one page at a time" (~50 featured campaigns,
  rotating set).
- "Every filtered or paginated request from a logged-out visitor" returns
  **Forbidden** — so the actor does NOT use query-param filters or page params;
  it takes the single public page and filters in code.
- `includeHistorical` builds a private archive across runs (campaigns that rotate
  off the page); `budgetSpentDeltaUsd` = payout since last run (burn-rate signal);
  `isNew` flags launches since previous run.
- Free plan: 8 campaigns max, campaign link + rules withheld. Paid unlocks full.

### Pagination / filtering limits
- Server-rendered pages give 52 (mixed) or 100 (clipping/UGC) cards; beyond that
  a "Load more campaigns" button implies a client-side fetch — almost certainly
  to a `/api/*` endpoint (see §5). Logged-out filtered/paginated requests 403
  per the actor README (UNVERIFIED independently).
- Clean server-side filter URLs exist — use these instead of query params:
  `/c/discover/clipping` and `/c/discover/ugc`.

## 3. Campaign page data (no login needed)

`GET https://contentrewards.com/c/campaigns/<uuid>` — server-rendered. Fields
visible without login (verified on 03bda4fd-3474-4b1e-a914-88aaf3ac8372,
IShowSpeed x Expedia, 2026-10-16):
- title, brand (org) name, campaign description text incl. VOD/source links
- status ("Accepting clips"), accepted platforms (instagram/tiktok/youtube icons)
- creator count ("43 creators are earning here")
- per-platform payout block: payout type (CPM), "Per 1K views" $X.XX,
  Min payout $, Max payout $
- budget: "$1,106 $6,894 remaining" (spent + remaining)
- thumbnail via `crusercontent.com` CDN:
  `https://crusercontent.com/cdn-cgi/image/width=1080,quality=75,format=auto,onerror=redirect/<org-uuid>/campaigns/thumbnails/<file>.webp`

GATED behind "Join to unlock" (login required): full rules text, reference
materials/files, creator requirements, top-clippers leaderboard, performance
stats. The Apify actor's `description` field = the public description only;
full brief text is NOT obtainable logged-out.

## 4. Sitemap enumeration (best discovery trick — no pagination needed)

`https://contentrewards.com/sitemap.xml` lists every public campaign URL
(`<loc>https://contentrewards.com/c/campaigns/<uuid></loc>`), ~200+ entries
(counted 2026-10-16; page truncated at ~200 in fetch but the file is complete).
Also lists `/c/discover`, `/c/discover/clipping`, articles, marketing pages.
WORKFLOW: fetch sitemap → extract `/c/campaigns/<uuid>` locs → GET each page →
parse card fields. This bypasses the rotating-50 directory limit entirely.

## 5. Response schema (field names)

From the Apify actor's documented output (per its README):
`id`, `title`, `brand`, `payoutType` ("cpm" | "perPost" | "retainer"),
`rewardPerThousandUsd`, `totalBudgetUsd`, `budgetSpentUsd`, `budgetLeftUsd`,
`progressPercentage`, `estimatedViewsRemaining` (= budgetLeft/rewardPerThousand*1000),
`socialPlatforms` (["instagram","tiktok","youtube","x","facebook"]),
`creatorsCount`, `requiresApplication`, `isVerified`, `fundedAt`, `fundedAgo`,
`campaignUrl`, `description`, `thumbnail`, `brandAvatar`, `whopExperienceId`,
`isLive`, `isNew`, `firstSeenAt`, `lastSeenAt`, `budgetSpentDeltaUsd`,
`scrapedAt`.

Derived metrics worth computing per run: burn $/day =
budgetSpentDeltaUsd / days-since-last-run; days-of-budget-left =
budgetLeftUsd / burn-per-day.

## 6. `/api/` endpoints — UNVERIFIED, do not rely on

- Both `contentrewards.com/robots.txt` and `whop.com/robots.txt` contain
  `Disallow: /api/` — confirms an `/api/` path exists on both hosts (it is what
  the SPA calls), but crawlers are asked not to touch it. No public docs for
  any contentrewards.com `/api/*` route were found (GitHub + web search,
  2026-10-16).
- One GitHub repo (`mhammaddiranyeng-cell/claude_`, file
  `notifier/whop_notifier.py`) hypothesizes an official endpoint
  `https://api.whop.com/api/v2/content_rewards/campaigns` — the author marks it
  explicitly as an UNVERIFIED PLACEHOLDER. Do not use without verification
  against https://docs.whop.com with a real API key.
- Official Whop API docs: https://docs.whop.com (llms.txt index available).
  Community skill repos state "Content Rewards is configured via Whop dashboard,
  not API" — no content-rewards listing endpoint in the public Whop API as of
  2026-10-16 (UNVERIFIED — worth one checked call with WHOP_API_KEY).

## 7. robots.txt / ToS stance (factual, brief)

- `https://contentrewards.com/robots.txt`: `User-Agent: *, Allow: /`,
  `Disallow: /api/`, plus /confirmation, /dev, /home, /onboarding, /partners,
  /refer, /session-profile. Sitemap declared. → Polite GETs of public
  pages (/, /discover, /c/campaigns/*, /sitemap.xml) are NOT disallowed.
- `https://whop.com/robots.txt`: `Allow: /`, `Disallow: /api/`,
  `Disallow: /discover/search/*`.
- Creator ToS (https://contentrewards.com/terms): no anti-scraping clause found
  (searched "scrap", "automat"); Section 9 defines a 0–100 **Bot Score**
  fraud-risk score applied to *submissions* (view inflation, circumvention of
  enforcement → flag/ban + forfeited earnings). Read-only directory browsing is
  not addressed by the ToS. Note: aggressive retrying against bot protection on
  logged-in flows is exactly what the Bot Score watches — keep data pulls to
  anonymous, rate-limited GETs of public pages.

## 8. Gaps / what still needs a browser (or login)

1. Full rules text, briefs, reference-material files, creator requirements —
   gated behind Join (login). Directory cards only carry payout/budget/counts.
2. Real-time budget burn between runs — only computable by diffing runs.
3. Whether `/c/discover` differs from `/discover` — unverified.
4. The client-side "Load more campaigns" fetch endpoint — unidentified (likely
   `/api/*`, logged-out behavior unknown).
5. Any official `api.whop.com` content-rewards endpoint — unverified.

## Sources
- https://contentrewards.com/discover
- https://contentrewards.com/c/discover/clipping
- https://contentrewards.com/c/discover/ugc
- https://contentrewards.com/sitemap.xml
- https://contentrewards.com/robots.txt
- https://contentrewards.com/terms
- https://contentrewards.com/c/campaigns/03bda4fd-3474-4b1e-a914-88aaf3ac8372
- https://whop.com/robots.txt
- https://whop.com/discover/content-rewards/ (Whop App Store listing, NOT the directory)
- https://docs.whop.com/llms.txt and
  https://docs.whop.com/memberships-and-access/third-party-apps/content-rewards
- Apify actor README: https://apify.com/fayoussef/whop-clipping-campaigns-scraper
  (contents supplied in parent context; page not directly fetchable here)
- https://github.com/mhammaddiranyeng-cell/claude_ (`notifier/whop_notifier.py`:
  uses https://contentrewards.com/discover, extracts `"title"` from embedded JSON)
- https://github.com/organized-ai/hackathon-clipper-program (Whop API endpoint
  table; "Content Rewards is configured via Whop dashboard, not API")
