#!/usr/bin/env python3
"""Boxabl cleared-remaining uploads, night of 2026-10-26 — REBUILT after a runtime
restart wiped /tmp/boxabl_tonight.py (original ran 20:06-21:03, never uploaded: it was
still sleeping to its first slot). Same 4 slots, same metadata pattern.
Kept under ~/workspace so a restart cannot wipe it again.
Log: ~/workspace/whop-clipping/boxabl_tonight_restart.log
"""
import subprocess, sys, time
from datetime import datetime

BASE = '/home/hatch/workspace/whop-clipping/supoclip-test-20261025/batch-12-finals'
JOBS = [
    ('23:31', 'cliphustle', 'boxabl-final-ellie-5880de50.mp4', "Boxabl's Massive Demand Problem"),
    ('23:33', 'cliparena',  'boxabl-final-ellie-894e0ae4.mp4', 'Boxabl: A Home Every 60 Seconds'),
    ('00:01', 'cliphustle', 'boxabl-final-ellie-ccb8ac85.mp4', 'Solving the Housing Crisis with Boxabl'),
    ('00:04', 'cliparena',  'boxabl-final-ellie-2012843c.mp4', 'Boxabl: More Than Just a Tiny Home'),
]

def log(msg):
    line = f"{datetime.now().strftime('%H:%M:%S')} {msg}"
    print(line, flush=True)
    with open('/home/hatch/workspace/whop-clipping/boxabl_tonight_restart.log', 'a') as fh:
        fh.write(line + '\n')

def mins(hhmm):
    h, m = hhmm.split(':')
    return int(h) * 60 + int(m)

def main():
    for slot, channel, fname, hook in JOBS:
        now = datetime.now()
        now_m = now.hour * 60 + now.minute
        target = mins(slot)
        if target <= now_m and slot.startswith('00'):
            target += 24 * 60  # after-midnight slot, next day
        wait = (target - now_m) * 60 - now.second + 30
        if wait > 0:
            log(f"sleeping {wait}s to slot {slot} for {channel}/{fname}")
            time.sleep(wait)
        desc = f"@boxabl\n\n{hook}.\n\n#Boxabl #Casita #TinyHome"
        r = subprocess.run([sys.executable, '/home/hatch/workspace/whop-clipping/yt_upload.py',
                            '--file', BASE + '/' + fname,
                            '--channel', channel,
                            '--title', hook,
                            '--description', desc,
                            '--tags', 'Boxabl,Casita,TinyHome',
                            '--campaign', 'boxabl-official'],
                           capture_output=True, text=True, timeout=900)
        log(f"RC={r.returncode} {channel}/{fname} :: {(r.stdout or '').strip()[-300:]} {(r.stderr or '').strip()[-300:]}")
    log('ALL 4 DONE')

if __name__ == '__main__':
    main()
