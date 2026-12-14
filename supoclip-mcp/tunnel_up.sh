#!/bin/bash
# Re-establish the IAP SSH tunnel to openshorts-spot-worker (REST :18000, MCP :19100).
# Health check MUST use --noproxy: the sandbox egress proxy answers plain curl with a false "healthy".
export PATH="$HOME/google-cloud-sdk/bin:$PATH"
if curl -s --noproxy '*' -m 5 http://localhost:18000/health | grep -q healthy; then
  echo "TUNNEL_ALREADY_UP"
  exit 0
fi
setsid nohup gcloud compute ssh openshorts-spot-worker --zone=asia-east1-b --project=project-d476728c-297a-4484-b02 --tunnel-through-iap --ssh-flag="-o StrictHostKeyChecking=no" --ssh-flag="-o UserKnownHostsFile=/dev/null" --ssh-flag="-o ServerAliveInterval=30" -- -L 18000:localhost:8000 -L 19100:localhost:9100 -N >/tmp/tunnel.log 2>&1 &
for i in $(seq 1 12); do
  sleep 10
  if curl -s --noproxy '*' -m 5 http://localhost:18000/health | grep -q healthy; then
    echo "TUNNEL_UP after ~${i}0s"
    curl -s --noproxy '*' -m 5 http://localhost:18000/health
    echo
    exit 0
  fi
done
echo "TUNNEL_FAILED"
tail -5 /tmp/tunnel.log
exit 1
