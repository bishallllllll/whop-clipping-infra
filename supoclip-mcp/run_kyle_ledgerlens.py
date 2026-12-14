import json, subprocess, os, datetime
base = os.path.expanduser("~/workspace/supoclip-mcp")
caps = json.load(open(f"{base}/batch8-kyle2-captions.json"))
log = open(f"{base}/kyle-ledgerlens-run.log", "a")
def stamp():
    return datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=5, minutes=30))).strftime("%Y-%m-%d %H:%M:%S IST")
for cid, c in caps.items():
    f = f"{base}/clips-batch8/kyle2-foundercodex-{cid}.mp4"
    log.write(f"\n[{stamp()}] START {cid} {f}\n"); log.flush()
    r = subprocess.run(["python3", os.path.expanduser("~/workspace/whop-clipping/yt_upload.py"),
        "--file", f, "--channel", "ledgerlens", "--title", c["title"],
        "--description", c["description"],
        "--tags", "amazon fba,ecommerce,entrepreneur,online business,kyle kirshner",
        "--campaign", "kylekirshner", "--window-minutes", "30"],
        capture_output=True, text=True)
    log.write(f"[{stamp()}] DONE {cid} rc={r.returncode}\n{(r.stdout or '')[-600:]}\n{(r.stderr or '')[-300:]}\n"); log.flush()
log.write(f"\n[{stamp()}] ALL DONE\n"); log.close()
