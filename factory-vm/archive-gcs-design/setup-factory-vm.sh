#!/usr/bin/env bash
# =============================================================================
# openshorts-spot-worker — one-time factory setup
# Run ONCE on the VM (as a sudo-capable user):  sudo bash setup-factory-vm.sh
# Idempotent: safe to re-run.
# =============================================================================
set -euo pipefail

FACTORY=/opt/factory
USER_RUNNING="$(whoami)"

echo "==> apt base"
sudo apt-get update -y
sudo DEBIAN_FRONTEND=noninteractive apt-get install -y \
  python3 python3-venv python3-pip ffmpeg git curl wget \
  build-essential pkg-config \
  fonts-noto fonts-dejavu-core \
  ubuntu-drivers-common

echo "==> NVIDIA driver for L4 (g2-standard-4)"
if ! command -v nvidia-smi >/dev/null 2>&1 || ! nvidia-smi >/dev/null 2>&1; then
  sudo ubuntu-drivers autoinstall || \
    sudo DEBIAN_FRONTEND=noninteractive apt-get install -y nvidia-driver-550-server
fi
nvidia-smi | head -5

echo "==> factory tree"
sudo mkdir -p "$FACTORY"/{factory,skills,secrets,work,queue,logs}
sudo chown -R "$USER_RUNNING":"$USER_RUNNING" "$FACTORY"
chmod 700 "$FACTORY/secrets"

echo "==> python venv (faster-whisper w/ CUDA wheels)"
if [ ! -d "$FACTORY/venv" ]; then
  python3 -m venv "$FACTORY/venv"
fi
"$FACTORY/venv/bin/pip" install -q --upgrade pip
"$FACTORY/venv/bin/pip" install -q \
  faster-whisper \
  google-api-python-client google-auth google-auth-oauthlib requests

echo "==> faster-whisper CUDA smoke test"
"$FACTORY/venv/bin/python" - <<'PY'
from faster_whisper import WhisperModel
import ctranslate2
print("ctranslate2:", ctranslate2.__version__, "cuda_available:", ctranslate2.get_cuda_device_count() > 0)
PY

echo "==> runner environment file"
# Bucket + job-queue config. Edit if your bucket name differs.
sudo tee /etc/factory.env >/dev/null <<'ENV'
FACTORY_DIR=/opt/factory
BUCKET=whop-factory-queue
IDLE_MINUTES=20
SCRAPER_DEFAULT=multimodal-lite
ENV
sudo chmod 644 /etc/factory.env

echo "==> systemd service"
sudo tee /etc/systemd/system/factory-runner.service >/dev/null <<'SVC'
[Unit]
Description=Whop clipping factory runner
After=network-online.target
Wants=network-online.target

[Service]
Type=simple
EnvironmentFile=/etc/factory.env
ExecStart=/opt/factory/venv/bin/python /opt/factory/runner.py
Restart=on-failure
RestartSec=10
StandardOutput=append:/opt/factory/logs/runner.log
StandardError=append:/opt/factory/logs/runner.log

[Install]
WantedBy=multi-user.target
SVC
sudo systemctl daemon-reload
sudo systemctl enable factory-runner.service

echo ""
echo "================= NEXT STEPS (manual, from your host) ================="
echo "1. Copy the pipeline code: scp -r <local>/whop-clipping/factory <local>/whop-clipping/yt_upload.py"
echo "   <local>/skills/yt-*  <vm-user>@openshorts-spot-worker:/opt/factory/"
echo "2. Copy YOUR channel OAuth tokens (directly from your host, never via chat):"
echo "     scp <local>/yt-oauth.json <vm-user>@openshorts-spot-worker:/opt/factory/secrets/yt-oauth.json"
echo "   then on the VM: chmod 600 /opt/factory/secrets/yt-oauth.json"
echo "3. Create GCS bucket 'whop-factory-queue' and grant the VM service account"
echo "   roles/storage.objectAdmin on it (Cloud Console; no keys needed)."
echo "4. Seed queue: gsutil cp job.json gs://whop-factory-queue/jobs/pending/"
echo "   (job spec format in README.md)"
echo "5. sudo systemctl start factory-runner.service"
echo "6. Watch: tail -f /opt/factory/logs/runner.log"
echo "======================================================================="
