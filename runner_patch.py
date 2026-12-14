"""Patch factory_runner.py: upload-limit handling + per-upload outbox."""
import sys

p = '/home/muse/workspace/whop-clipping/runner/factory_runner.py'
src = open(p).read()

# 1. Add rate-limit markers + outbox dir near top (after QUEUE_DIR definition)
old = 'QUEUE_DIR = os.path.join(HOME, "queue")'
new = '''QUEUE_DIR = os.path.join(HOME, "queue")
OUTBOX_DIR = os.path.join(QUEUE_DIR, "queue", "outbox")
# YouTube daily upload cap signal — stop the batch, do NOT retry
UPLOAD_LIMIT_MARKERS = ["exceeded the number of videos", "uploadLimitExceeded"]
# Campaigns with a hard 30-min upload->submit window
WINDOW_30MIN = {"boxabl", "kylekirshner", "kyle_kirshner", "fundingpips",
                "pleaselikeme", "please_like_me", "maxim"}'''
assert old in src, "QUEUE_DIR not found"
src = src.replace(old, new, 1)

# 2. cut_and_upload: add rate_limited flag
old = '''def cut_and_upload(job, workdir):
    campaign, channel = job["campaign"], job["channel"]
    privacy = job.get("privacy", "public")
    uploads, errors = [], []'''
new = '''def cut_and_upload(job, workdir):
    campaign, channel = job["campaign"], job["channel"]
    privacy = job.get("privacy", "public")
    uploads, errors = [], []
    rate_limited = False'''
assert old in src, "cut_and_upload head not found"
src = src.replace(old, new, 1)

# 3. Upload success: write outbox file; failure: detect limit -> break
old = '''            if up.returncode == 0 and url:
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
    return uploads, errors'''
new = '''            if up.returncode == 0 and url:
                ts = now_ist()
                vid = url.split("v=")[-1].split("&")[0]
                camp_key = campaign.lower().replace(" ", "").replace("-", "_")
                rec = {"file": os.path.basename(clip),
                       "title": row.get("title"), "url": url, "video_id": vid,
                       "uploaded_at_ist": ts,
                       "campaign": campaign, "channel": channel,
                       "window_minutes": 30 if camp_key in WINDOW_30MIN else None}
                uploads.append(rec)
                log(f"UPLOADED {url} @ {ts}")
                # per-upload outbox — the submit trigger surface
                try:
                    os.makedirs(OUTBOX_DIR, exist_ok=True)
                    json.dump(rec, open(os.path.join(OUTBOX_DIR, f"{vid}.json"), "w"), indent=1)
                except Exception as e:
                    log(f"outbox write failed: {e}")
                # incremental result push — keeps the 20-min submit SLA alive
                write_result(job, uploads, errors, status="running")
                commit_push(f"progress {job['job_id']}: {len(uploads)} uploaded")
            else:
                err_txt = (up.stderr or "")
                if any(m in err_txt for m in UPLOAD_LIMIT_MARKERS):
                    rate_limited = True
                    errors.append(f"UPLOAD LIMIT HIT on {channel}: daily cap reached, stopping batch")
                    log(f"UPLOAD LIMIT HIT on {channel} - stopping batch, no retry")
                    break
                errors.append(f"upload failed {os.path.basename(clip)}: "
                              f"{err_txt[-200:]}")
        if rate_limited:
            break
    return uploads, errors, rate_limited'''
assert old in src, "upload loop tail not found"
src = src.replace(old, new, 1)

# 4a. Caller 1 (batch path)
old = '''            uploads, errors = cut_and_upload(job, workdir)
            all_uploads.extend(uploads)
            all_errors.extend(errors)
            write_result(job, uploads, errors, status="done")'''
new = '''            uploads, errors, rate_limited = cut_and_upload(job, workdir)
            all_uploads.extend(uploads)
            all_errors.extend(errors)
            write_result(job, uploads, errors,
                         status="rate_limited" if rate_limited else "done")'''
assert old in src, "caller1 not found"
src = src.replace(old, new, 1)

# 4b. Caller 2 (single job path)
old = '''    uploads, errors = cut_and_upload(job, workdir)
    write_result(job, uploads, errors, status="done")'''
new = '''    uploads, errors, rate_limited = cut_and_upload(job, workdir)
    write_result(job, uploads, errors,
                 status="rate_limited" if rate_limited else "done")'''
assert old in src, "caller2 not found"
src = src.replace(old, new, 1)

open(p, "w").write(src)
print("PATCH APPLIED OK")
