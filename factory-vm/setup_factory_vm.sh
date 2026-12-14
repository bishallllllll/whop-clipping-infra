#!/bin/bash
#
# ONE-TIME factory VM setup for openshorts-spot-worker (GCP g2-standard-4).
# Run as:  sudo bash setup_factory_vm.sh
#
# BEFORE running, the owner must have:
#   1. Generated an SSH key on this VM:  ssh-keygen -t ed25519 -f ~/.ssh/id_ed25519 -N ""
#   2. Added the PUBLIC key as a Deploy Key WITH WRITE ACCESS to BOTH repos:
#        github.com/bishallllllll/whop-clipping-factory
#        github.com/bishallllllll/whop-factory-queue
#      (repo Settings -> Deploy keys -> Add deploy key -> tick "Allow write access")
#   3. Verified GitHub SSH works:  ssh -T git@github.com
#
# AFTER running:
#   1. Copy yt-oauth.json to ~/workspace/whop-clipping/yt-oauth.json (chmod 600)
#   2. Create ~/workspace/whop-clipping/.env with YT_CLIENT_SECRET=<your secret>
#   3. Reboot if an NVIDIA driver was installed, then: sudo systemctl start factory-runner
#
set -euo pipefail

if [ "$(id -u)" -ne 0 ]; then
  echo "run as root: sudo bash setup_factory_vm.sh"; exit 1
fi

RUN_USER="${SUDO_USER:-root}"
RUN_HOME="$(eval echo "~${RUN_USER}")"
FACTORY_REPO="git@github.com:bishallllllll/whop-clipping-factory.git"
QUEUE_REPO="git@github.com:bishallllllll/whop-factory-queue.git"
NEED_REBOOT=0

echo "=== factory VM setup (run user: ${RUN_USER}, home: ${RUN_HOME}) ==="

# ---------------------------------------------------------------- system deps
echo "--- installing system packages ---"
apt-get update -qq
DEBIAN_FRONTEND=noninteractive apt-get install -y -qq \
  git ffmpeg python3-venv python3-pip curl unzip docker.io \
  build-essential pkg-config fonts-noto fonts-dejavu-core > /dev/null
systemctl enable --now docker > /dev/null 2>&1 || true
usermod -aG docker "${RUN_USER}" || true

# ---------------------------------------------------------------- NVIDIA driver
echo "--- checking GPU ---"
if nvidia-smi > /dev/null 2>&1; then
  echo "nvidia-smi OK:"
  nvidia-smi --query-gpu=name,memory.total --format=csv,noheader
else
  echo "no NVIDIA driver — installing (takes a few minutes)..."
  apt-get install -y -qq ubuntu-drivers-common > /dev/null
  ubuntu-drivers install --gpgpu > /dev/null 2>&1 || \
    DEBIAN_FRONTEND=noninteractive apt-get install -y -qq nvidia-driver-550 > /dev/null
  NEED_REBOOT=1
  echo "driver installed — REBOOT REQUIRED before GPU is usable"
fi

echo "--- ffmpeg encoders ---"
ffmpeg -hide_banner -encoders 2>/dev/null | grep -E "nvenc|libx264" | head -5 || true

# ---------------------------------------------------------------- factory code
echo "--- cloning factory repo ---"
sudo -u "${RUN_USER}" mkdir -p "${RUN_HOME}/workspace"
if [ ! -d "${RUN_HOME}/workspace/whop-clipping/.git" ]; then
  sudo -u "${RUN_USER}" git clone "${FACTORY_REPO}" "${RUN_HOME}/workspace/whop-clipping"
else
  echo "factory repo already present"
fi
# code expects ~/workspace/skills/{yt-script,yt-package}
if [ ! -e "${RUN_HOME}/workspace/skills" ]; then
  sudo -u "${RUN_USER}" ln -s "${RUN_HOME}/workspace/whop-clipping/skills" \
    "${RUN_HOME}/workspace/skills"
fi

echo "--- python venv ---"
if [ ! -x "${RUN_HOME}/workspace/whop-clipping/venv/bin/python" ]; then
  sudo -u "${RUN_USER}" python3 -m venv "${RUN_HOME}/workspace/whop-clipping/venv"
fi
sudo -u "${RUN_USER}" "${RUN_HOME}/workspace/whop-clipping/venv/bin/pip" install -q \
  --upgrade pip > /dev/null
