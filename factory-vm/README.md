# whop-clipping-factory

Autonomous clipping worker for the Whop Content Rewards factory. Runs on
`openshorts-spot-worker` (GCP g2-standard-4, L4 GPU), pulls jobs from the
`whop-factory-queue` repo, cuts clips with the v2 multimodal scorer, uploads
to YouTube, and reports results back via git.

## Layout

- `factory/` — clip pipeline (`batch_clip.py`, `score_moments.py`, `find_moments.py`)
- `yt_upload.py` — direct YouTube uploader (stdlib only; needs `yt-oauth.json` + `YT_CLIENT_SECRET`)
- `skills/` — yt-script hook scorer + yt-package title linter (used by batch_clip.py)
- `runner/factory_runner.py` — queue poller / cutter / uploader / reporter
- `setup_factory_vm.sh` — one-time VM setup (run with sudo on the VM)

## Job schema (`whop-factory-queue/queue/jobs/<name>.json`)

```json
{
  "job_id": "cliparena-20261018-arenaclub",
  "campaign": "arenaclub",
  "channel": "cliparena",
  "engine": "factory",
  "scorer": "multimodal-lite",
  "clips_per_source": 2,
  "source": {"type": "gdrive_folder", "url": "https://drive.google.com/drive/folders/..."},
  "privacy": "public",
  "status": "pending",
  "created_ist": "2026-10-18T06:15:00+05:30"
}
```

Source types: `gdrive_folder`, `gdrive_file`, `youtube`, `http`.

## Result schema (`whop-factory-queue/queue/done/<job_id>.result.json`)

```json
{
  "job_id": "...",
  "status": "done",
  "worker": "openshorts-spot-worker",
  "uploads": [{"file": "...", "title": "...", "url": "https://www.youtube.com/watch?v=...",
               "uploaded_at_ist": "...", "campaign": "...", "channel": "..."}],
  "errors": [],
  "finished_ist": "..."
}
```

Results are pushed incrementally after each upload so the 20-minute Whop
submit SLA stays alive.

## Secrets (never in this repo)

- `yt-oauth.json` → `~/workspace/whop-clipping/yt-oauth.json` (0600, owner copies via scp)
- `YT_CLIENT_SECRET` → `~/workspace/whop-clipping/.env` (0600, owner edits on the VM)
