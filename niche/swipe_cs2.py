#!/usr/bin/env python3
"""
yt-viral niche swipe for the clipping operation.
Collects recent videos from CS2 clipping channels, ranks by multiple
over each channel's own median (swipe.py), saves winning title formulas.

Run weekly via cron. Output: viral-formulas.json
"""
import json, os, subprocess, sys

SKILLS = os.path.expanduser("~/workspace/skills")
SWIPE = os.path.join(SKILLS, "yt-viral", "swipe.py")
OUTDIR = os.path.expanduser("~/workspace/whop-clipping/niche")
os.makedirs(OUTDIR, exist_ok=True)

# CS2 clipping niche channels (public listings only)
CHANNELS = [
    "https://www.youtube.com/@clutchmoments877",
    "https://www.youtube.com/@Multi-Kill.Maestros",
    "https://www.youtube.com/@Moumen_MTG",
]

def collect():
    videos = []
    for ch in CHANNELS:
        print(f"collecting {ch} ...", flush=True)
        r = subprocess.run(
            ["yt-dlp", "--flat-playlist", "--playlist-end", "30", "-J", ch],
            capture_output=True, text=True, timeout=120)
        try:
            data = json.loads(r.stdout)
            name = data.get("channel", ch)
            for e in data.get("entries", []):
                if not e or not e.get("view_count"):
                    continue
                videos.append({
                    "channel": name,
                    "title": e.get("title", ""),
                    "views": e["view_count"],
                    "url": e.get("url", ""),
                    "duration": e.get("duration", 0),
                })
        except Exception as ex:
            print(f"  skip {ch}: {ex}")
    print(f"collected {len(videos)} videos")
    return videos

def main():
    videos = collect()
    if len(videos) < 8:
        print("too few videos for a meaningful swipe")
        sys.exit(1)
    cpath = os.path.join(OUTDIR, "collected.json")
    json.dump(videos, open(cpath, "w"), indent=1)
    r = subprocess.run([sys.executable, SWIPE, cpath, "--min", "2.0"],
                       capture_output=True, text=True)
    print(r.stdout[-2000:])
    # save raw swipe output for the factory to read
    open(os.path.join(OUTDIR, "swipe-output.txt"), "w").write(r.stdout)
    print("done.")

if __name__ == "__main__":
    main()
