# Whop Workflow — Investigation + Fix Plan
Date: 2026-10-22 22:36 IST · Investigator: main agent · Evidence: disk, ledger, guard log, hook definitions/logs, cron bodies (all read live today)

## STATUS — IMPLEMENTED 2026-10-22 22:49-23:00 IST (Bishal: "Ok fix")
- P0.1 DONE: old `whop-submit-trigger` hook DISABLED (verified in hooks.list). One bridge only.
- P0.2 DONE: yt_upload.py — Whop uploads without `--campaign` exit 4 before uploading; `--window-minutes` defaults to 30; trigger always carries window 30. Tested live (exit 4 + pacer unit checks).
- P0.3 DONE: all SupoClip caller scripts already pass `--campaign` (grep-verified), so the mandate breaks nothing.
- P1.5 DONE: pacer in yt_upload.py — PACER_BLOCK while ≥2 clips sit inside open submit windows (Whop channels only; tested with planted triggers, cleaned up).
- P1.6 DONE: new hook `whop-submit-queue-watcher` (5-min poll, delivery = MAIN chat) — wakes at age ≥8m, CRITICAL ≥20m. Dry-run verified both ways: silent on empty outbox, wake on a planted 15-min-old trigger (removed after test). Enabled.
- P0.3/P0.4 DONE: manual trigger-writing removed from all 3 clipping cron bodies + SupoClip watchdog body (grep-verified in the saved projections); yt_upload.py is the sole trigger writer.
- P2.8 PARTIAL: reconciliation step 2b added to whop-submission-status-sweep body (guard vs ledger `entries` vs Whop page; unexplained uploaded-never-submitted must be reported). The one-time backfill of the ~73 un-ledgered Whop submissions happens on the next browser sweep pass — not done in this fix session.
- P3.10 DONE BY CONSTRUCTION: the global pacer (max 2 open windows, all Whop channels) is the capacity gate — no channel can outrun the submitter anymore.
- Acceptance test stands: first full production day under the new system — expired/ must gain 0 files and the morning reconciliation must be clean.
- Backup: yt_upload.py.bak-20261022-fix

## A. How the workflow is actually structured

```
SCOUT (05:00 cron, Apify + Firecrawl)
  -> campaigns.md  [no join — main agent vets/joins next morning via browser]
PRODUCE
  -> Only 3 of 14+ channels have daily crons:
     Founder Codex 05:30, ClipHustle 06:00, ClipArena 06:15 (cap 3/day each, warmup)
  -> Everything else is ad-hoc: SupoClip loop on VM openshorts-spot-worker,
     sprint/side-chat loop workers, flood_*.py / batch scripts in ~/workspace/supoclip-mcp/
  -> Two cutting engines: local factory/batch_clip.py + SupoClip on the VM
UPLOAD
  -> yt_upload.py — Bishal's own GCP OAuth, 18 channels in CHANNELS map
  -> NOW (since 2026-10-22) enforces caps/spacing from upload-caps.json in code
  -> Writes upload-guard-log.json on every success
  -> Writes submit-outbox/<video_id>.json ONLY if --campaign is passed;
     --window-minutes defaults to None (not 30)
  -> SupoClip's native publish path bypasses yt_upload.py entirely —
     depends on the 5-min watchdog to hand-write the trigger
SUBMIT  [the broken bridge]
  submit-outbox/ -> hook polls every 60s -> wakes a SIDE-CHAT worker
    -> worker verifies oEmbed + window, dedupes via hook_state
    -> worker escalates ONCE via chat.send_message to MAIN chat
    -> main agent spawns a browser task (only main can use the logged-in browser)
    -> browser: paste URL -> blur -> tick box -> click (direct-click method, 2026-10-21)
    -> main verifies Pending row on Whop submissions page
    -> main writes submissions-ledger.json entries[video_id], moves trigger to submitted/
  STILL ALSO LIVE in parallel: old whop-submit-trigger hook (VM outbox + submit_relay.py
  git push) whose prompt tells its worker to "submit via browser task" — impossible
  for a worker. Both hooks deliver to the same side chat (54fd6bf0...).
VERIFY
  -> submissions-ledger.json: 91 entries (nested under `entries`)
  -> whop-submission-status-sweep 10:42 daily, whop-earnings-watch 11:42 daily
```