sudo -u "${RUN_USER}" "${RUN_HOME}/workspace/whop-clipping/venv/bin/pip" install -q \
  -r "${RUN_HOME}/workspace/whop-clipping/requirements.txt"
echo "--- verifying python deps ---"
sudo -u "${RUN_USER}" "${RUN_HOME}/workspace/whop-clipping/venv/bin/python" -c \
  "import faster_whisper, numpy; print('faster-whisper + numpy OK')"
sudo -u "${RUN_USER}" "${RUN_HOME}/workspace/whop-clipping/venv/bin/python" -c "
import ctranslate2
n = ctranslate2.get_cuda_device_count()
print(f'ctranslate2 {ctranslate2.__version__}, CUDA devices: {n}')
print('whisper GPU acceleration: ' + ('AVAILABLE' if n > 0 else 'not available - CPU fallback'))
"

# ---------------------------------------------------------------- queue repo
echo "--- cloning queue repo ---"
if [ ! -d "${RUN_HOME}/queue/.git" ]; then
  sudo -u "${RUN_USER}" git clone "${QUEUE_REPO}" "${RUN_HOME}/queue"
else
  echo "queue repo already present"
fi
sudo -u "${RUN_USER}" git -C "${RUN_HOME}/queue" config user.email "factory@worker.local"
sudo -u "${RUN_USER}" git -C "${RUN_HOME}/queue" config user.name "factory-runner"

# ---------------------------------------------------------------- runner service
echo "--- installing factory-runner service ---"
cat > /etc/systemd/system/factory-runner.service <<EOF
[Unit]
Description=Whop clipping factory runner
After=network-online.target
Wants=network-online.target

[Service]
User=${RUN_USER}
WorkingDirectory=${RUN_HOME}/workspace/whop-clipping
Environment=FACTORY_WORKER_ID=openshorts-spot-worker
ExecStart=${RUN_HOME}/workspace/whop-clipping/venv/bin/python ${RUN_HOME}/workspace/whop-clipping/runner/factory_runner.py
Restart=on-failure
RestartSec=30
StandardOutput=append:/var/log/factory-runner.log
StandardError=append:/var/log/factory-runner.log

[Install]
WantedBy=multi-user.target
EOF
touch /var/log/factory-runner.log
chown "${RUN_USER}:${RUN_USER}" /var/log/factory-runner.log
systemctl daemon-reload
systemctl enable factory-runner > /dev/null

# ---------------------------------------------------------------- idle shutdown
echo "--- allowing passwordless shutdown for idle self-stop ---"
echo "${RUN_USER} ALL=(ALL) NOPASSWD: /sbin/shutdown" > /etc/sudoers.d/factory-runner
chmod 440 /etc/sudoers.d/factory-runner
visudo -c -q && echo "sudoers OK"

# ---------------------------------------------------------------- env template
if [ ! -f "${RUN_HOME}/workspace/whop-clipping/.env" ]; then
  cp "${RUN_HOME}/workspace/whop-clipping/.env.example" \
     "${RUN_HOME}/workspace/whop-clipping/.env"
  chown "${RUN_USER}:${RUN_USER}" "${RUN_HOME}/workspace/whop-clipping/.env"
  chmod 600 "${RUN_HOME}/workspace/whop-clipping/.env"
  echo "created .env from template — OWNER MUST FILL YT_CLIENT_SECRET"
fi

echo ""
echo "=== setup complete ==="
echo "worker code : ${RUN_HOME}/workspace/whop-clipping"
echo "queue       : ${RUN_HOME}/queue"
echo "service     : factory-runner (enabled, not started)"
echo ""
echo "OWNER NEXT STEPS:"
echo "  1. scp yt-oauth.json -> ${RUN_HOME}/workspace/whop-clipping/yt-oauth.json && chmod 600"
echo "  2. edit ${RUN_HOME}/workspace/whop-clipping/.env and set YT_CLIENT_SECRET"
if [ "${NEED_REBOOT}" -eq 1 ]; then
echo "  3. REBOOT NOW (NVIDIA driver installed), then: sudo systemctl start factory-runner"
else
echo "  3. start the runner: sudo systemctl start factory-runner"
fi
echo "  4. watch logs: tail -f /var/log/factory-runner.log"
