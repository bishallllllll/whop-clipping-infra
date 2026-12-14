#!/usr/bin/env python3
"""Juvon push on MotiveWave — REBUILT after a runtime restart wiped /tmp/juvon_tonight.py.
Clip 07 already uploaded 21:02 (XeXnWPO3x9U, submit task running). This covers the
remaining clips 08-12 at their original slots. Kept under ~/workspace so a restart
cannot wipe it again. Log: ~/workspace/whop-clipping/juvon_tonight_restart.log
"""
import json, subprocess, sys, time
from datetime import datetime

BASE = '/home/hatch/workspace/whop-clipping/motivewave/batch-20261024-juvon'
MAN = json.load(open(BASE + '/manifest.json'))
CLIPS = MAN[7:12]  # clips 08-12
SLOTS = ['21:32', '22:02', '22:32', '23:02', '23:32']

def log(msg):
    line = f"{datetime.now().strftime('%H:%M:%S')} {msg}"
    print(line, flush=True)
    with open('/home/hatch/workspace/whop-clipping/juvon_tonight_restart.log', 'a') as fh:
        fh.write(line + '\n')

def mins(hhmm):
    h, m = hhmm.split(':')
    return int(h) * 60 + int(m)

def main():
    for clip, slot in zip(CLIPS, SLOTS):
        now = datetime.now()
        now_m = now.hour * 60 + now.minute
        wait = (mins(slot) - now_m) * 60 - now.second + 30
        if wait > 0:
            log(f"sleeping {wait}s to slot {slot} for {clip['file'].split('/')[-1]}")
            time.sleep(wait)
        else:
            log(f"slot {slot} already passed, uploading {clip['file'].split('/')[-1]} immediately")
        desc = clip['description'] + '\nhttps://www.youtube.com/@CantFindJuvon'
        tags = ','.join(clip['tags']) if isinstance(clip.get('tags'), list) else (clip.get('tags') or 'Juvon')
        r = subprocess.run([sys.executable, '/home/hatch/workspace/whop-clipping/yt_upload.py',
                            '--file', clip['file'],
                            '--channel', 'motivewave',
                            '--title', clip['title'],
                            '--description', desc,
                            '--tags', tags,
                            '--campaign', 'juvon'],
                           capture_output=True, text=True, timeout=900)
        log(f"RC={r.returncode} {clip['file'].split('/')[-1]} :: {(r.stdout or '').strip()[-300:]} {(r.stderr or '').strip()[-300:]}")
    log('ALL 5 DONE')

if __name__ == '__main__':
    main()
