# WHOP CLIPPING — WORKFLOW PLAN (draft for Bishal's approval, 2026-10-22)

## 1. Why videos got uploaded, got views, and were never submitted

The failure is structural, not effort. Five causes, all verified today:

1. **Split-brain submission.** Uploads happen in worker-land (scripts, loops, timers).
   Submits can only happen in main-agent-land (the logged-in browser).
   The only bridge is a hook whose wake messages have arrived up to 9 hours late,
   repeatedly. When the bridge lags, the 30-minute window dies silently.
   Today: 47 uploads, ~29 windows died this way.
2. **Batch-at-end reporting.** Workers reported uploads when a batch finished,
   not when each upload landed. A report that arrives 40 minutes after an
   upload is a death certificate, not an alert.
3. **No queue, no aging alarm.** Nothing anywhere lists "uploaded, unsubmitted,
   window closes in N minutes." The ledger records outcomes after the fact;
   it tracks no pending obligations. Nobody — human or cron — was assigned
   to watch the gap between upload and submit.
4. **Uploads outran the submitter.** One browser submit takes ~5–10 minutes
   including retries. Uploading 6 clips in 26 minutes (done overnight)
   creates a backlog that is mathematically un-submittable inside 30-minute
   windows. Upload pace was never tied to submit capacity or channel caps.
5. **Infrastructure invisible.** The VM's state was known only when someone
   happened to look. The one watchdog that checks it was configured to treat
   "VM off" as benign and stay silent — so on a production day, an idle/stopped
   VM produced no signal to anyone. Files were scattered across 14 channel
   folders plus batch folders, so even "what is ready right now" had no
   single answer (today's 35-vs-100 count confusion came straight from this).

## 2. The pipeline (one direction, five stages)

```
SOURCE → CUT → DRIVE (master) → UPLOAD (paced) → SUBMIT (≤20 min) → VERIFIED (ledger)
```

- **SOURCE**: only campaign-approved source media, one folder per campaign.
- **CUT**: hook-first edit standard. A clip is "cut" only when its frame at 1s
  shows the burned-in hook — verified, not claimed.
- **DRIVE**: every finished clip goes to the Drive folder first. Drive copy is
  the master. Nothing uploads to YouTube that is not in Drive.
- **UPLOAD**: fired by the pacer (see §3.2), never by the cutting worker.
  One upload creates exactly one submit obligation with a deadline.
- **SUBMIT**: main agent only, via browser, inside the window, using the
  direct-click dialog method.
- **VERIFIED**: count moves only on a seen Pending row + the clip's own
  submission ID, written to the ledger. No other event moves the count.

## 3. The regulation layer (the missing piece — all new)

1. **Submit-queue watcher (every 5 min).** Reads the outbox. Any clip
   unsubmitted 10 minutes after upload escalates to the main agent;
   at 20 minutes it is critical. This replaces reliance on hook wakes —
   the hook stays as a backup, the timer is the guarantee.
2. **Upload pacer.** An upload fires only when ALL are true:
   (a) the target channel has cap room (upload-caps.json, rolling 24h),
   (b) fewer than 2 clips are currently inside open submit windows,
   (c) the submitter is not mid-submit on another clip.
   This makes "uploaded but un-submittable" impossible by construction.
3. **VM supervisor (every 15 min).** Expected VM state is derived from the
   sprint state file: production active → VM must be RUNNING (start it if
   not, and say so); last render >30 min ago and no queue → stop it.
   Any mismatch between expected and actual state is reported the same
   check it is found — never silent.
4. **Production checkpoint (every 15 min during a sprint).** Counts finished
   files per lane against target, from disk. A lane with zero new files in
   30 minutes gets its worker replaced automatically. Progress is measured
   in files, never in worker activity.
5. **Morning reconciliation (daily).** Ledger vs Whop submissions page vs
   upload-guard log: the three counts must agree. Any clip that was uploaded
   and never submitted is listed by video_id with the reason. Discrepancies
   reach Bishal in the morning report — he never discovers them by asking.

## 4. Roles

- **Cutting workers**: produce clips + manifests only. No uploads, no submits,
  no browser. A worker's claim is never evidence; the file on disk is.
- **Main agent**: owns uploads, submits, verification, the ledger, the VM,
  and campaign joins. The only submitter.
- **Watchers (cron)**: own the clocks — queue aging, VM state, production
  checkpoints, morning reconciliation. They alert; they do not submit.

## 5. Directory structure (proposed)

```
~/workspace/whop-clipping/
  sources/<campaign>/            raw source media — the only place it lives
  work/<campaign>/               transcripts, .ass files, segment maps
  clips/ready/<campaign>/        finished + hook-verified, awaiting Drive/upload
  clips/submitted/               local archive of submitted clips
  queue/                         one JSON per ready clip: file, title,
                                 description, campaign, target channel
  submit-outbox/                 live submit triggers        (exists)
  expired/                       dead triggers               (exists)
  submissions-ledger.json        single source of truth      (exists)
  upload-caps.json               channel caps                (exists)
  upload-guard-log.json          every upload, timestamped   (exists)
  state/                         vm-state.json, sprint-state.json, watcher logs
  campaigns.md                     campaign registry         (exists)
  edit-standard.md                 the edit standard         (exists)
  campaign-requirements-checklist.md                         (exists)
```

Every count anyone quotes comes from a named file in this tree:
readiness from `queue/`, submissions from `submissions-ledger.json`,
uploads from `upload-guard-log.json`, Drive contents from a Drive listing.
Nothing is counted from memory or from a worker's message.

## 6. What changes for Bishal

- One morning number set: developed / in Drive / uploaded / submitted /
  verified / died-with-reason. No other numbers exist.
- He never has to ask "is the VM on" or "what is the worker doing" —
  the supervisor and checkpoint watchers answer before he asks.
- If 100 is not reachable from current sources, the shortfall is reported
  as a number with the reason (source exhausted / caps), alongside which
  new campaigns were vetted and joined to widen supply.
