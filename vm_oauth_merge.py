"""Merge real OAuth grants into VM's yt-oauth.json, removing alias hack entries."""
import json
import base64
import sys
import os

OAUTH_FILE = '/home/muse/workspace/whop-clipping/yt-oauth.json'

# Read payload from stdin (base64)
b64 = sys.stdin.read().strip()
payload = json.loads(base64.b64decode(b64).decode())

# Load current VM file
vm_data = json.load(open(OAUTH_FILE))
vm_accts = vm_data.get('accounts', {})

# Remove alias hack entries (these pointed to ClipArena's grant)
for alias in ['foundercodex', 'founder-codex']:
    if alias in vm_accts:
        del vm_accts[alias]
        print(f"removed alias: {alias}")

# Merge real grants (overwrites the aliased UCIymj4XP5SYenXgmn2gs3Ow)
for cid, acct in payload['accounts'].items():
    vm_accts[cid] = acct
    print(f"merged real grant: {cid}")

# Ensure client_secret present
if payload.get('client_secret') and not vm_data.get('client_secret'):
    vm_data['client_secret'] = payload['client_secret']
    print("set client_secret")

vm_data['accounts'] = vm_accts

# Write back with 0600
with open(OAUTH_FILE, 'w') as f:
    json.dump(vm_data, f, indent=1)
os.chmod(OAUTH_FILE, 0o600)
print(f"done: {len(vm_accts)} accounts total")
for cid in vm_accts:
    print(f" - {cid}")
