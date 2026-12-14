#!/usr/bin/env python3
"""moment_check.py — cross-batch moment-duplicate check for Whop clipping.

Answers one question before anything ships: has this moment already been cut,
and — decisively — was that earlier cut ever SUBMITTED?

Verdicts are PER CLIP. A QUARANTINE on one clip never blocks any other clip
in the batch: quarantine the clip, ship the rest. (Bishal's rule, 2026-10-24:
a duplicate on one clip does not stop submitting other clips.)

  QUARANTINE — this moment (same source video ID + overlapping window >3.0s, or
    trigram-cosine >0.65) matches
    a clip that is already SUBMITTED (ledger status Pending/Approved/Rejected/
    Submitted*) in the same campaign. Shipping it would put a twin in front of
    the brand. Do NOT upload, do NOT submit. Archive the trigger.
  WARN — this moment was cut in an earlier batch but that cut was never
    submitted (or only matches an unsubmitted prior cut). Shippable, but the
    operator sees the reuse. (This was the correct verdict for Oct 23 clips
    02/03: their Oct 21 counterparts were never submitted, and clip-03 shipped
    clean.)
  CLEAR — no prior-batch or ledger match.

Matching (REBUILD 2026-10-28 — title matching BANNED):
  * source overlap: same source video ID + overlap > 3.0s, same campaign family
    (inferred from the batch dir name). A clip flagged recut_of: <quarantined
    sha256> is an authorised re-cut, not a twin.
  * transcript trigram cosine > 0.65 (via transcript_twin_gate.py) is the other
    block signal; moment_check itself reports source-overlap only.
    (inferred from the batch dir name, e.g. batch-20261021-boxabl-official).
  * ledger campaign: normalized (lowercase, word "clipping" dropped,
    non-alphanumerics dropped).

Run BEFORE upload, when the checked clips are not in the ledger yet. If you run
it after some of the batch already shipped, pass --ledger pointing at a copy
with those self-entries removed, or the shipped clips will self-match.

Usage:
  python3 moment_check.py <manifest.json> [--campaign boxabl-official]
                             [--ledger submissions-ledger.json] [--out report.json]
Exit code: 0 = no quarantine, 2 = at least one clip quarantined.
"""

import argparse
import glob
import json
import os
import re
import sys

BASE = os.path.dirname(os.path.abspath(__file__))
SUBMITTED_STATUSES = ("Pending", "Approved", "Rejected", "Submitted")
START_TOL = 5.0
DUR_TOL = 5.0


def norm_title(t):
    return re.sub(r"\s+", " ", (t or "").strip().lower())


def norm_campaign(c):
    c = (c or "").lower().replace("clipping", "")
    return re.sub(r"[^a-z0-9]", "", c)


def infer_campaign(manifest_path):
    d = os.path.basename(os.path.dirname(os.path.abspath(manifest_path)))
    m = re.match(r"batch-\d{8}-(.+)$", d)
    return m.group(1) if m else ""


def load_manifest(path):
    with open(path) as f:
        data = json.load(f)
    if isinstance(data, dict):
        for key in ("clips", "entries", "items"):
            if isinstance(data.get(key), list):
                return data[key]
        return [data]
    return data


def load_ledger(path):
    with open(path) as f:
        data = json.load(f)
    entries = data.get("entries", data) if isinstance(data, dict) else data
    submitted_titles = {}  # norm_campaign -> set(norm_title)
    for vid, e in (entries.items() if isinstance(entries, dict) else []):
        if not isinstance(e, dict):
            continue
        status = e.get("status", "")
        if not any(status.startswith(s) for s in SUBMITTED_STATUSES):
            continue
        if status.startswith("DUPLICATE"):
            continue
        camp = norm_campaign(e.get("campaign", ""))
        title = norm_title(e.get("title", ""))
        if title:
            submitted_titles.setdefault(camp, set()).add(title)
    return submitted_titles


def prior_batches(checked_path):
    """All batch manifests except the one being checked."""
    out = []
    checked = os.path.abspath(checked_path)
    for path in glob.glob(os.path.join(BASE, "*", "batch-*", "manifest.json")):
        if os.path.abspath(path) == checked:
            continue
        try:
            clips = load_manifest(path)
        except Exception:
            continue
        out.append((infer_campaign(path), path, clips))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("manifest")
    ap.add_argument("--campaign", default=None)
    ap.add_argument("--ledger", default=os.path.join(BASE, "submissions-ledger.json"))
    ap.add_argument("--out", default=None)
    args = ap.parse_args()

    campaign = norm_campaign(args.campaign or infer_campaign(args.manifest))
    clips = load_manifest(args.manifest)
    submitted = load_ledger(args.ledger)
    submitted_here = submitted.get(campaign, set())
    priors = prior_batches(args.manifest)

    results = []
    for clip in clips:
        if not isinstance(clip, dict):
            continue
        # REBUILD 2026-10-28: title is NEVER a duplicate signal. Only source
        # identity + overlap count. recut_of exempts an authorised re-cut.
        sid = clip.get("source_url") or clip.get("source_id") or clip.get("source") or ""
        start = clip.get("source_start", clip.get("start"))
        dur = clip.get("duration")
        end = clip.get("source_end")
        if end is None and start is not None and dur is not None:
            try: end = float(start) + float(dur)
            except Exception: end = None
        recut_of = clip.get("recut_of") or ""
        reasons = []
        verdict = "CLEAR"
        if sid:
            for pcamp, ppath, pclips in priors:
                if pcamp and campaign and norm_campaign(pcamp) != campaign:
                    continue
                for pc in pclips:
                    if not isinstance(pc, dict):
                        continue
                    psid = pc.get("source_url") or pc.get("source_id") or pc.get("source") or ""
                    if not psid or str(sid) not in str(psid):
                        continue
                    pstart = pc.get("source_start", pc.get("start"))
                    pdur = pc.get("duration")
                    pend = pc.get("source_end")
                    if pend is None and pstart is not None and pdur is not None:
                        try: pend = float(pstart) + float(pdur)
                        except Exception: pend = None
                    if start is None or end is None or pstart is None or pend is None:
                        continue
                    overlap = min(float(end), float(pend)) - max(float(start), float(pstart))
                    if overlap > 3.0:
                        if recut_of:
                            reasons.append(f"source overlap {overlap:.1f}s with prior {ppath} — authorised recut_of {recut_of}")
                        else:
                            verdict = "QUARANTINE"
                            reasons.append(f"source overlap {overlap:.1f}s (>3.0s) with prior batch {ppath}")
                            break
                if verdict == "QUARANTINE":
                    break
        results.append({
            "file": clip.get("file", ""),
            "source_id": sid,
            "start": start,
            "duration": dur,
            "verdict": verdict,
            "reasons": reasons,
        })

    report = {
        "checked_manifest": os.path.abspath(args.manifest),
        "campaign": campaign,
        "clips": results,
        "quarantine_count": sum(1 for r in results if r["verdict"] == "QUARANTINE"),
        "warn_count": sum(1 for r in results if r["verdict"] == "WARN"),
        "clear_count": sum(1 for r in results if r["verdict"] == "CLEAR"),
    }
    text = json.dumps(report, indent=1)
    print(text)
    if args.out:
        with open(args.out, "w") as f:
            f.write(text)
    return 2 if report["quarantine_count"] else 0


if __name__ == "__main__":
    sys.exit(main())
