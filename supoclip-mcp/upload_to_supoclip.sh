#!/bin/bash
# Upload a local file to SupoClip RELIABLY: scp to VM, then POST /upload from INSIDE the VM.
# Direct multipart POST through the IAP tunnel from this sandbox FAILS ("No video file provided") — the tunnel/proxy chain mangles it. Verified working 2026-10-20.
# Usage: upload_to_supoclip.sh /abs/path/file.mp4  -> prints {"video_path": "upload://..."}
set -e
export PATH="$HOME/google-cloud-sdk/bin:$PATH"
F="$1"; BASE=$(basename "$F")
KEY=$(head -1 ~/workspace/supoclip-mcp/.env | cut -d= -f2)
gcloud compute scp "$F" "openshorts-spot-worker:/tmp/$BASE" --zone=asia-east1-b --project=project-d476728c-297a-4484-b02 --tunnel-through-iap 2>/dev/null
gcloud compute ssh openshorts-spot-worker --zone=asia-east1-b --project=project-d476728c-297a-4484-b02 --tunnel-through-iap --ssh-flag="-o StrictHostKeyChecking=no" --ssh-flag="-o UserKnownHostsFile=/dev/null" --command="curl -s -m 120 -X POST http://localhost:8000/upload -H 'Authorization: Bearer $KEY' -F 'video=@/tmp/$BASE'" 2>/dev/null | tail -1
