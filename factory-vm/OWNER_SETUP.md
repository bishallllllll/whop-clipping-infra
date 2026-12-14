# Factory VM — owner setup guide

One-time setup. Nothing secret crosses chat at any point: you create all
credentials directly on the VM / GitHub.

## Part A — GitHub repos (2 min, on github.com)

1. Create two **private** repos (no README, no .gitignore):
   - `whop-clipping-factory`
   - `whop-factory-queue`
2. Install the Muse GitHub App on both repos so Muse can push jobs/results:
   https://github.com/apps/meta-muse-ai/installations/new
   → select `whop-clipping-factory` and `whop-factory-queue` → Install
3. **Tell Muse "repos ready"** — he pushes the worker code + queue skeleton.

## Part B — VM deploy (SSH from your host machine)

The VM is `openshorts-spot-worker` (asia-east1-b). Start it first
(Muse can do this via his start/stop access, or `gcloud compute instances start`).

```bash
ssh muse@<vm-ip>
```

**1. Deploy key (so the VM can pull code + push results):**

```bash
ssh-keygen -t ed25519 -C "factory-vm" -f ~/.ssh/id_ed25519 -N ""
cat ~/.ssh/id_ed25519.pub
```

On github.com, for EACH of the two repos: Settings → Deploy keys →
Add deploy key → paste the key → **tick "Allow write access"** → Add key.

Verify: `ssh -T git@github.com` → should say you've authenticated.

**2. Run the setup script:**

```bash
mkdir -p /tmp/factory-setup && cd /tmp/factory-setup
# (get setup_factory_vm.sh onto the VM — Muse sends it as a file)
sudo bash setup_factory_vm.sh
```

This installs: system deps, NVIDIA driver (if missing), docker, the factory
code → `~/workspace/whop-clipping`, python venv, the queue repo → `~/queue`,
and the `factory-runner` systemd service (enabled, not started).

**3. Secrets (stay on the VM only):**

```bash
# copy your YouTube OAuth tokens from the host:
scp ~/workspace/whop-clipping/yt-oauth.json muse@<vm-ip>:~/workspace/whop-clipping/yt-oauth.json
ssh muse@<vm-ip> "chmod 600 ~/workspace/whop-clipping/yt-oauth.json"

# on the VM, set the client secret:
nano ~/workspace/whop-clipping/.env     # fill YT_CLIENT_SECRET=...
chmod 600 ~/workspace/whop-clipping/.env
```

**4. Start the runner:**

```bash
# reboot first ONLY if the setup installed an NVIDIA driver
sudo systemctl start factory-runner
tail -f /var/log/factory-runner.log
```

You should see `runner starting on openshorts-spot-worker`, then idle polling.

**5. Tell Muse "VM ready"** — he pushes a test job, starts the VM if needed,
and verifies an end-to-end cut → upload → result.

## Daily operation (autonomous after setup)

1. Muse writes the day's batch file to `whop-factory-queue/queue/jobs/`
2. Muse starts the VM (`gcloud compute instances start`)
3. Runner boots → claims jobs → cuts → uploads to YouTube → pushes
   `queue/done/<job>.result.json` **after every single upload**
4. Muse reads results → submits each URL to Whop within the 20-min SLA
5. Runner self-shuts down after 25 idle minutes (no pending jobs)

Preemption safety: if the spot VM is reclaimed mid-job, the runner reclaims
its own stale claims on next boot and resumes.