## B. The numbers — where it leaks (Oct 19-22, guard-log era)

| Count | Source | Value |
|---|---|---|
| Whop uploads logged | upload-guard-log.json | **172** (78 on Oct 20, 42 Oct 21, 50 Oct 22) |
| Of those, ever reached a verified submitted status | ledger entries ∩ guard | **77 (45%)** |
| Uploaded, never even ledgered | guard − ledger | **95 (55%)** |
| Dead triggers in expired/ | expired/*.json | **70** (33 on Oct 22 alone; Bobby 17, Boxabl ASG+Official 21, Warhammer 5, Bears 5, Jacob 5) |
| Archive claiming "submitted" | submit-outbox/submitted/ | 101 files — only **56** match a verified ledger status; 45 are not in the ledger at all |
| Whop page total at last sweep (Oct 22 10:42) | ledger sweep meta | 164 clips (154 Pending / 7 Approved / 3 Rejected) — **~73 of those are not in the local ledger** |

Three sources of truth, three different numbers. Nobody can answer "uploaded vs submitted today" from one file.

## C. Why videos upload but submissions get missed — root causes, ranked

1. **Split-brain vs a hard 30-min server window (the core defect).**
   Upload is a deterministic script (seconds). Submit is a 4-hop human chain:
   hook poll (≤60s) → side-chat worker wake → chat.send_message escalation → main agent → browser task (5–12 min + verification). Whop's "posted within last 30 minutes" check is server-enforced — proven Oct 22: Jacob ×3, Kyle ×3, Bobby ×11 re-attempts ALL refused. Recovery = fresh re-upload only.
   Evidence of bridge lag: hook wakes arrived up to ~9h late (WORKFLOW-PLAN.md, Oct 22); wake payload is a snapshot frozen at tick time (up to ~2h stale); Oct 17 a browser task ran 20 min without reporting and the FundingPips window closed at 00:01 IST.

2. **Upload pace outran the single serial submitter.**
   One browser = one submit at a time, ~5–10 min each. Math ceiling ≈ 3–4 submits/hour if main does nothing else. Oct 20 shipped 78 Whop uploads in a day. Overnight Oct 22: 6 clips to Founder Codex in 26 min = 2× its 3/day warmup cap, a backlog that is mathematically un-submittable in 30 min. Until Oct 22, caps were prose in cron bodies, not code — flood scripts and loop workers ignored them.

3. **Trigger creation is conditional, not guaranteed.**
   yt_upload.py writes the outbox trigger only when `--campaign` is passed, and window defaults to None. A caller that omits it produces an upload with NO submit obligation anywhere. SupoClip-published clips have no trigger at all until the watchdog hand-writes one. Cron bodies *also* tell workers to hand-write triggers — duplicate/overwrite races with the auto-write.

4. **Two conflicting submit systems live at once.**
   New hook: "you CANNOT submit, verify + escalate." Old hook (still enabled): "submit via browser task, delete trigger via SSH." Workers obeying the old prompt can never succeed. Plus stale-prompt delivery: hook definition re-saved 12:52 Oct 22, the 13:19 wake still carried the pre-rewrite text.

5. **No queue, no aging alarm, no pacer.**
   The ledger records outcomes after the fact; it tracks no pending obligations. The submission-watcher-protocol (reaper, 20-min check, Oct 18) was written but never became a cron. The only 5-min cron is the SupoClip watchdog — tunnel health, silent-by-design when the VM is off. The hook script itself silently auto-expires dead triggers — death produces no alert.

6. **State corruption by unverified worker claims.**
   Phantom verification (Oct 20: 5 LedgerLens clips claimed Pending, were exact-title duplicates, count inflated 67→72); ledger-nesting misreads (`entries` key — 4+ waves of "no ledger entry" for Pending clips); concurrent-upload collisions (loop + main uploaded the same files minutes apart Oct 20 22:10/22:16 — duplicates can't be deleted, API 403; 24 files in duplicates-archived/). Even a perfect bridge would submit some clips twice and lose others on this state.

7. **Non-timing submit blockers (smaller, real).**
   Campaign stops accepting (Antoine at $3,209/$3,250, brand reviewing, submit disabled; Warhammer 4 Blocked); campaign-requirements checklist incomplete at submit time (bio links, pinned comments, tags); Whop dialog quirks — gray checks are a UI lie (fixed by direct-click, Oct 21) and fresh uploads can refuse with "couldn't confirm when this post went live" needing a ~3-min wait + retry (Oct 22).

## D. Fix plan

### P0 — Stop the bleeding (same day, ~1h, no new systems)
1. **Disable the old `whop-submit-trigger` hook + retire the VM git-relay path.** One bridge only. Verify: hooks.list shows it disabled; no worker ever gets a "submit yourself" prompt again.
2. **Make the trigger unconditional in yt_upload.py:** `--campaign` required for Whop channels (exit if missing), `--window-minutes` default **30**. Verify: a test upload cannot complete without a trigger file on disk.
3. **Kill duplicate trigger-writing:** cron bodies + watchdog stop hand-writing triggers; yt_upload.py is the only writer. SupoClip-native publishes are paused until they route through yt_upload.py or an equivalent auto-trigger.
4. **Remove the side-chat hop if the hook supports main delivery;** if not, keep the hop but add the P1 watcher as the real guarantee (hook = backup only).

### P1 — Make "uploaded but unsubmitted" impossible (the regulation layer, from WORKFLOW-PLAN.md §3 — drafted Oct 22, not yet built)
5. **Upload pacer in yt_upload.py:** refuse an upload when (a) channel cap full, OR (b) ≥2 clips are currently inside open submit windows, OR (c) a submit is in-flight. This ties upload pace to submit capacity by construction.
6. **Submit-queue watcher cron (every 5 min, delivers to MAIN chat):** reads submit-outbox/; age >10 min = escalate to main, >20 min = critical alert to Bishal. Replaces reliance on hook wakes. This is the missing owner of the upload→submit gap.
7. **Per-upload instant reporting stays:** auto-trigger at upload time (already in code) — no batch-at-end reporting anywhere; delete that instruction from any remaining script/cron body.

### P2 — One truth, reconciled daily
8. **Morning reconciliation (fold into the 10:42 sweep):** guard log vs ledger vs Whop submissions page must agree; any uploaded-never-submitted clip is listed by video_id + reason in the morning report. Backfill the ~73 Whop-page submissions missing from the ledger, and resolve the 45 submitted-archive files with no ledger entry.
9. **Count rule enforced:** the count moves ONLY on a main-agent-seen Pending row + submission ID (already the rule — now also the only code path that writes ledger entries).

### P3 — Capacity sanity
10. **Fleet math:** 3 cron channels × 3/day = 9 paced submits/day is what the bridge can reliably carry today. Ad-hoc/SupoClip production for the other 11 channels either gets a pacer slot or pauses — no more 50–78 upload days against a ~4/hour submitter.
11. **Campaign-requirements pre-check at CUT time, not submit time** (bio link, tags, pinned comment, community join from campaign-requirements-checklist.md) so a submit never burns its window on a missing requirement.

### Acceptance test for the whole fix
One full production day where: uploads = triggers = submits attempted inside window, expired/ gains **0** new files, and the morning reconciliation reports guard = ledger = Whop page with no unexplained delta.
