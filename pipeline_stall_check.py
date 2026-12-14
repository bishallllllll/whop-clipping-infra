#!/usr/bin/env python3
"""pipeline_stall_check.py — detect Whop factory batches stalled between stages.

REBUILD 2026-10-28: reads <batch>/batch-state.json file state directly
(CUTTING -> AWAITING_METADATA_AND_QC -> QUARANTINE_RECUT -> QC_CLEAR ->
UPLOADED -> SUBMITTED_PENDING / BINNED) in addition to the stage files.

Rule (batch-handoff-checklist.md): a batch is not in flight until Cutter,
Metadata SEO, and QC Gate have all been assigned, and every delivery also
lands as a file in the batch dir (QC: qc/verdict-*.json, Metadata:
metadata-pack-*.json). This script reads files only — it cannot see chat
assignments — so it reports stage evidence, and main interprets it:
a batch with finals but no QC verdict file is WAITING/STALLED until main
confirms the QC assignment was sent and chases it.

Usage: python3 pipeline_stall_check.py [--dir ~/workspace/whop-clipping]
Exit 0 always (this is a report, not a gate); prints STALL lines last.
"""
import glob
import json
import os
import sys
import time

ROOT = os.path.expanduser(sys.argv[sys.argv.index("--dir") + 1]
                          if "--dir" in sys.argv else
                          "~/workspace/whop-clipping")


def age_hours(path):
    try:
        return (time.time() - os.path.getmtime(path)) / 3600.0
    except OSError:
        return -1.0


def main():
    batches = sorted(d for d in glob.glob(os.path.join(ROOT, "*", "batch-*"))
                     if os.path.isdir(d))
    if not batches:
        print("no batch dirs found under", ROOT)
        return
    stalls = []
    for b in batches:
        finals = sorted(glob.glob(os.path.join(b, "finals", "*.mp4")))
        # Also accept finals at batch root (e.g. founder-codex / seedthoughts layouts)
        if not finals:
            finals = sorted(glob.glob(os.path.join(b, "*-final.mp4"))) + \
                     sorted(glob.glob(os.path.join(b, "wave3-*.mp4")))
        manifest = os.path.exists(os.path.join(b, "manifest.json"))
        # REBUILD: batch-state.json is the source of per-clip state.
        bs_path = os.path.join(b, "batch-state.json")
        bs = {}
        if os.path.isfile(bs_path):
            try:
                bs = json.load(open(bs_path))
            except Exception:
                bs = {"_error": "unparseable"}
        clips = bs.get("clips", {}) if isinstance(bs, dict) else {}
        if clips:
            states = {}
            for cid, c in clips.items():
                st = (c or {}).get("state") or (c or {}).get("status") or "?"
                states[st] = states.get(st, 0) + 1
            print(f"STATE: {b} | " + ", ".join(f"{k}={v}" for k, v in sorted(states.items())))
            newest_final_age = max((age_hours(f) for f in finals), default=-1.0)
            for cid, c in clips.items():
                st = (c or {}).get("state") or (c or {}).get("status") or "?"
                if st == "AWAITING_METADATA_AND_QC" and newest_final_age > 1.0:
                    stalls.append((b, "STALL", [f"{cid} AWAITING_METADATA_AND_QC"], newest_final_age))
                    print(f"STALL: {b} | {cid} AWAITING_METADATA_AND_QC (finals {newest_final_age:.1f}h old)")
        elif os.path.isfile(bs_path):
            print(f"STATE: {b} | batch-state.json present but no clips map")
        else:
            print(f"STATE: {b} | NO batch-state.json (rebuild rule: every batch must have one)")
        qc_files = sorted(glob.glob(os.path.join(b, "qc", "verdict-*.json")))
        meta_files = sorted(glob.glob(os.path.join(b, "metadata-pack-*.json")))
        newest_final_age = max((age_hours(f) for f in finals), default=-1.0)
        qc_ok = bool(qc_files)
        meta_ok = bool(meta_files)
        if finals and (not qc_ok or not meta_ok):
            missing = []
            if not qc_ok:
                missing.append("QC verdict file")
            if not meta_ok:
                missing.append("Metadata pack file")
            status = "STALL" if newest_final_age > 1.0 else "WAITING"
            stalls.append((b, status, missing, newest_final_age))
            print(f"{status}: {b} | finals={len(finals)} "
                  f"(newest {newest_final_age:.1f}h old) manifest={manifest} "
                  f"missing: {', '.join(missing)}")
        else:
            print(f"OK: {b} | finals={len(finals)} manifest={manifest} "
                  f"qc={len(qc_files)} meta={len(meta_files)}")
    print(f"\n{len(stalls)} batch(es) missing a stage file.")
    for b, status, missing, age in stalls:
        print(f"  {status} {b}: missing {', '.join(missing)}")


if __name__ == "__main__":
    main()
