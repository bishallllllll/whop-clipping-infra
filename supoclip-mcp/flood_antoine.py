import json, subprocess, re, os
HOME = os.path.expanduser('~')
caps = json.load(open(f'{HOME}/workspace/supoclip-mcp/batch8-antoine-captions.json'))
ORDER = ['d068d780', 'fe91a145', '098e336c']  # 3/day campaign cap; e1fa95a6 held
for cid in ORDER:
    c = caps[cid]
    f = f'{HOME}/workspace/supoclip-mcp/clips-batch8/antoine-foundercodex-{cid}.mp4'
    r = subprocess.run(['python3', f'{HOME}/workspace/whop-clipping/yt_upload.py', '--file', f,
                        '--channel', 'founder-codex', '--title', c['title'], '--description', c['description'],
                        '--tags', 'AntoineSallis,businessfunding,businesscredit,sba',
                        '--campaign', 'antoine-sallis', '--window-minutes', '30'],
                       capture_output=True, text=True, timeout=600)
    m = re.search(r'UPLOADED videoId=(\S+)', r.stdout)
    print(('OK ' if m else 'FAIL ') + (m.group(1) if m else 'None') + ' ' + c['title'][:45], flush=True)
    if not m: print(r.stdout[-300:], r.stderr[-300:], flush=True)
print('ANTOINE_FLOOD_DONE', flush=True)
