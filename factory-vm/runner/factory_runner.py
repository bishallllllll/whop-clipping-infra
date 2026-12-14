#!/usr/bin/env python3
"""
Factory worker runner — polls the job queue repo, cuts clips with the
factory pipeline, uploads to YouTube, reports results back via git.

Runs as a systemd service (factory-runner.service). Single-worker design:
claims are exclusive, stale claims from this worker are reclaimed on boot.

Env (from ~/workspace/whop-clipping/.env or the service unit):
  FACTORY_WORKER_ID        worker name (default: openshorts-spot-worker)
  FACTORY_POLL_SECS        queue poll interval (default: 60)
  FACTORY_IDLE_SHUTDOWN_MIN  idle minutes before self-shutdown (default: 25)
  YT_CLIENT_SECRET         YouTube OAuth client secret (required for uploads)
"""
import json
import os
import shutil
import subprocess
import time
from datetime import datetime, timedelta, timezone

IST = timezone(timedelta(hours=5, minutes=30))
WORKER_ID = os.environ.get("FACTORY_WORKER_ID", "openshorts-spot-worker")
HOME = os.path.expanduser("~")
FACTORY_DIR = os.path.join(HOME, "workspace", "whop-clipping")
QUEUE_DIR = os.path.join(HOME, "queue")
VENV_PY = os.path.join(FACTORY_DIR, "venv", "bin", "python")
POLL_SECS = int(os.environ.get("FACTORY_POLL_SECS", "60"))
IDLE_SHUTDOWN_MIN = int(os.environ.get("FACTORY_IDLE_SHUTDOWN_MIN", "25"))


def now_ist():
    return datetime.now(IST).strftime("%Y-%m-%d %H:%M:%S IST")


def log(msg):
    print(f"[{now_ist()}] {msg}", flush=True)


def sh(cmd, env=None, cwd=None, timeout=7200):
    e = dict(os.environ)
    if env:
        e.update(env)
    return subprocess.run(cmd, capture_output=True, text=True, env=e, cwd=cwd,
                          timeout=timeout)


def load_dotenv():
    p = os.path.join(FACTORY_DIR, ".env")
    if not os.path.exists(p):
        return
    for line in open(p):
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            k, v = line.split("=", 1)
            os.environ.setdefault(k.strip(), v.strip().strip("'\""))


def git(*args):
    return sh(["git", "-C", QUEUE_DIR] + list(args), timeout=120)


def sync():
    r = git("pull", "--ff-only")
    if r.returncode != 0:
        log(f"git pull failed: {(r.stderr or '').strip()[:200]}")


def commit_push(msg):
    git("add", "-A")
    git("commit", "-m", msg)  # may fail when nothing to commit; push still runs
    r = git("push")
    if r.returncode != 0:
        log(f"git push failed: {(r.stderr or '').strip()[:200]}")
    return r.returncode == 0


def heartbeat(state):
    d = os.path.join(QUEUE_DIR, "heartbeats")
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, f"{WORKER_ID}.json"), "w") as f:
        json.dump({"worker": WORKER_ID, "state": state, "at_ist": now_ist()}, f)


def pending_files():
    d = os.path.join(QUEUE_DIR, "queue", "jobs")
    if not os.path.isdir(d):
        return []
    return sorted(os.path.join(d, f) for f in os.listdir(d) if f.endswith(".json"))


def reclaim_stale():
    """On boot, move this worker's unfinished claims back to pending."""
    c = os.path.join(QUEUE_DIR, "queue", "claimed")
    if not os.path.isdir(c):
        return
    moved = 0
    for f in os.listdir(c):
        if not f.endswith(".json"):
            continue
        p = os.path.join(c, f)
        try:
            j = json.load(open(p))
        except Exception:
            continue
        if j.get("claimed_by") == WORKER_ID:
            shutil.move(p, os.path.join(QUEUE_DIR, "queue", "jobs", f))
            moved += 1
    if moved:
        commit_push(f"reclaim {moved} stale claims from {WORKER_ID}")
        log(f"reclaimed {moved} stale claims (preemption recovery)")


def download_source(src, dest):
    os.makedirs(dest, exist_ok=True)
    t = src.get("type", "")
    url = src.get("url", "")
    if t == "gdrive_folder":
        r = sh(["gdown", "--folder", url, "-O", dest], timeout=7200)
    elif t == "gdrive_file":
        r = sh(["gdown", url, "-O",
                os.path.join(dest, src.get("name", "source.mp4"))], timeout=7200)
    elif t == "youtube":
        r = sh(["yt-dlp", "-f", "bv*[ext=mp4]+ba[ext=m4a]/b[ext=mp4]/b",
                "-o", os.path.join(dest, "%(title).40s.%(ext)s"), url],
               timeout=7200)
    elif t == "http":
        name = src.get("name") or url.split("/")[-1].split("?")[0] or "source.mp4"
        r = sh(["curl", "-sSL", "-o", os.path.join(dest, name), url], timeout=7200)
    else:
        log(f"unknown source type: {t}")
        return []
    if r.returncode != 0:
        log(f"source download failed: {(r.stderr or '')[-300:]}")
        return []
    files = []
    for root, _, fns in os.walk(dest):
        for fn in fns:
            if fn.lower().endswith((".mp4", ".mkv", ".mov", ".webm")):
                files.append(os.path.join(root, fn))
    return sorted(files)


