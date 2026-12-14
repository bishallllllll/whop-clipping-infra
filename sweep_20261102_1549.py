import json, math

inv = json.load(open('/home/hatch/workspace/whop-clipping/whop-public-inventory.json'))
diff = json.load(open('/home/hatch/workspace/whop-clipping/whop-public-inventory.diff.json'))

def unlock(row):
    v = row.get('views_to_unlock_derived')
    if v is not None:
        return v
    rate = row.get('rate_per_1k') or row.get('rate')
    mn = row.get('min_payout') or row.get('min')
    if rate and mn:
        return math.ceil(mn / (rate * 0.9) * 1000)
    return None

def left_pct(rec):
    sp, tot = rec.get('budget_spent'), rec.get('budget_total')
    if sp is None or tot is None or not tot:
        return None
    return (tot - sp) / tot * 100

def is_passer(rec):
    rows = rec.get('platform_rows') or {}
    yt = rows.get('youtube')
    if not yt:
        return False
    lp = left_pct(rec)
    if lp is None or lp < 15:
        return False
    u = unlock(yt)
    if u is None or u > 5000:
        return False
    return True

def brief(rec):
    rows = rec.get('platform_rows') or {}
    yt = rows.get('youtube') or {}
    lp = left_pct(rec)
    return f"{rec.get('name')} | {rec.get('campaign_id','')[:8]} | {rec.get('brand')} | YT rate {yt.get('rate_per_1k') or yt.get('rate')} min {yt.get('min_payout') or yt.get('min')} unlock {unlock(yt)} left {lp:.1f}% spent {rec.get('budget_spent')}/{rec.get('budget_total')} files {rec.get('files_count')} hidden {rec.get('files_rules_content_hidden')}"

cur = {c['campaign_id']: c for c in inv['campaigns']}
changed_ids = {c['campaign_id'] for c in diff['changed']}
new_ids = {c['campaign_id'] for c in diff['new']}
dead_ids = {c['campaign_id'] for c in diff['dead']}

new_pass = {cid for cid, c in cur.items() if is_passer(c)}
old_pass = set()
for c in diff['changed']:
    if is_passer(c['before']):
        old_pass.add(c['campaign_id'])
for c in diff['dead']:
    if is_passer(c):
        old_pass.add(c['campaign_id'])
for cid, c in cur.items():
    if cid not in changed_ids and cid not in new_ids and cid not in dead_ids:
        if is_passer(c):
            old_pass.add(cid)

added = new_pass - old_pass
dropped = old_pass - new_pass
print(f"CURRENT passers (raw, incl joined): {len(new_pass)}")
print(f"OLD (514-pull) passers reconstructed: {len(old_pass)}")
print(f"ADDED passers: {len(added)} | DROPPED passers: {len(dropped)}")
print()
print("=== ADDED passers (detail) ===")
for cid in sorted(added, key=lambda x: cur[x].get('name','')):
    print(brief(cur[cid]))
print()
print("=== DROPPED passers (detail) ===")
for cid in sorted(dropped):
    src = None
    for c in diff['changed']:
        if c['campaign_id'] == cid:
            src = c['before']
    if src is None:
        for c in diff['dead']:
            if c['campaign_id'] == cid:
                src = c
    print(brief(src) if src else cid)
print()
print("=== NEWLY-PASSING changed items (before NOT passer -> after passer) ===")
n = 0
for c in diff['changed']:
    if not is_passer(c['before']) and is_passer(c['after']):
        n += 1
        print("BEFORE:", brief(c['before']))
        print("AFTER :", brief(c['after']))
        print()
print("newly-passing changed count:", n)
print()
print("=== CHANGED items that STOPPED passing (before passer -> after not) ===")
n2 = 0
for c in diff['changed']:
    if is_passer(c['before']) and not is_passer(c['after']):
        n2 += 1
        print("BEFORE:", brief(c['before']))
        print("AFTER :", brief(c['after']))
        print()
print("stopped-passing changed count:", n2)
