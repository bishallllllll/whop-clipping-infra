#!/usr/bin/env python3
"""
Factory runner for openshorts-spot-worker (GCP g2-standard-4, L4).

Phone-home job-queue consumer. The VM never accepts inbound connections:
it polls a GCS bucket for pending jobs, cuts + uploads, reports back,
and shuts itself down after IDLE_MINUTES with no work (spot-friendly).

Queue layout (bucket BUCKET):
  jobs/pending/<job_id>.json      <- job specs (dropped in by the owner/queue)
  jobs/done/<job_id>.json         <- processed jobs
  results/<job_id>/report.json    <- per-job report (clip list, video URLs, errors)
  results/<job_id>/manifest.json  <- batch_clip.py manifest copy
  results/<job_id>/log.txt        <- runner log for the job
  footage/                        <- source footage staged here (gs:// path in job)
  workers/<hostname>-heartbeat.json

Job spec (jobs/pending/<job_id>.json):
  {
    "job_id": "fc-20261017-a",
    "src": "gs://whop-factory-queue/footage/antoine-ep5.mp4",
    "campaign": "antoine",
    "channel": "founder-codex",
    "n": 8,
    "scorer": "multimodal-lite",        # optional; default from env
    "privacy": "public",                # optional, default public
    "playlist": "",                     # optional
    "submit_to_whop": true              # for the report (main agent submits)
  }

No secrets live on the runner's queue side: channel OAuth comes from
/opt/factory/secrets/yt-oauth.json (placed manually by the owner).
"""
import json, os, shutil, socket, subprocess, sys, time, traceback, uuid
from datetime import datetime, timezone

FACTORY = os.environ.get("FACTORY_DIR", "/opt/factory")
BUCKET = os.environ["BUCKET"]
IDLE_MINUTES = int(os.environ.get("IDLE_MINUTES", "20"))
DEFAULT_SCORER = os.environ.get("SCRAPER_DEFAULT", "multimodal-lite")
HOST = socket.gethostname()
VENV_PY = os.path.join(FACTORY, "venv", "bin", "python")
WORK = os.path.join(FACTORY, "work")
SECRETS = os.path.join(FACTORY, "secrets", "yt-oauth.json")

def gs(*args, check=True, capture=True):
    p = subprocess.run(["gsutil", *args], capture_output=capture, text=True)
    if check and p.returncode != 0:
        raise RuntimeError(f"gsutil {' '.join(args)} failed: {p.stderr.strip()}")
    return p

def now():
    return datetime.now(timezone.utc).isoformat()

def log(msg):
    print(f"[{now()}] {msg}", flush=True)

def heartbeat(state, detail=""):
    doc = {"host": HOST, "state": state, "detail": detail, "ts": now()}
    tmp = f"/tmp/hb-{uuid.uuid4().hex}.json"
    with open(tmp, "w") as f:
        json.dump(doc, f)
    gs("cp", tmp, f"gs://{BUCKET}/workers/{HOST}-heartbeat.json")
    os.remove(tmp)

def pending_jobs():
    try:
        p = gs("ls", f"gs://{BUCKET}/jobs/pending/", check=False)
        return sorted(p.stdout.split()) if p.stdout.strip() else []
    except Exception:
        return []

