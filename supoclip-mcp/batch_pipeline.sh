#!/bin/bash
# SupoClip batch pipeline: tasks -> download clips -> Google Drive -> publish -> Whop submit
# Usage: batch_pipeline.sh
# Reads batch queue from ~/workspace/supoclip-mcp/batch-queue.json
# Each entry: {"source": "upload://...", "campaign": "fundingpips", "channel": "ledgerlens", "num_clips": 2}
set -e
export PATH="$HOME/google-cloud-sdk/bin:$PATH"
MCP=~/workspace/supoclip-mcp/mcp_call.py
VENV=~/workspace/mcp-client-venv/bin/python
QUEUE=~/workspace/supoclip-mcp/batch-queue.json
STATE=~/workspace/supoclip-mcp/batch-state.json
DRIVE_DIR=~/workspace/supoclip-mcp/clips-drive
TOKEN=$(grep "^SUPOCLIP_API_KEY=" ~/workspace/supoclip-mcp/.env | cut -d= -f2)

mkdir -p "$DRIVE_DIR"
[ -f "$STATE" ] || echo '{"tasks": {}, "downloaded": [], "published": []}' > "$STATE"

# Channel connection IDs
declare -A CHANNELS=(
    ["ledgerlens"]="4c048829-7140-44a8-9640-ceaa77b9bb9a"
    ["foundercodex"]=""
    ["cliphustle"]="9824802a-70ac-4dc7-8b4c-15b3339fac6a"
    ["cliparena"]="34c0845a-a4d6-42bf-96a3-7ecff40cf875"
    ["clipcrave"]="a6f44137-3761-4116-bf65-c0e5e3dde34a"
    ["ripvault"]="8f7f596a-fa00-4543-b9b0-ad370551dc4f"
)

echo "=== Batch pipeline: $(date) ==="

# Phase 1: Create tasks for queued sources (max 4 concurrent)
running=$($VENV $MCP supoclip_get_task '{"task_id": "dummy"}' 2>/dev/null | head -c 10 || echo "")
# Simple: create tasks for all queued items not yet in state
python3 << 'PYEOF'
import json, subprocess
queue = json.load(open('/home/hatch/workspace/supoclip-mcp/batch-queue.json'))
state = json.load(open('/home/hatch/workspace/supoclip-mcp/batch-state.json'))
for item in queue:
    key = item['source']
    if key not in state['tasks']:
        source = item['source']
        # If local path, upload to SupoClip first
        if source.startswith('/') and not source.startswith('upload://'):
            import subprocess as sp
            token = open('/home/hatch/workspace/supoclip-mcp/.env').read().split('SUPOCLIP_API_KEY=')[1].split()[0]
            r = sp.run(['curl', '-s', '-X', 'POST', 'http://localhost:18000/upload',
                '-H', f'Authorization: Bearer {token}',
                '-F', f'video=@{source}'], capture_output=True, text=True, timeout=120)
            try:
                source = json.loads(r.stdout).get('video_path', source)
                print(f"Uploaded {source[:50]} -> {source[:40]}")
            except: print(f"Upload failed for {key}")
        r = subprocess.run(['/home/hatch/workspace/mcp-client-venv/bin/python',
            '/home/hatch/workspace/supoclip-mcp/mcp_call.py', 'supoclip_create_clip_task',
            json.dumps({"url": source, "add_subtitles": True, "caption_template": "mrbeast", "num_clips": item.get('num_clips', 2)})],
            capture_output=True, text=True, timeout=60)
        try:
            d = json.loads(r.stdout)
            tid = d.get('task_id')
            if tid:
                state['tasks'][key] = {"task_id": tid, "campaign": item['campaign'], "channel": item['channel'], "status": "created"}
                print(f"Created task {tid[:8]} for {item['campaign']}/{item['channel']}")
        except: print(f"Failed to create task for {key}: {r.stdout[:100]}")
json.dump(state, open('/home/hatch/workspace/supoclip-mcp/batch-state.json', 'w'), indent=1)
PYEOF

# Phase 2: Check task status, download completed clips
python3 << 'PYEOF'
import json, subprocess, os
state = json.load(open('/home/hatch/workspace/supoclip-mcp/batch-state.json'))
for key, t in state['tasks'].items():
    if t.get('downloaded'): continue
    tid = t.get('task_id') or key  # task_id may BE the dict key (2026-10-20 fix)
    if 'cancelled' in str(t.get('status', '')).lower(): continue
    r = subprocess.run(['/home/hatch/workspace/mcp-client-venv/bin/python',
        '/home/hatch/workspace/supoclip-mcp/mcp_call.py', 'supoclip_get_task',
        json.dumps({"task_id": tid})], capture_output=True, text=True, timeout=60)
    try:
        d = json.loads(r.stdout); task = d.get('task', d)
        status = task.get('status')
        if status == 'completed':
            clips = task.get('clips') or []
            print(f"Task {tid[:8]} completed: {len(clips)} clips")
            t['clips'] = [{"id": c.get('id'), "duration": c.get('duration'), "text": (c.get('text') or '')[:300]} for c in clips]
            t['downloaded'] = True
        elif status in ('error', 'failed'):
            print(f"Task {tid[:8]} FAILED: {task.get('progress_message','')[:80]}")
            t['status'] = 'failed'
        else:
            print(f"Task {tid[:8]}: {status}")
    except Exception as e: print(f"Status check failed for {tid[:8]}: {e}")
json.dump(state, open('/home/hatch/workspace/supoclip-mcp/batch-state.json', 'w'), indent=1)
PYEOF

echo "=== Done ==="
echo "Next: download clips via supoclip_download_clip, upload to Drive, publish with custom captions"
