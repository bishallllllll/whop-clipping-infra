# Submission Watcher — Stall-Guard Protocol
**Purpose:** Guarantee every uploaded clip gets submitted within its window.
**Applies to:** whichever watcher mechanism is chosen (email hook or poll cron).

## Core rules

### 1. One clip per browser task (isolation)
- NEVER batch multiple clips into one browser task.
- A stalled task blocks exactly one clip, never the batch.
- Task timeout: 12 minutes. If no completion report by then, kill and retry once.

### 2. Retry policy
- First attempt fails/stalls → wait 2 min → retry once with identical instructions.
- Second failure → mark clip `submit_failed`, notify user immediately (do not silently drop).
- Never retry more than twice per clip per window.

### 3. Reaper (safety net)
On every watcher wake-up, before processing new outbox files:
1. List all outbox files with `uploaded_at_ist` older than 20 minutes.
2. For each: check Whop submissions page for the URL.
3. If URL not found in submissions → re-trigger submission immediately (counts as attempt 1).
4. If URL found → move outbox file to `submitted/` (it was submitted but not cleaned up).

### 4. Window math
- Parse `uploaded_at_ist` and `window_minutes` from the outbox JSON.
- If `now - uploaded_at > window_minutes`: SKIP submission, move file to `expired/`, log it.
- Never submit an expired clip (Whop will reject it; wastes a browser task).
- Priority: process clips closest to expiry first.

### 5. Outbox lifecycle
- `queue/outbox/<video_id>.json` — new upload, needs submission.
- After confirmed submission → move to `queue/submitted/<video_id>.json`.
- After window expiry without submission → move to `queue/expired/<video_id>.json`.
- The relay daemon only pushes `outbox/`; watcher owns the moves.

### 6. Submission verification
- After browser task reports success, verify by checking the Whop submissions page for the URL.
- Only move to `submitted/` after verification. A task saying "done" without the URL
  visible on Whop = treat as failed, re-trigger.

### 7. Escalation
- If 3 consecutive clips fail submission → stop the watcher, notify user immediately.
  (Likely a Whop site issue or login expiry, not per-clip bad luck.)
- If relay heartbeat is stale >10 min → notify user (VM-side problem).

## Timing budget (30-min window)
- Upload → outbox push: ~1 min (runner + relay)
- Watcher wake-up: ~0 min (email hook) or ≤5 min (poll)
- Browser task: ~5 min typical, 12 min max (timeout)
- Verification: ~2 min
- Total typical: ~8 min. Worst case: ~20 min. Fits in 30.