def run_batch(job):
    jid = job["job_id"]
    jdir = os.path.join(WORK, jid)
    shutil.rmtree(jdir, ignore_errors=True)
    os.makedirs(jdir)
    out = os.path.join(jdir, "out")
    os.makedirs(out)
    joblog = os.path.join(jdir, "job.log")

    log(f"job {jid}: downloading {job['src']}")
    src_local = os.path.join(jdir, "src.mp4")
    src = job["src"]
    if src.startswith("gs://"):
        gs("cp", src, src_local)
    else:
        subprocess.run(["wget", "-q", "-O", src_local, src], check=True)

    log(f"job {jid}: clipping ({job['campaign']}, n={job['n']}, scorer={job.get('scorer', DEFAULT_SCORER)})")
    env = dict(os.environ, WHOP_MOMENTS_V2="1")
    with open(joblog, "w") as lf:
        proc = subprocess.run(
            [VENV_PY, os.path.join(FACTORY, "factory", "batch_clip.py"),
             "--src", src_local,
             "--campaign", job["campaign"],
             "--n", str(job["n"]),
             "--out", out + "/",
             "--scorer", job.get("scorer", DEFAULT_SCORER)],
            env=env, stdout=lf, stderr=subprocess.STDOUT, text=True)
    if proc.returncode != 0:
        raise RuntimeError(f"batch_clip failed (rc={proc.returncode}); see job.log")

    with open(os.path.join(out, "manifest.json")) as f:
        manifest = json.load(f)

    log(f"job {jid}: uploading {len(manifest)} clips -> {job['channel']}")
    uploads = []
    env2 = dict(os.environ, YT_OAUTH_FILE=SECRETS)
    for row in manifest:
        fpath = row["file"]
        desc = row.get("description", "") or ""
        tags = ",".join(row.get("tags", []) or [])
        proc = subprocess.run(
            [VENV_PY, os.path.join(FACTORY, "yt_upload.py"),
             "--file", fpath,
             "--channel", job["channel"],
             "--title", row["title"],
             "--description", desc,
             "--tags", tags,
             "--privacy", job.get("privacy", "public")] +
            (["--playlist", job["playlist"]] if job.get("playlist") else []),
            env=env2, capture_output=True, text=True)
        video_url = ""
        if proc.returncode == 0:
            video_url = extract_video_url(proc.stdout + proc.stderr)
        uploads.append({
            "file": os.path.basename(fpath),
            "title": row["title"],
            "video_url": video_url,
            "ok": proc.returncode == 0,
            "err": (proc.stderr.strip()[-500:] if proc.returncode else ""),
        })
        log(f"job {jid}: {row['title'][:60]} -> {'OK ' + video_url if video_url else 'FAILED'}")

    report = {
        "job_id": jid, "host": HOST, "ts": now(),
        "campaign": job["campaign"], "channel": job["channel"],
        "clips": len(manifest), "uploads": uploads,
        "submit_to_whop": job.get("submit_to_whop", True),
        "urls": [u["video_url"] for u in uploads if u["video_url"]],
    }
    rep_local = os.path.join(jdir, "report.json")
    with open(rep_local, "w") as f:
        json.dump(report, f, indent=1)
    gs("cp", rep_local, f"gs://{BUCKET}/results/{jid}/report.json")
    gs("cp", os.path.join(out, "manifest.json"), f"gs://{BUCKET}/results/{jid}/manifest.json")
    gs("cp", joblog, f"gs://{BUCKET}/results/{jid}/log.txt")
    # archive the job spec itself
    gs("mv", f"gs://{BUCKET}/jobs/pending/{jid}.json", f"gs://{BUCKET}/jobs/done/{jid}.json")
    shutil.rmtree(jdir, ignore_errors=True)
    log(f"job {jid}: DONE ({sum(u['ok'] for u in uploads)}/{len(uploads)} uploaded)")
    return report

def extract_video_url(text):
    for line in text.splitlines():
        line = line.strip()
        if "youtube.com/watch" in line or "youtu.be/" in line:
            return line.split()[-1] if " " in line else line
    return ""

def main():
    os.makedirs(WORK, exist_ok=True)
    log(f"runner up on {HOST}; bucket gs://{BUCKET}; idle shutdown {IDLE_MINUTES}m")
    idle_since = time.time()
    while True:
        try:
            heartbeat("idle")
            jobs = pending_jobs()
            if not jobs:
                if time.time() - idle_since > IDLE_MINUTES * 60:
                    log(f"idle {IDLE_MINUTES}m: shutting down (spot savings)")
                    heartbeat("shutdown")
                    time.sleep(2)
                    subprocess.run(["sudo", "shutdown", "-h", "now"])
                    return
                time.sleep(60)
                continue
            idle_since = time.time()
            job_uri = jobs[0]
            jid = os.path.basename(job_uri).removesuffix(".json")
            heartbeat("running", jid)
            tmp = f"/tmp/job-{jid}.json"
            gs("cp", job_uri, tmp)
            with open(tmp) as f:
                job = json.load(f)
            job.setdefault("job_id", jid)
            try:
                run_batch(job)
            except Exception as e:
                log(f"job {jid}: FAILED {e}")
                traceback.print_exc()
                gs("mv", job_uri, f"gs://{BUCKET}/jobs/done/{jid}-FAILED.json")
            os.remove(tmp)
        except Exception as e:
            log(f"loop error: {e}")
            time.sleep(60)

if __name__ == "__main__":
    if "BUCKET" not in os.environ:
        sys.exit("BUCKET not set (source /etc/factory.env)")
    main()
