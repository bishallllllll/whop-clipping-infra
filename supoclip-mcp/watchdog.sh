#!/bin/bash
# SupoClip pipeline watchdog — runs every 5 min via cron
# Checks: tunnel health, VM reachability, in-flight task status, queued post status
# Auto-heals: restarts tunnel if down. Reports failures for main-agent action.
export PATH="$HOME/google-cloud-sdk/bin:$PATH"
STATE=~/workspace/supoclip-mcp/watchdog-state.json
TOKEN=$(grep "^SUPOCLIP_API_KEY=" ~/workspace/supoclip-mcp/.env | cut -d= -f2)
ALERT=""

# 1. Tunnel health
if ! curl -s -m 10 http://localhost:18000/health | grep -q healthy; then
    ALERT="${ALERT}TUNNEL_DOWN "
    # Try to restart tunnel
    setsid nohup gcloud compute ssh openshorts-spot-worker --zone=asia-east1-b --project=project-d476728c-297a-4484-b02 --tunnel-through-iap --ssh-flag="-o StrictHostKeyChecking=no" --ssh-flag="-o UserKnownHostsFile=/dev/null" --ssh-flag="-o ServerAliveInterval=30" -- -L 18000:localhost:8000 -L 19100:localhost:9100 -N >/tmp/tunnel.log 2>&1 &
    sleep 25
    if curl -s -m 10 http://localhost:18000/health | grep -q healthy; then
        ALERT="${ALERT}TUNNEL_RESTARTED_OK "
    else
        ALERT="${ALERT}TUNNEL_RESTART_FAILED "
    fi
fi

# 2. In-flight tasks (from state file)
if [ -f "$STATE" ]; then
    for tid in $(python3 -c "import json; print(' '.join(json.load(open('$STATE')).get('tasks',[])))"); do
        st=$(~/workspace/mcp-client-venv/bin/python ~/workspace/supoclip-mcp/mcp_call.py supoclip_get_task "{\"task_id\": \"$tid\"}" 2>/dev/null | python3 -c "
import sys,json
try:
    d=json.loads(sys.stdin.read()); t=d.get('task',d)
    print(t.get('status','?'))
except: print('?')")
        if [ "$st" = "error" ] || [ "$st" = "failed" ]; then
            ALERT="${ALERT}TASK_FAILED:$tid "
        fi
    done
fi

# 3. Queued posts (from state file)
if [ -f "$STATE" ]; then
    for pid in $(python3 -c "import json; print(' '.join(json.load(open('$STATE')).get('posts',[])))"); do
        st=$(curl -s -m 10 -H "Authorization: Bearer $TOKEN" "http://localhost:18000/social/posts/$pid?t=$(date +%s)" | python3 -c "
import sys,json
try:
    d=json.loads(sys.stdin.read()); p=d.get('post',d)
    print(p.get('status','?') + '|' + (p.get('external_url') or ''))
except: print('?|')")
        status=$(echo "$st" | cut -d'|' -f1)
        url=$(echo "$st" | cut -d'|' -f2)
        if [ "$status" = "published" ] && [ -n "$url" ]; then
            ALERT="${ALERT}POST_PUBLISHED:$pid:$url "
        elif [ "$status" = "failed" ] || [ "$status" = "error" ]; then
            ALERT="${ALERT}POST_FAILED:$pid "
        fi
    done
fi

if [ -n "$ALERT" ]; then
    echo "WATCHDOG_ALERT: $ALERT"
    exit 1
else
    echo "WATCHDOG_OK: $(date -u +%H:%M:%S)"
    exit 0
fi
