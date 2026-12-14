# Whop Clipping Infra

Sanitized snapshot of Bishal's Whop Content Rewards clipping operation code,
exported 2026-12-14 so the infrastructure can be cloned and rebuilt.
Companion repo: `whop-clipping-factory` (the autonomous VM worker piece).

## Layout

- `*.py` (root) — upload pipeline (`yt_upload.py`, `up.py`, `upload_from_pack`-style
  helpers), campaign tooling (`campaign_budget_check.py`, `render_map.py`,
  `scout_whop.py`, `scrape_whop_public.py`), health checks
  (`workflow_doctor.py`, `requirements_check.py`, `pipeline_stall_check.py`),
  OAuth helpers (`oauth_connect.py`, `reauth_analytics.py`, `vm_oauth_merge.py`).
- `*.md` (root) — operating docs: workflow plans, edit standard, campaign
  vetting/requirements checklists, clip-cutter checklist, strategy notes,
  `campaigns.md` registry, `channel-campaign-map.md`.
- `channel-campaign-map.json`, `upload-caps.json`, `requirements-rules.json`,
  `batch-state-template.json` — operational config (channel/campaign routing,
  caps). Contains channel IDs as routing config; account emails scrubbed to placeholders, no credentials.
  config; no credentials.
- `dashboard/` — dashboard snapshot builder/checker code (`check.py`,
  `verify_push_diff.py`, …). Data payloads/snapshots excluded.
- `factory/` — moment finding/scoring, batch clipping, description writer.
- `factory-vm/` — spot-VM factory runner, setup scripts, `requirements.txt`,
  `.env.example`, owner setup docs.
- `supoclip-mcp/` — SupoClip cutting/upload helper scripts.
- `campaign-dossiers/`, `briefs/`, `channel-keywords/`, `research/`,
  `cron-bodies-20261028/` — campaign dossiers and reference docs.

## Fresh-clone setup

1. Python 3.11+. Core scripts are stdlib-only; the factory/ASR pieces need
   `factory-vm/requirements.txt` (faster-whisper, ctranslate2, numpy, av,
   onnxruntime, yt-dlp, gdown, python-dotenv, requests). `ffmpeg` must be on PATH.
2. Recreate credentials locally — none are in this repo:
   - `yt-oauth.json` (0600) next to `yt_upload.py`: per-channel YouTube OAuth
     `refresh_token` + `client_id`, obtained via `oauth_connect.py` /
     Google Cloud Console OAuth consent for each channel account.
   - Env var `YT_CLIENT_SECRET`: the Google OAuth client secret, used for
     token refresh (see `factory-vm/.env.example`; copy to `.env`, never commit).
   - Any other service keys the scripts reference are read from environment
     variables or local credential files at runtime.
3. Paths in several one-off scripts are absolute (`/home/hatch/workspace/...`);
   adjust `BASE`/path constants to your clone location.
4. State files (ledgers, queues, outbox, batch state) are created at runtime;
   start from `batch-state-template.json` and the campaign map.

## Deliberately excluded from this export

- All credentials: `yt-oauth.json`, `yt-at.json`, `pkce.json`, `.env` files,
  tokens, cookies, client secrets, session files.
- Media: source/clip videos, batch folders, channel working directories.
- Runtime state & logs: submissions ledger, production queue, upload guard
  log, doctor reports, dashboard snapshot payloads, `__pycache__`, venvs.
- Backups (`*.bak-*`) and one-off data dumps (public inventory scrapes).

A secret scan (token prefixes `ya29.`/`1//`/`ghp_`/`sk-`/`AIza`/`GOCSPX-`,
secret-assignment patterns, long-string review) was run over this exact file
set before pushing; no credential values were found. No code needed redaction:
secrets were already read from env/local files, never hardcoded.
