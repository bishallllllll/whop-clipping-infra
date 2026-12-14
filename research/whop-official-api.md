# Whop Official API vs. Content Rewards — Research Brief (2026-10-16)

## TL;DR

**Whop's official developer API exposes ZERO Content Rewards functionality.** No campaign discovery, no campaign details, no joining, no clip submission, no submission status, and no content-rewards webhooks. This is verified three ways: (1) the complete resource map in the official API reference, (2) the `llms.txt` documentation index, and (3) the full webhook event catalog. Content Rewards is a separate app (docs file it under "third-party-apps") whose internals are web-only. Programmatic clipping work must therefore use the site's internal endpoints via an authenticated session (like the Apify actor already does) or browser automation — not the official API.

## 1. API surface (official)

| Item | Value |
|---|---|
| REST base (production) | `https://api.whop.com/api/v1` |
| REST base (sandbox) | `https://sandbox-api.whop.com/api/v1` |
| GraphQL endpoint | `https://api.whop.com/public-graphql` (requires API key even for introspection — verified with a live probe: returns `You must provide a valid App API Key`) |
| Versioning | Dated versions via `Api-Version-Date` header (e.g. `2026-07-01`); SDKs pin the version they were generated against |
| Pagination (REST) | `data[]` + `page_info` cursor; pass `first` (page size) and `after` (previous `end_cursor`) |
| Error format | `{ "error": { "type": "<machine-readable>", "message": "..." } }`, standard HTTP statuses |

### Auth schemes (5 credential types)

1. **Account API key** — server acts as your own business. Created at whop.com/dashboard → Account API Keys. `Authorization: Bearer <key>`. Keep server-side.
2. **App API key** — app acts across every account that installed it. Found in the app's dashboard under Environment variables (`WHOP_API_KEY`).
3. **OAuth token** — user signs in with Whop, grants scopes; token bounded by what that user can do. Flow documented in the OAuth guide.
4. **Account-scoped user token** — minted server-side via `POST /api/v1/access_tokens` (`company_id` + `user_id` + `scoped_actions`); 1-hour default, 3-hour max expiry.
5. **Account access token** — same minting endpoint, account-level with no user attached, for short-lived client use.
6. (In-app) **iframe user token** — short-lived JWT in `x-whop-user-token` header; verify with SDK (`verifyUserToken`), never mint.

Getting credentials: create a Whop account at whop.com/start, open the dashboard, create an Account API key (Admin role for first call, then narrow permissions). No paid plan or purchase required for API access — none documented.

Sources: https://docs.whop.com/developer/api/getting-started.md, https://docs.whop.com/developer/guides/auth-scoping

## 2. Endpoint table — Content Rewards relevance

There are **no Content Rewards endpoints** in the official API. The full Current-API resource list (from the API reference overview) is: Accounts, Users, Team Members, Members, Economic Intelligence, Webhooks, Stats, Verifications, Exports, Notifications, Payments, Payment Quotes, Refunds, Confirmation Tokens, Setup Intents, Payment Rules, Disputes, Dispute Alerts, Resolution Center Cases, Financial Activity, Payouts, Cards, Cashback Rules, Transfers, Deposits, Swaps, Trades, Products, Waitlist Entries, Variants, Promo Codes, Memberships, Reviews, Checkout Configurations, Shipments, Product Affiliates, Partner Referral Requests, Partners, **Bounties, Bounty Submissions**, People, Events, Ads (+ Ad Campaigns/Groups/Audiences/Pixels), Files, Media, External Accounts, Apps, Domains, App Builds, API Keys, API Logs, Permissions, Experiments, Feedback.

Closest official resources (none are Content Rewards):

| Method | Path | Purpose | Auth | Note |
|---|---|---|---|---|
| GET | `/api/v1/bounties` | List paid-task bounties | Bearer API key | Different product — brand-posted tasks with reviewed submissions, not CPM clip campaigns |
| GET/POST | `/api/v1/bounty_submissions` | List/create bounty submissions | Bearer API key | Task-based, not view-based payouts |
| GET | `/api/v1/entries` | List **waitlist** entries | Bearer API key | NOT content-rewards submissions — verified: "An entry represents a user's signup for a waitlisted plan" |
| GET | `/api/v1/ledger_accounts` | Check balance / ledger | Bearer API key | Useful for payout-balance reads only |

Source: https://docs.whop.com/api-reference/beta/overview, https://docs.whop.com/api-reference/entries/entry-created

## 3. Webhooks — no Content Rewards events

