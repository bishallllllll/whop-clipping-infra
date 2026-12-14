#!/bin/bash
# Start the SupoClip arq worker on the VM.
#
# WHY THIS EXISTS (2026-10-20): the docker-compose `worker` service is broken --
# a zombie container record (nameless, "removal already in progress") survives
# daemon restarts, so `docker compose up -d worker` always fails with
# "Error response from daemon: No such container". Until the zombie is cleared,
# run the worker as a plain container with the compose worker's exact
# env/volumes/network/GPU flags.
#
# Usage: ./start-worker.sh   (VM must already be RUNNING)
# Safe to re-run: exits early if supoclip-arq-worker is already up.
set -e
export PATH="$HOME/google-cloud-sdk/bin:$PATH"
HOST=(gcloud compute ssh openshorts-spot-worker --zone=asia-east1-b
  --project=project-d476728c-297a-4484-b02 --tunnel-through-iap
  --ssh-flag=-o StrictHostKeyChecking=no --ssh-flag=-o UserKnownHostsFile=/dev/null
  --ssh-flag=-o ConnectTimeout=20 --command)

if "${HOST[@]}" "sudo docker ps --format '{{.Names}}' | grep -q '^supoclip-arq-worker$'" 2>/dev/null; then
    echo "worker already running"
    exit 0
fi

echo "starting supoclip-arq-worker..."
timeout 240 gcloud compute ssh openshorts-spot-worker --zone=asia-east1-b \
  --project=project-d476728c-297a-4484-b02 --tunnel-through-iap \
  --ssh-flag="-o StrictHostKeyChecking=no" --ssh-flag="-o UserKnownHostsFile=/dev/null" \
  --ssh-flag="-o ConnectTimeout=20" \
  --command="sudo python3 -c \"
import json, subprocess
cfg = json.loads(subprocess.run(['docker','compose','config','--format','json'], capture_output=True, text=True, cwd='/home/b6516071_gmail_com/supoclip').stdout)
env = cfg['services']['worker']['environment']
open('/tmp/worker.env','w').write(chr(10).join(f'{k}={v}' for k,v in env.items()) + chr(10))
print('env vars written:', len(env))
\" && sudo docker run -d --name supoclip-arq-worker --network supoclip-network --gpus all --env-file /tmp/worker.env -v /home/b6516071_gmail_com/supoclip/backend/src:/app/src -v supoclip_uploads:/app/uploads -v supoclip_clips:/app/clips -v /home/b6516071_gmail_com/supoclip/backend/fonts:/app/fonts -v /home/b6516071_gmail_com/supoclip/backend/transitions:/app/transitions -v /home/b6516071_gmail_com/supoclip/credentials:/app/credentials:ro supoclip-worker .venv/bin/arq src.workers.tasks.WorkerSettings && sleep 8 && sudo docker ps --format '{{.Names}}: {{.Status}}' | grep arq && sudo rm -f /tmp/worker.env && echo WORKER_STARTED" 2>&1 | tail -5