def write_result(job, uploads, errors, status):
    d = os.path.join(QUEUE_DIR, "queue", "done")
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, f"{job['job_id']}.result.json"), "w") as f:
        json.dump({"job_id": job["job_id"], "status": status, "worker": WORKER_ID,
                   "uploads": uploads, "errors": errors,
                   "finished_ist": now_ist()}, f, indent=1)


def cut_and_upload(job, workdir):
    campaign, channel = job["campaign"], job["channel"]
    privacy = job.get("privacy", "public")
    uploads, errors = [], []
    srcs = download_source(job["source"], os.path.join(workdir, "source"))
    if not srcs:
        errors.append("no source files downloaded")
        return uploads, errors
    log(f"downloaded {len(srcs)} source files")
    for si, src in enumerate(srcs):
        outdir = os.path.join(workdir, f"clips-s{si}")
        os.makedirs(outdir, exist_ok=True)
        cmd = [VENV_PY, os.path.join(FACTORY_DIR, "factory", "batch_clip.py"),
               "--src", src, "--campaign", campaign,
               "--n", str(job.get("clips_per_source", 2)),
               "--out", outdir, "--scorer", job.get("scorer", "multimodal-lite")]
        log(f"cutting {os.path.basename(src)}")
        r = sh(cmd, env={"WHOP_MOMENTS_V2": "1"}, timeout=10800)
        if r.returncode != 0:
            errors.append(f"batch_clip failed on {os.path.basename(src)}: "
                          f"{(r.stderr or '')[-300:]}")
            continue
        man = os.path.join(outdir, "manifest.json")
        if not os.path.exists(man):
            errors.append(f"no manifest for {os.path.basename(src)}")
            continue
        for row in json.load(open(man)):
            clip = row["file"]
            up = sh([VENV_PY, os.path.join(FACTORY_DIR, "yt_upload.py"),
                     "--file", clip, "--channel", channel,
                     "--title", (row.get("title") or "clip")[:100],
                     "--description", (row.get("description") or "")[:4500],
                     "--tags", row.get("tags") or "",
                     "--privacy", privacy], timeout=1800)
            url = ""
            for line in (up.stdout or "").splitlines():
                if "youtube.com/watch?v=" in line:
                    url = line.strip().split()[-1]
            if up.returncode == 0 and url:
                ts = now_ist()
                uploads.append({"file": os.path.basename(clip),
                                "title": row.get("title"), "url": url,
                                "uploaded_at_ist": ts,
                                "campaign": campaign, "channel": channel})
                log(f"UPLOADED {url} @ {ts}")
                # incremental result push — keeps the 20-min submit SLA alive
                write_result(job, uploads, errors, status="running")
                commit_push(f"progress {job['job_id']}: {len(uploads)} uploaded")
            else:
                errors.append(f"upload failed {os.path.basename(clip)}: "
                              f"{(up.stderr or '')[-200:]}")
    return uploads, errors


def process(job_path):
    job = json.load(open(job_path))
    jid = job["job_id"]
    log(f"claiming {jid}")
    claimed = os.path.join(QUEUE_DIR, "queue", "claimed", os.path.basename(job_path))
    os.makedirs(os.path.dirname(claimed), exist_ok=True)
    job["status"] = "claimed"
    job["claimed_by"] = WORKER_ID
    job["claimed_at_ist"] = now_ist()
    json.dump(job, open(claimed, "w"), indent=1)
    os.remove(job_path)
    commit_push(f"claim {jid} by {WORKER_ID}")
    heartbeat(f"working:{jid}")
    commit_push(f"heartbeat {WORKER_ID} working {jid}")
    workdir = os.path.join(FACTORY_DIR, "work", jid)
    uploads, errors = cut_and_upload(job, workdir)
    write_result(job, uploads, errors, status="done")
    commit_push(f"done {jid}: {len(uploads)} clips, {len(errors)} errors")
    heartbeat("idle")
    commit_push(f"heartbeat {WORKER_ID} idle")
    log(f"finished {jid}: {len(uploads)} uploads, {len(errors)} errors")
    shutil.rmtree(workdir, ignore_errors=True)
    return True


def main():
    load_dotenv()
    if not os.environ.get("YT_CLIENT_SECRET"):
        log("WARNING: YT_CLIENT_SECRET not set — uploads will fail. "
            "Add it to ~/workspace/whop-clipping/.env")
    log(f"runner starting on {WORKER_ID}")
    for sub in ("queue/jobs", "queue/claimed", "queue/done", "heartbeats"):
        os.makedirs(os.path.join(QUEUE_DIR, sub), exist_ok=True)
    reclaim_stale()
    last_active = time.time()
    while True:
        try:
            sync()
            files = pending_files()
            if files:
                last_active = time.time()
                for fp in files:
                    sync()
                    if os.path.exists(fp):
                        process(fp)
                        last_active = time.time()
            idle_min = (time.time() - last_active) / 60
            if idle_min > IDLE_SHUTDOWN_MIN and not pending_files():
                log(f"idle {idle_min:.0f} min — shutting down")
                heartbeat("shutdown-idle")
                commit_push("idle shutdown")
                time.sleep(10)
                os.system("sudo -n /sbin/shutdown -h now")
                time.sleep(180)
            time.sleep(POLL_SECS)
        except Exception as e:
            log(f"loop error: {e}")
            time.sleep(POLL_SECS)


if __name__ == "__main__":
    main()
