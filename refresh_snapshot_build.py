import json, collections, datetime, os
BASE = os.path.expanduser("~/workspace/whop-clipping")
def load(n):
    with open(os.path.join(BASE, n)) as f:
        return json.load(f)

m = load("channel-campaign-map.json")
led = load("submissions-ledger.json")
caps = load("upload-caps.json")
ws = load("workflow-state.json")

print("MAP TOP KEYS:", list(m.keys()))
for k in m:
    if k not in ("channels","campaigns"):
        print("MAP EXTRA", k, "->", json.dumps(m[k])[:500])
print("CHANNELS:", len(m.get("channels", {})))
print("CAMPAIGNS:", len(m.get("campaigns", {})))
print("LEDGER TOP KEYS:", list(led.keys()))
entries = led["entries"]
print("ENTRIES:", len(entries))
sample = next(iter(entries.values()))
print("SAMPLE ENTRY KEYS:", list(sample.keys()))
print("SAMPLE ENTRY:", json.dumps(sample)[:800])
# status values
print("STATUSES:", collections.Counter(e.get("status","") for e in entries.values()))
# submitted field names / formats
keys = collections.Counter()
for e in entries.values():
    keys.update(e.keys())
print("ENTRY FIELD COUNTS:", dict(keys))
# channel field sample
ch0 = next(iter(m["channels"].values()))
print("CHANNEL SAMPLE:", json.dumps(ch0)[:600])
camp0 = next(iter(m["campaigns"].values()))
print("CAMPAIGN SAMPLE KEYS:", list(camp0.keys()))
