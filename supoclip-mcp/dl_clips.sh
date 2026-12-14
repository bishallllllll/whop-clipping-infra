#!/bin/bash
# usage: dl_clips.sh <task_id> <prefix>
set -e
export PATH="$HOME/google-cloud-sdk/bin:$PATH"
KEY=$(head -1 ~/workspace/supoclip-mcp/.env | cut -d= -f2)
TASK=$1; PREFIX=$2
mkdir -p ~/workspace/supoclip-mcp/clips-batch8
IDS=$(curl -s --noproxy '*' -m 15 -H "Authorization: Bearer $KEY" http://localhost:18000/tasks/$TASK | python3 -c "import json,sys; print(' '.join(c['id'] for c in json.load(sys.stdin).get('clips',[])))")
for CID in $IDS; do
  SHORT=${CID:0:8}
  OUT=~/workspace/supoclip-mcp/clips-batch8/$PREFIX-$SHORT.mp4
  [ -f "$OUT" ] && { echo "skip $SHORT"; continue; }
  cd ~/workspace/supoclip-mcp && ~/workspace/mcp-client-venv/bin/python mcp_call.py supoclip_download_clip "{\"task_id\":\"$TASK\",\"clip_id\":\"$CID\"}" > /dev/null
  gcloud compute ssh openshorts-spot-worker --zone=asia-east1-b --project=project-d476728c-297a-4484-b02 --tunnel-through-iap --ssh-flag="-o StrictHostKeyChecking=no" --ssh-flag="-o UserKnownHostsFile=/dev/null" --command="sudo docker cp supoclip-mcp:/app/supoclip-downloads/clip_$CID.mp4 /tmp/dl-$SHORT.mp4" 2>/dev/null
  gcloud compute scp --zone=asia-east1-b --project=project-d476728c-297a-4484-b02 --tunnel-through-iap openshorts-spot-worker:/tmp/dl-$SHORT.mp4 "$OUT" 2>/dev/null
  echo "done $SHORT $(stat -c%s "$OUT")"
done
echo DOWNLOADS_DONE
