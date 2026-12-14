#!/usr/bin/env python3
"""Drive backup for a finished batch: uploads each manifest clip file to the
'SupoClip Clips' folder via hatch_gws_cli, 3 attempts each, logs results.
Usage: drive_backup.py <batch_dir> <manifest.json>
Writes <batch_dir>/drive-backup.json. Never touches map/ledger/outbox.
"""
import json, os, subprocess, sys, time

FOLDER = "1J5h8qrNt1blHTkRT4UlG2hAT8-ZEgj3P"
CLI = "/opt/hatch/bin/hatch_gws_cli"


def upload(path):
    for attempt in (1, 2, 3):
        r = subprocess.run([CLI, "drive", "+upload", path, "--parent", FOLDER],
                           capture_output=True, text=True, timeout=600)
        out = (r.stdout + r.stderr).strip()
        if r.returncode == 0:
            return True, out[-300:]
        print(f"  attempt {attempt} failed rc={r.returncode}: {out[-200:]}", flush=True)
        time.sleep(10)
    return False, out[-300:]


def main():
    batch, manifest_path = sys.argv[1], sys.argv[2]
    manifest = json.load(open(manifest_path))
    log_path = os.path.join(batch, "drive-backup.json")
    results = {}
    if os.path.exists(log_path):
        results = json.load(open(log_path))
    for row in manifest:
        f = row["file"]
        name = os.path.basename(f)
        if results.get(name, {}).get("ok"):
            print(f"SKIP (backed up): {name}", flush=True)
            continue
        print(f"UPLOADING {name} ...", flush=True)
        ok, detail = upload(f)
        results[name] = {"ok": ok, "detail": detail, "at": time.strftime("%Y-%m-%d %H:%M:%S")}
        print(f"  {'OK' if ok else 'FAILED'} {name}", flush=True)
        json.dump(results, open(log_path, "w"), indent=1)
    n_ok = sum(1 for v in results.values() if v["ok"])
    print(f"DRIVE BACKUP: {n_ok}/{len(manifest)} ok", flush=True)
    return 0 if n_ok == len(manifest) else 1


if __name__ == "__main__":
    sys.exit(main())
