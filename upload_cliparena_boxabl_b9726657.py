"""One-off upload driver for job whop-cliparena-boxabl-slot-20261026.

Runs yt_upload.py via subprocess argv only (no shell), so the title's
'&' and '!' and the description's '@' pass through byte-exact.
Re-checks guard + budget + pacer immediately before uploading.
"""
import subprocess
import sys

sys.path.insert(0, "/home/hatch/workspace/whop-clipping")
import yt_upload  # noqa: E402

CHANNEL = "cliparena"
CAMPAIGN = "boxabl-official"
FILE = "/home/hatch/workspace/whop-clipping/supoclip-test-20261025/batch-12-finals/boxabl-final-faze-b9726657.mp4"
TITLE = "Heated Mirror & Smart TV in Boxabl!"
DESCRIPTION = (
    "Heated mirror and smart TV inside a Boxabl home - Boxabl foldable homes "
    "pack surprising tech into a tiny Casita. This Boxabl Casita interior shows "
    "a heated mirror and smart TV in a whole home that folds, ships, and unfolds. "
    "@boxabl #Boxabl #Casita #TinyHome"
)
TAGS = "Boxabl,heated mirror,smart TV,foldable home,tiny home,casita,modular home,prefab home"

for name, fn in (
    ("guard", lambda: yt_upload.guard_check(CHANNEL)),
    ("budget", lambda: yt_upload.campaign_budget_check(CAMPAIGN)),
    ("pacer", lambda: yt_upload.pacer_check(CHANNEL)),
):
    reason = fn()
    print(f"{name}: {reason if reason else 'OK'}")
    if reason:
        print(f"BLOCKED by {name}; not uploading.")
        sys.exit(3)

result = subprocess.run(
    [
        sys.executable,
        "/home/hatch/workspace/whop-clipping/yt_upload.py",
        "--file", FILE,
        "--channel", CHANNEL,
        "--title", TITLE,
        "--description", DESCRIPTION,
        "--tags", TAGS,
        "--campaign", CAMPAIGN,
    ],
    capture_output=False,
)
print(f"yt_upload exit code: {result.returncode}")
sys.exit(result.returncode)