The complete webhook event catalog contains **no campaign/submission/payout-for-clipping events**. The only superficially similar ones:

- `entry.created / entry.approved / entry.denied / entry.deleted` → **waitlist entries**, not clip submissions (verified on the entry-created reference page).
- `payout.created / payout.updated / payout.reversed`, `deposit.succeeded`, `ledger_account.funds_available`, `financial_activity.funds_available` → general money movement, usable to watch your own Whop balance but not tied to campaign submissions.

There is no `campaign.created`, no `submission.approved/rejected`, no `payout` event scoped to Content Rewards. New-campaign detection and submission-status tracking cannot be done via webhooks.

Source: https://docs.whop.com/developer/guides/webhooks.md

## 4. Rate limits

- **REST `/api/v1`**: 600 requests/minute per API operation per credential (default). Exceeding returns `429` with `{"error": {"type": "rate_limit_exceeded", "message": "Try again in N seconds."}}`. Retry with backoff; never retry 401/403/validation errors unchanged.
- **GraphQL**: 10 requests per 10 seconds; query complexity max 1000, max depth 10; `429` on exceed.

Sources: https://docs.whop.com/developer/troubleshooting, https://github.com/whopio/developer-documentation/blob/HEAD/api-reference/graphql/rate-limits.mdx

## 5. SDKs

| Language | Package | Notes |
|---|---|---|
| TypeScript | `@whop/sdk` (npm) | Current; webhook helper `unwrapWebhook` from `@whop/sdk/helpers` |
| Python | `whop-sdk` (pip) | `whop_sdk.Whop(token=...)`; webhook `whop_sdk.lib.verify_webhook.unwrap`; user-token `whop_sdk.lib.verify_user_token` |
| Ruby | `whop_sdk` (gem) | |
| Rust, Go | clients exist (referenced in auth docs) | |
| MCP | `https://mcp.whop.com/mcp` / `/sse` | Wraps the same API — no additional Content Rewards coverage (noted in a community skill doc; not verified against official docs) |

Legacy SDK `@whop-apps/sdk` (App Mode / Company Mode) refers to the older API surface; current SDKs are `@whop/sdk` / `whop-sdk`.

Sources: https://docs.whop.com/developer/api/getting-started.md, https://docs.whop.com/developer/guides/webhooks.md

## 6. Pricing / plan requirements for API access

None found. The quickstart path is: free Whop account → dashboard → create API key. No paid Whop plan is documented as a prerequisite for API keys, webhooks, or the sandbox.

## 7. Explicit gaps — NOT available via official API

1. **Campaign discovery** — no endpoint; the public directory (~50 rotating campaigns) is web-only. → Use the Apify `fayoussef/whop-clipping-campaigns-scraper` actor (already wired) for scheduled discovery.
2. **Campaign details** (budget, CPM, rules, footage links) — no endpoint. Campaign pages live on the separate `contentrewards.com/c/campaigns/<uuid>` frontend. → Fetch via authenticated browser session; free Apify plan withholds campaign URLs/rules (ID→URL reconstruction works).
3. **Joining/applying to campaigns** — no endpoint; dashboard/web action only. → Browser task (main agent only).
4. **Submitting clips** — no endpoint; the "Submit clip" flow is an internal undocumented web endpoint behind the login session (a community note describes capturing it via Playwright, fragile and against ToS comfort zone). → Browser task (main agent only).
5. **Submission status (pending/approved/rejected)** — no endpoint, no webhook. → Browser task reads the Submissions page.
6. **Per-submission earnings** — no endpoint; only general ledger/payout resources. → Browser or dashboard read.

## 8. What could NOT be verified

- Whether the GraphQL schema contains any content-rewards types — introspection requires an API key, which was not available; the REST reference (authoritative, complete) has none, and GraphQL is described as covering the same platform surface.
- The exact internal web endpoints the Content Rewards frontend calls (would require a logged-in session capture; out of scope for text-only research).
- Whether Whop plans to add Content Rewards API coverage — nothing in the docs or changelog suggests it; the product is documented as a third-party-style app, not a core API resource.

## Recommendation for the subagent team

Treat Whop as **two systems**: (a) the official API — useful only for balance/payout reads (`ledger_accounts`, `payouts`) and nothing else in the clipping flow; (b) the Content Rewards web app — discovery via the Apify actor on a schedule (daily, `includeHistorical` on a paid plan eventually), join/submit/status via main-agent browser tasks only. Do not build against `entries`/`bounties` endpoints expecting Content Rewards data — `entries` are waitlists, `bounties` are a different product.
