#!/usr/bin/env python3
"""Upload batch-4 clips to YouTube and enrich submit-outbox triggers.
Usage: upload_batch.py <start_idx> <end_idx>   (indices into batch4-captions.json)
"""
import json, os, subprocess, sys, time

BASE = os.path.expanduser("~/workspace/supoclip-mcp")
CLIPDIR = os.path.join(BASE, "clips-batch4")
OUTBOX = os.path.expanduser("~/workspace/whop-clipping/submit-outbox")
UPLOADER = os.path.expanduser("~/workspace/whop-clipping/yt_upload.py")

manifest = json.load(open(os.path.join(BASE, "batch4-captions.json")))["clips"]
start, end = int(sys.argv[1]), int(sys.argv[2])

results = []
for i in range(start, end):
    m = manifest[i]
    path = os.path.join(CLIPDIR, m["file"])
    # wait up to 10 min for the file (overlay encodes)
    waited = 0
    while not os.path.exists(path) and waited < 600:
        time.sleep(15); waited += 15
    if not os.path.exists(path):
        print(f"[{i}] MISSING FILE {m['file']} — skipping", flush=True)
        results.append({"idx": i, "error": "missing file"})
        continue
    print(f"[{i}] uploading {m['file']} -> {m['channel']} ...", flush=True)
    cmd = ["python3", UPLOADER, "--file", path, "--channel", m["channel"],
           "--title", m["title"], "--description", m["caption"],
           "--tags", m["tags"], "--privacy", "public",
           "--campaign", m["campaign"], "--window-minutes", str(m["window_minutes"])]
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=600)
    print(r.stdout[-600:], flush=True)
    if r.returncode != 0 or "UPLOADED videoId=" not in r.stdout:
        print(f"[{i}] UPLOAD FAILED rc={r.returncode}\nSTDERR: {r.stderr[-800:]}", flush=True)
        results.append({"idx": i, "error": f"upload failed rc={r.returncode}: {r.stderr[-200:]}"})
        if "quotaExceeded" in (r.stdout + r.stderr):
            print("QUOTA EXHAUSTED — stopping", flush=True)
            break
        continue
    vid = [l for l in r.stdout.splitlines() if l.startswith("UPLOADED videoId=")][0].split("=")[1]
    # enrich the outbox trigger the uploader wrote
    trig_path = os.path.join(OUTBOX, f"{vid}.json")
    trig = json.load(open(trig_path)) if os.path.exists(trig_path) else {"video_id": vid}
    trig.update({
        "video_id": vid,
        "url": f"https://www.youtube.com/watch?v={vid}",
        "title": m["title"],
        "campaign": m["campaign_display"],
        "campaign_url": m["campaign_url"],
        "channel": m["channel"],
        "caption": m["caption"],
        "caption_research_basis": m["caption_research_basis"],
        "campaign_rules": {
            "boxabl": "Pre-approved footage only. Tag @boxabl. Hook in first 2s. Bold captions. No Kanye clips. No geo restrictions. $2/1K, min $1.50.",
            "arena-club": "Official Drive footage only. Vertical 9:16, hook 2s, big subtitles. Tag @ArenaClubOfficial; caption needs 'Arena Club' name, @ArenaClubOfficial, or code CLIP. Fan voice not ad. NO gambling/odds language, no money/profit or guaranteed-pull claims, no competitor mentions. 30-min window ENFORCED.",
            "fundingpips": "Content vault footage only. Overlay '10% OFF CODE: FPMOVEMENT' on reel. Caption MUST contain 'Get 20% on FundingPips funded accounts using Code AF527550'. Min 20s. 30-min window CONFIRMED.",
        }[m["campaign"]],
        "compliance_note": m["compliance_note"],
        "window_minutes": m["window_minutes"],
        "submit_notes": f"30-min window: submit by ~30 min after {trig.get('uploaded_at_ist', '?')} IST via contentrewards.com campaign page.",
        "source": "supoclip-100-loop batch 4",
    })
    json.dump(trig, open(trig_path, "w"), indent=1)
    print(f"[{i}] outbox enriched: {trig_path}", flush=True)
    results.append({"idx": i, "video_id": vid, "file": m["file"]})

json.dump(results, open(os.path.join(BASE, f"upload-results-{start}-{end}.json"), "w"), indent=1)
print("RESULTS:", json.dumps(results, indent=1))
