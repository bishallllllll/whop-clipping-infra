#!/usr/bin/env python3
"""
Weekly storage cleanup for the clipping operation.

Deletes bulky SOURCE media (mp4/mov/zip/mkv/webm/avi) under
~/workspace/whop-clipping/*/source/ that is older than RETENTION_DAYS,
on the assumption that its clips have long since been rendered and uploaded.

NEVER touches:
  - quarantine-unauthorized/  (compliance evidence, manual decision only)
  - branding assets, logs, registry (campaigns.md), scripts, research/
  - batch*/ render outputs (small, kept as proof of what shipped)
  - anything newer than RETENTION_DAYS (protects in-flight work)

Logs what it deletes to ~/workspace/whop-clipping/log/cleanup.log
"""
import os, time, datetime

BASE = os.path.expanduser("~/workspace/whop-clipping")
LOG = os.path.join(BASE, "log", "cleanup.log")
RETENTION_DAYS = 14
EXTS = (".mp4", ".mov", ".mkv", ".webm", ".avi", ".zip", ".rar", ".7z")
PROTECTED = ("quarantine-unauthorized",)

def log(msg):
    os.makedirs(os.path.dirname(LOG), exist_ok=True)
    with open(LOG, "a") as f:
        f.write(f"{datetime.datetime.now().isoformat()} {msg}\n")
    print(msg)

def main():
    now = time.time()
    cutoff = now - RETENTION_DAYS * 86400
    freed = 0
    deleted = []
    for channel in os.listdir(BASE):
        src = os.path.join(BASE, channel, "source")
        if not os.path.isdir(src):
            continue
        for root, dirs, files in os.walk(src):
            # skip protected dirs
            dirs[:] = [d for d in dirs if d not in PROTECTED]
            if any(p in root for p in PROTECTED):
                continue
            for fn in files:
                if not fn.lower().endswith(EXTS):
                    continue
                p = os.path.join(root, fn)
                try:
                    st = os.stat(p)
                except OSError:
                    continue
                if st.st_mtime > cutoff:
                    continue
                age_days = (now - st.st_mtime) / 86400
                size_mb = st.st_size / 1e6
                os.remove(p)
                freed += st.st_size
                deleted.append(f"{p} ({size_mb:.0f}MB, {age_days:.0f}d old)")
    log(f"cleanup: deleted {len(deleted)} files, freed {freed/1e9:.1f}GB")
    for d in deleted:
        log(f"  - {d}")
    if not deleted:
        log("  (nothing old enough to delete)")

if __name__ == "__main__":
    main()
