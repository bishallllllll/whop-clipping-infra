# Whop Content Rewards — Data Layer Brief (2026-10-16)

## 1. The two properties

Content Rewards Inc (Delaware corp) now runs its own platform at **contentrewards.com**, separate from Whop Inc (payments/withdrawals only). A legacy Whop-hosted experience still exists inside whop.com. Source: https://contentrewards.com/terms (Creator Terms, updated 2026-10-04, §§1–3).

Campaign URL forms: `https://contentrewards.com/c/campaigns/<uuid>` (canonical) and `https://whop.com/apps/exp_<id>/` (legacy).

## 2. Public directory — pure HTTP works, no browser needed

All directory pages are **server-side rendered**; a plain GET returns campaign cards in the HTML (verified via text fetch, no JS):

| URL | Contents |
|---|---|
| `https://contentrewards.com/discover` | Mixed clipping+UGC, ~52 cards |
| `https://contentrewards.com/c/discover/clipping` | Clipping only, "100+ campaigns", 100 cards + "Load more" button |
| `https://contentrewards.com/c/discover/ugc` | UGC only, "100+ campaigns", 100 cards + "Load more" button |

Each card exposes: brand, Verified badge, campaign age, title, spent/total budget ("$13.2K /$17.5K"), creator count, $/1K rate. (Note: `https://whop.com/discover/content-rewards/` is just the Whop App Store listing with reviews — NOT the directory.)

**The Apify actor's trick** (per its README; actor is closed-source): "One request, no browser. Pure HTTP." It GETs the public directory page and parses the embedded campaign JSON, applying all filters/sorting locally. Key claims: the directory serves "one page at a time" (~50 rotating featured campaigns); **every filtered or paginated request from a logged-out visitor returns Forbidden** — so the actor never uses query-param filters or page params. `budgetSpentDeltaUsd` (payout since last run) is the burn-rate signal; `isNew` flags fresh launches. Free plan: 8 campaigns, links/rules withheld.

**Pagination limits:** SSR gives 52 (mixed) or 100 (clipping/UGC) cards; "Load more campaigns" implies a client-side fetch, almost certainly to a `/api/*` endpoint whose logged-out behavior is unknown. Clean server-side filter URLs (`/c/discover/clipping`, `/c/discover/ugc`) exist — prefer these over query params. Whether `/c/discover` differs from `/discover` is **unverified**.

## 3. Campaign page data (no login)

`GET https://contentrewards.com/c/campaigns/<uuid>` — server-rendered. Verified fields (on IShowSpeed x Expedia, `03bda4fd-…`): title, brand, description incl. VOD/source links, status ("Accepting clips"), platforms, creator count, **per-platform payout block** (type CPM, $/1K, min payout, max payout), budget spent + remaining ("$1,106 / $6,894 remaining"). Thumbnails via `crusercontent.com` CDN. **Gated behind "Join to unlock":** full rules text, reference files, creator requirements, leaderboard, performance stats. Logged-out pulls get the public description only — never the full brief.

## 4. Sitemap enumeration — the best discovery trick

`https://contentrewards.com/sitemap.xml` lists **~200+ campaign URLs** (`/c/campaigns/<uuid>`), plus `/c/discover`, `/c/discover/clipping`. Workflow: fetch sitemap → extract UUIDs → GET each page → parse. This bypasses the rotating-50 directory limit entirely, with zero pagination hacks.

## 5. Response schema (field names, from actor README)

`id`, `title`, `brand`, `payoutType` (cpm|perPost|retainer), `rewardPerThousandUsd`, `totalBudgetUsd`, `budgetSpentUsd`, `budgetLeftUsd`, `progressPercentage`, `estimatedViewsRemaining` (= budgetLeft/rewardPerThousand×1000), `socialPlatforms` (instagram/tiktok/youtube/x/facebook), `creatorsCount`, `requiresApplication`, `isVerified`, `fundedAt`, `campaignUrl`, `description`, `isLive`, `isNew`, `firstSeenAt`/`lastSeenAt`, `budgetSpentDeltaUsd`, `scrapedAt`. Recommended derived metric: burn $/day = budgetSpentDeltaUsd ÷ days since last run; days-of-budget-left = budgetLeft ÷ burn/day.

## 6. `/api/` endpoints — UNVERIFIED, do not rely on

Both `contentrewards.com/robots.txt` and `whop.com/robots.txt` declare `Disallow: /api/` — confirming an `/api/` path exists (it's what the SPA calls) but no public docs for any `contentrewards.com/api/*` route exist (GitHub + web search 2026-10-16). One repo (`mhammaddiranyeng-cell/claude_`, `notifier/whop_notifier.py`) hypothesizes `https://api.whop.com/api/v2/content_rewards/campaigns` but marks it an **explicit unverified placeholder**. Community sources say "Content Rewards is configured via Whop dashboard, not API" — no listing endpoint in the public Whop API as of now (**unverified**; worth one checked call with a real WHOP_API_KEY). The notifier repo's working fallback: `GET https://contentrewards.com/discover` + regex `"title"\s*:\s*"([^"]{3,120})"` over embedded JSON.

## 7. robots.txt / ToS stance (factual)

- `contentrewards.com/robots.txt`: `Allow: /`, `Disallow: /api/` (+ /confirmation, /dev, /home, /onboarding, /partners, /refer, /session-profile). Polite GETs of `/`, `/discover`, `/c/campaigns/*`, `/sitemap.xml` are **not disallowed**.
- `whop.com/robots.txt`: `Allow: /`, `Disallow: /api/`, `Disallow: /discover/search/*`.
- Creator ToS: **no anti-scraping clause found** (searched "scrap"/"automat"). §9 defines a 0–100 **Bot Score** fraud-risk score applied to *submissions* (view inflation, enforcement circumvention → flag/ban + forfeited earnings). Read-only directory browsing isn't addressed. Keep pulls to anonymous, rate-limited GETs of public pages; aggressive retrying against bot protection on logged-in flows is what the Bot Score watches.

## 8. Gaps (need browser/login or remain unknown)

1. Full rules text, briefs, reference files, creator requirements — login-gated.
2. Real-time burn — only computable by diffing runs.
3. `/c/discover` vs `/discover` difference — unverified.
4. "Load more campaigns" fetch endpoint — unidentified (likely `/api/*`).
5. Any official `api.whop.com` content-rewards endpoint — unverified.

## Key sources

- https://contentrewards.com/discover · /c/discover/clipping · /c/discover/ugc · /sitemap.xml · /robots.txt · /terms · /c/campaigns/03bda4fd-3474-4b1e-a914-88aaf3ac8372
- https://whop.com/robots.txt · https://whop.com/discover/content-rewards/ · https://docs.whop.com/llms.txt
- Apify actor README: https://apify.com/fayoussef/whop-clipping-campaigns-scraper
- https://github.com/mhammaddiranyeng-cell/claude_ (`notifier/whop_notifier.py`)
- https://github.com/organized-ai/hackathon-clipper-program (Whop API notes)

**Bottom line for the subagent team:** skip the Apify actor entirely for discovery — `GET /sitemap.xml` → extract UUIDs → `GET /c/campaigns/<uuid>` each gives the full public dataset (payout, budgets, creators, platforms, description) with plain HTTP. Use `/c/discover/clipping` for the card-level overview. Budget burn requires run-over-run diffing. Full briefs/rules always need a logged-in browser session.
