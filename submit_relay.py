#!/usr/bin/env python3
"""submit-relay daemon: guarantees per-upload outbox files reach git fast.

Watches the runner's outbox dir. Whenever a new <video_id>.json appears,
commits + pushes it to the queue repo within 60s so the submit watcher
(Muse side) sees it in time for 30-min windows. Writes a heartbeat.
"""
import json
import os
import subprocess
import time
from datetime import datetime, timezone

HOME = os.path.expanduser("~")
QUEUE_REPO = os.path.join(HOME, "queue")          # git repo root
OUTBOX_DIR = os.path.join(QUEUE_REPO, "queue", "outbox")
HEARTBEAT = os.path.join(QUEUE_REPO, "queue", "heartbeats", "submit-relay.json")
POLL_SECS = 30
PUSH_DEBOUNCE_SECS = 45  # max age of an unpushed outbox file before force-push


def log(msg):
    ts = datetime.now(timezone.utc).strftime("%H:%M:%S")
    print(f"[relay {ts}] {msg}", flush=True)


def git(*args):
    r = subprocess.run(["git", "-C", QUEUE_REPO] + list(args),
                       capture_output=True, text=True, timeout=120)
    return r


def heartbeat(state="alive", note=""):
    try:
        os.makedirs(os.path.dirname(HEARTBEAT), exist_ok=True)
        json.dump({"daemon": "submit-relay", "state": state, "note": note,
                   "ts_utc": datetime.now(timezone.utc).isoformat()},
                  open(HEARTBEAT, "w"), indent=1)
    except Exception as e:
        log(f"heartbeat failed: {e}")


def main():
    log("submit-relay starting")
    heartbeat()
    last_push = 0.0
    while True:
        try:
            os.makedirs(OUTBOX_DIR, exist_ok=True)
            files = sorted(f for f in os.listdir(OUTBOX_DIR) if f.endswith(".json"))
            # check git status for unpushed outbox files
            st = git("status", "--porcelain", "queue/outbox")
            dirty = bool(st.stdout.strip())
            now = time.time()
            if files and (dirty or (now - last_push) > PUSH_DEBOUNCE_SECS):
                # ensure files are fresh (not stale from a previous run)
                fresh = [f for f in files
                         if now - os.path.getmtime(os.path.join(OUTBOX_DIR, f)) < 3600]
                if dirty or fresh:
                    git("add", "queue/outbox")
                    c = git("-c", "user.name=muse-vm", "-c", "user.email=muse@vm",
                            "commit", "-m", f"relay: {len(files)} outbox uploads")
                    if c.returncode == 0 or "nothing to commit" in (c.stdout + c.stderr):
                        p = git("push", "origin", "HEAD")
                        if p.returncode == 0:
                            log(f"pushed {len(files)} outbox files")
                            last_push = now
                        else:
                            log(f"push failed: {(p.stderr or '')[-150:]}")
            heartbeat(note=f"outbox_files={len(files)}")
        except Exception as e:
            log(f"loop error: {e}")
            heartbeat(state="error", note=str(e)[:100])
        time.sleep(POLL_SECS)


if __name__ == "__main__":
    main()
