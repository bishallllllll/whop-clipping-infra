# Whop Content Rewards — Community Tooling Brief (2026-10-16)

## 1. Tool table

| Name | Type | What it does | URL | Cost | Maintenance status |
|---|---|---|---|---|---|
| `fayoussef/whop-clipping-campaigns-scraper` | Apify actor (already in production) | Scrapes the public Content Rewards directory: reward/1K, total/spent/left budget, burn rate (`budgetSpentDeltaUsd`), platforms, payout type, creator count, campaign IDs, new-campaign detection | https://apify.com/fayoussef/whop-clipping-campaigns-scraper | $0.47/1,000 results; free plan limited to 8 campaigns, links+rules withheld | Community-maintained by fayoussef; 95 users, 26 monthly, 100% run success |
| `iainmacaskill/clipengine` | GitHub repo (Python CLI) | Closest complement to the scraper: discovers clipping bounties, EV-scores them, parses rules → compliance checklist, tracks budget history, alerts on launches, tracks submissions pending→approved→paid. Two paths: official API "Workforce Bounties" sync (`bnty_xxx` IDs) + public discover-feed parsing ranked by rate × budget × familiarity | https://github.com/iainmacaskill/clipengine | Free (license **not verified** — check before reuse) | 0 stars, 55 commits, created 2026-07-31, **pre-MVP** (network code tested against mocks only) |
| `preciousg10/whop-scout` | GitHub repo (Python, Playwright) | Logged-in campaign research: list pass (name/rate/budget/platforms/URL) + detail pass (pay unit, budgets, footage links, verbatim rules, participant count, deadline). Deliberately human-paced (visible Chromium, once-daily) | https://github.com/preciousg10/whop-scout | Free to view — **all-rights-reserved license, NOT reusable/redistributable** | Active ~Oct 2026 (28 commits, created 2026-08-23) |
| `ayeshahuriya45-alt/whop-clipping` | GitHub repo (Node.js, FFmpeg) | Cron-based clipping + auto-upload to YouTube/IG Reels; "fetch clips from Whop API" | https://github.com/ayeshahuriya45-alt/whop-clipping | Free/open source | Updated ~27 days ago; stars/quality **unverified** |
| `astrotobby` WHOP-PIPELINE | GitHub (Python script) | Safety/scoring core: campaign normalization, explainable scoring, clip validation, atomic JSON state, optional Telegram/Discord alerts. **Consumes** `campaign.json` — not a scraper | https://github.com/astrotobby/astro-blog/blob/HEAD/WHOP-PIPELINE.md | Free; needs own bot token/webhook | Updated ~8 days ago |
| Whop official hosted MCP | MCP server | Official agent interface to the Whop API (payments, products, memberships…). Two-step confirm for consequential ops. **No Content Rewards coverage** — Whop docs: "endpoints that need a first-party whop.com session are excluded" | https://mcp.whop.com/mcp · repo https://github.com/whopio/whop-mcp-server · docs https://docs.whop.com/developer/guides/ai_and_mcp | Free; browser OAuth (requests full `admin` scope) | Active (repo updated ~Oct 2026; 4 stars, auto-generated mirror) |
| `furkankoykiran/whop-mcp` | MCP server (community) | 31 tools: payments, memberships/licenses, products, promo codes, affiliates, reviews. Seller-side only | https://github.com/furkankoykiran/whop-mcp | Free; `WHOP_API_KEY` | 6 stars, created 2026-03-05 — **appears inactive since launch** |
| `isaiahdupree/whop-mcp` | MCP server (community) | Claims 118 tools (docs internally inconsistent: CLAUDE.md says 55, DOCS.md says 110). Widest seller-side coverage incl. courses, forums, analytics | https://github.com/isaiahdupree/whop-mcp | Free; `WHOP_API_KEY` | 1 star, 6 commits, created 2026-03-27 — early-stage |
| `whop-sdk` (Python, official) | PyPI client | Typed sync+async client for Whop REST API (payments, plans, products, memberships, transfers/payouts, webhooks, courses, forums…). **No Content Rewards endpoints** | https://pypi.org/project/whop-sdk/ · source https://github.com/whopio/whopsdk-python | Free; API key as `Whop(token=…)` | **Active — v2.5.0 released Oct 14, 2026** |
| `@whop/sdk` (TS, official) | npm client | Same API coverage as Python; Node 20+/Bun/Deno/Workers | https://www.npmjs.com/package/@whop/sdk · source https://github.com/whopio/whopsdk-typescript | Free; API key / OAuth | Active (Fern-generated 1.x line) |
| `@whop/cli` (official) | npm CLI | `whop login --method oauth`, products/checkout commands | https://www.npmjs.com/package/@whop/cli | Free | Active (v0.25.0 seen) |
| Zapier — official Whop app | No-code integration | 14 triggers (new member, payment completed/failed/refunded, disputes, waitlist…) + actions (add free days, create promo code…). Good for payout/member alerts → Discord/Slack/Sheets | https://zapier.com/apps/whop | Zapier plans (free 100 tasks/mo) | Official & active |
| Make — Whop apps | No-code integration | 2 **community** listings (free one by StartIntegrate/MAXMEL Tech; paid one by Codex Solutions Intl. requiring access code) | https://www.make.com/en/integrations/whop-community | Make plans (free 1,000 ops/mo) | Community; module coverage **unverified** |
| n8n | No-code integration | **No official node.** Options: generic HTTP Request node + API key, or community node `n8n-nodes-cortana-ai` (bundles a Whop resource) | https://github.com/agentkong/n8n-nodes-cortana-ai | Free/self-host | Community; currency **unverified** |
| OpenClip | Paid tool + MCP | AI clipping tool + remote MCP (https://openclip.app/mcp): VOD → ranked viral moments → captioned 9:16 clips. Has Whop-clipping guides. Production tool, **not** a campaign-alert bot | https://openclip.app | Paid (subscription + credits) | Active (2026) |

### Confirmed gaps
- **No dedicated Whop Content Rewards campaign-alert bots found** (Discord/Telegram/budget trackers). Telegram bots surfaced are unrelated reward-farm spam, not Whop-connected. Our daily Apify scout is currently filling this gap.
- **No Content Rewards endpoints in Whop's public API** (verified three ways). Campaign listing/join/submission are dashboard/browser-only. Community workarounds scrape internal web endpoints via logged-in sessions — fragile and ToS-grey; not recommended.
- **Pipedream**: workflows shutting down (Oct 2026) — do not build new on it.

## 2. Recommendation — top 3 for automated campaign discovery + monitoring

1. **`fayoussef/whop-clipping-campaigns-scraper` (Apify) — keep as the production discovery path.** Already wired into the daily 05:00 IST scout. Only maintained, working public-directory pull: payout/1K, budgets, burn rate, new-campaign flags. Free plan withholds links/rules — mitigated by reconstructing URLs as `contentrewards.com/c/campaigns/<id>`.
2. **`iainmacaskill/clipengine` (GitHub) — best complement, evaluate before adopting.** EV scoring by rate × remaining budget, launch alerts, compliance gating, submission tracking pending→approved→paid. Caveats: pre-MVP, license unverified, 0 stars. Suggested use: trial as a scoring/alert layer on top of the Apify scout output.
3. **Zapier official Whop app — for operational alerting plumbing.** Route payout/member webhooks to Discord/Telegram/Sheets. Not campaign discovery, but the most reliable no-code path for money-side notifications.

**Not recommended:** all MCP servers (none cover Content Rewards — seller-side only); `preciousg10/whop-scout` (all-rights-reserved license); Make/n8n community nodes (unverified); Pipedream (shutting down).

## Key structural fact

Whop's public API has zero Content Rewards endpoints, so fully-automated campaign join/submission will always need either (a) main-agent browser tasks (current design — keep), or (b) fragile logged-in scraping (not recommended). Discovery is automatable (Apify); submission stays human/browser.
