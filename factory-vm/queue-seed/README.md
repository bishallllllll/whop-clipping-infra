# whop-factory-queue — job queue protocol

The main agent (Muse) writes batch files here. The VM runner
(`whop-clipping-factory/runner/factory_runner.py`) polls, claims, executes,
and reports back — all via git.

## Layout

- `queue/jobs/<batch>.json` — pending batches (written by Muse, one per day or per run)
- `queue/claimed/<batch>.json` — claimed by a worker (moved by runner)
- `queue/done/<job_id>.result.json` — results, pushed incrementally per upload
- `heartbeats/<worker>.json` — worker liveness (state + IST timestamp)

## Batch file schema (`queue/jobs/<batch>.json`)

```json
{
  "batch_id": "2026-10-18-morning",
  "created_ist": "2026-10-18T05:30:00+05:30",
  "jobs": [
    {
      "job_id": "cliparena-20261018-arenaclub",
      "campaign": "arenaclub",
      "channel": "cliparena",
      "engine": "factory",
      "scorer": "multimodal-lite",
      "clips_per_source": 2,
      "source": {"type": "gdrive_folder", "url": "https://drive.google.com/drive/folders/..."},
      "privacy": "public",
      "status": "pending"
    }
  ]
}
```

Source types: `gdrive_folder` | `gdrive_file` | `youtube` | `http`.
`campaign` must match a key in `batch_clip.py` CAMPAIGNS.
`channel` must match a key in `yt_upload.py` CHANNELS.

## Result schema (`queue/done/<job_id>.result.json`)

```json
{
  "job_id": "cliparena-20261018-arenaclub",
  "status": "done",
  "worker": "openshorts-spot-worker",
  "uploads": [
    {"file": "arenaclub-clip-01.mp4", "title": "...",
     "url": "https://www.youtube.com/watch?v=...",
     "uploaded_at_ist": "2026-10-18 07:12:44 IST",
     "campaign": "arenaclub", "channel": "cliparena"}
  ],
  "errors": [],
  "finished_ist": "2026-10-18 07:40:02 IST"
}
```

Results are pushed after EVERY upload (not just at batch end) so the
20-minute Whop submit SLA stays alive. The main agent polls `queue/done/`
during a run and submits each URL within 20 min of `uploaded_at_ist`.

## Claiming

Single-worker design: the runner moves a batch file from `queue/jobs/` to
`queue/claimed/` (stamping `claimed_by` + `claimed_at_ist`) and pushes.
On boot it reclaims its own stale claims (spot preemption recovery).
