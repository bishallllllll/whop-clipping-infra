import json, subprocess, re, os, sys
HOME = os.path.expanduser('~')
results_path = f'{HOME}/workspace/supoclip-mcp/flood-results.json'
results = json.load(open(results_path)) if os.path.exists(results_path) else []

def upload(file, channel, title, desc, tags, campaign):
    cmd = ['python3', f'{HOME}/workspace/whop-clipping/yt_upload.py', '--file', file,
           '--channel', channel, '--title', title, '--description', desc,
           '--tags', tags, '--campaign', campaign, '--window-minutes', '30']
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=600)
    m = re.search(r'UPLOADED videoId=(\S+)', r.stdout)
    vid = m.group(1) if m else None
    print(('OK ' if vid else 'FAIL ') + str(vid) + ' ' + title[:50], flush=True)
    if not vid:
        print(r.stdout[-400:], r.stderr[-400:], flush=True)
    return vid

def save(entry):
    results.append(entry)
    json.dump(results, open(results_path, 'w'), indent=1)

# KYLE x6
caps = json.load(open(f'{HOME}/workspace/supoclip-mcp/batch8-captions.json'))
KYLE_URL = 'https://contentrewards.com/c/campaigns/e1db590b-fc02-441b-920a-0497e2b1404e'
for cid, c in caps.items():
    f = f'{HOME}/workspace/supoclip-mcp/clips-batch8/kyle-foundercodex-{cid}.mp4'
    if any(r.get('file') == f for r in results): continue
    vid = upload(f, 'founder-codex', c['title'], c['description'],
                 'amazonfba,ecommerce,kylekirshner,onlineselling,fba', 'kylekirshner')
    save({'file': f, 'video_id': vid, 'channel': 'founder-codex', 'campaign_url': KYLE_URL, 'title': c['title']})

# BATCH 6
b6 = json.load(open(f'{HOME}/workspace/supoclip-mcp/batch6-captions.json'))
for c in b6['clips']:
    f = f"{HOME}/workspace/supoclip-mcp/clips-batch6/{c['file']}"
    if any(r.get('file') == f for r in results): continue
    vid = upload(f, c['channel'], c['title'], c['caption'], c['tags'], c['campaign'])
    save({'file': f, 'video_id': vid, 'channel': c['channel'], 'campaign_url': c['campaign_url'], 'title': c['title']})

# BATCH 7 (boxabl official)
b7 = json.load(open(f'{HOME}/workspace/supoclip-mcp/batch7-captions-p2.json'))
import glob
BOXOFF_URL = 'https://contentrewards.com/c/campaigns/188c3e39-7850-4896-94df-e7a5be0cfec3'
for cid, c in b7.items():
    matches = glob.glob(f'{HOME}/workspace/supoclip-mcp/clips-batch7/*{cid}*.mp4')
    if not matches: print('NOFILE', cid, flush=True); continue
    f = matches[0]
    if any(r.get('file') == f for r in results): continue
    vid = upload(f, c['channel'], c['title'], c['description'],
                 'boxabl,tinyhome,casita,prefab,housing,shorts', 'boxabl-official')
    save({'file': f, 'video_id': vid, 'channel': c['channel'], 'campaign_url': BOXOFF_URL, 'title': c['title']})
print('FLOOD_UPLOADS_DONE', len(results), flush=True)
