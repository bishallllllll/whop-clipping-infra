#!/bin/bash
# SupoClip 100-submission loop controller
# Phase A (VM ON): cut clips -> download -> Drive -> STOP VM
# Phase B (VM OFF): upload to YouTube (local) -> submit to Whop -> if <100, START VM -> Phase A
export PATH="$HOME/google-cloud-sdk/bin:$PATH"
STATE=~/workspace/supoclip-mcp/loop-state.json
TOKEN=$(grep "^SUPOCLIP_API_KEY=" ~/workspace/supoclip-mcp/.env | cut -d= -f2)
TARGET=100

[ -f "$STATE" ] || echo '{"phase": "A", "submitted": 7, "batch": 1}' > "$STATE"
PHASE=$(python3 -c "import json; print(json.load(open('$STATE'))['phase'])")
SUBMITTED=$(python3 -c "import json; print(json.load(open('$STATE'))['submitted'])")

echo "=== Loop controller: phase $PHASE, submitted $SUBMITTED/$TARGET ==="

vm_status() {
    gcloud compute instances describe openshorts-spot-worker --zone=asia-east1-b --project=project-d476728c-297a-4484-b02 --format="value(status)" 2>/dev/null
}

vm_start() {
    curl -s -X POST -H "Authorization: Bearer $(gcloud auth print-access-token 2>/dev/null)" -H "Content-Type: application/json" -d '{}' "https://compute.googleapis.com/compute/v1/projects/project-d476728c-297a-4484-b02/zones/asia-east1-b/instances/openshorts-spot-worker/start" > /dev/null
    for i in $(seq 1 12); do sleep 15; [ "$(vm_status)" = "RUNNING" ] && break; done
    sleep 30
}

vm_stop() {
    # BISHAL'S ABSOLUTE RULE (told 4x, last 2026-10-21): NO session exemption.
    # blender-vnc-supervisor.sh auto-starts Blender+VNC on EVERY boot, so a running
    # blender/vnc process is NEVER evidence of an active session (verified 2026-10-21
    # 13:31 IST: 0 users logged in, load 0.13, VM had idled 12h on that false guard).
    # When the work is done, the VM STOPS. No exceptions, no process checks.
    curl -s -X POST -H "Authorization: Bearer $(gcloud auth print-access-token 2>/dev/null)" -H "Content-Type: application/json" -d '{}' "https://compute.googleapis.com/compute/v1/projects/project-d476728c-297a-4484-b02/zones/asia-east1-b/instances/openshorts-spot-worker/stop" > /dev/null
    for i in $(seq 1 8); do sleep 15; [ "$(vm_status)" = "TERMINATED" ] && break; done
}

tunnel_up() {
    # Kill stale tunnels, start fresh
    ps aux | grep "[o]penshorts-spot-worker.*-L 18000" | awk '{print $2}' | xargs -r kill 2>/dev/null
    sleep 2
    setsid nohup gcloud compute ssh openshorts-spot-worker --zone=asia-east1-b --project=project-d476728c-297a-4484-b02 --tunnel-through-iap --ssh-flag="-o StrictHostKeyChecking=no" --ssh-flag="-o UserKnownHostsFile=/dev/null" --ssh-flag="-o ServerAliveInterval=30" -- -L 18000:localhost:8000 -L 19100:localhost:9100 -N >/tmp/tunnel.log 2>&1 &
    for i in $(seq 1 6); do sleep 10; curl -s -m 5 http://localhost:18000/health | grep -q healthy && return 0; done
    return 1
}

if [ "$PHASE" = "A" ]; then
    echo "PHASE A: cutting batch"
    [ "$(vm_status)" = "RUNNING" ] || vm_start
    tunnel_up || { echo "TUNNEL_FAILED"; exit 1; }
    # Run batch pipeline (creates tasks, checks status)
    ~/workspace/supoclip-mcp/batch_pipeline.sh
    # Check if all tasks in batch-state are done
    DONE=$(python3 -c "
import json
s = json.load(open('/home/hatch/workspace/supoclip-mcp/batch-state.json'))
tasks = s.get('tasks', {})
done = sum(1 for t in tasks.values() if t.get('downloaded'))
print(f'{done}/{len(tasks)}')
")
    echo "Tasks done: $DONE"
    # If all tasks downloaded, move to Drive then stop VM
    ALL_DONE=$(python3 -c "
import json
s = json.load(open('/home/hatch/workspace/supoclip-mcp/batch-state.json'))
tasks = s.get('tasks', {})
print('yes' if tasks and all(t.get('downloaded') for t in tasks.values()) else 'no')
")
    if [ "$ALL_DONE" = "yes" ]; then
        echo "All clips cut. Downloading to Drive..."
        # Download clips and upload to Drive (handled by next phase script)
        python3 -c "import json; s=json.load(open('$STATE')); s['phase']='B'; json.dump(s, open('$STATE','w'))"
        vm_stop
        echo "VM stopped. Phase B next."
    fi
elif [ "$PHASE" = "B" ]; then
    echo "PHASE B: upload + submit (VM is off)"
    # This phase is handled by the main agent via cron:
    # 1. Download clips from batch-state (already on local disk via supoclip_download_clip)
    # 2. Upload to Drive
    # 3. Upload to YouTube via yt_upload.py
    # 4. Submit to Whop via browser
    # 5. When batch fully submitted, set phase back to A and clear batch-state
    echo "Main agent handles upload/submit. Checking completion..."
    # Count submitted via outbox/submitted
    NEW_SUBMITTED=$(ls ~/workspace/whop-clipping/submit-outbox/submitted/*.json 2>/dev/null | wc -l)
    echo "Total submitted files: $NEW_SUBMITTED"
fi

echo "=== Loop tick done ==="
