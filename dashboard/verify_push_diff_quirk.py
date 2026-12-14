#!/usr/bin/env python3
"""Leaf diff of artifact read-back vs dashboard-data.json, normalizing the
known U+FFFC emission quirk (feed cannot emit U+2014; server stores U+FFFC
in the 2 em-dash spots) before comparing. Prints diff paths or '0 diffs'."""
import json, numbers, sys

QUIRK_FROM = "\ufffc"
QUIRK_TO = "\u2014"

def denorm(o):
    if isinstance(o, dict):
        return { (k.replace(QUIRK_FROM, QUIRK_TO) if isinstance(k, str) else k):
                 denorm(v) for k, v in o.items() }
    if isinstance(o, list):
        return [denorm(v) for v in o]
    if isinstance(o, str):
        return o.replace(QUIRK_FROM, QUIRK_TO)
    return o

def leaves(obj, path=""):
    if isinstance(obj, dict):
        for k, v in obj.items():
            yield from leaves(v, f"{path}.{k}" if path else str(k))
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            yield from leaves(v, f"{path}[{i}]")
        else:
            pass
    else:
        yield (path, obj)

def norm(v):
    if isinstance(v, bool):
        return v
    if isinstance(v, numbers.Number):
        return float(v)
    return v

def main():
    envelope = json.load(open(sys.argv[1]))
    snap = denorm(envelope["data"]["snapshot"])
    disk = json.load(open("/home/hatch/workspace/whop-clipping/dashboard/dashboard-data.json"))
    a = dict(leaves(snap))
    b = dict(leaves(disk))
    diffs = []
    for p in sorted(set(a) | set(b)):
        if p not in a:
            diffs.append((p, "MISSING-IN-SNAPSHOT", b[p]))
        elif p not in b:
            diffs.append((p, a[p], "MISSING-ON-DISK"))
        elif norm(a[p]) != norm(b[p]):
            diffs.append((p, a[p], b[p]))
    if diffs:
        print(f"{len(diffs)} DIFFS (after U+FFFC quirk normalization):")
        for p, x, y in diffs[:50]:
            print(f"  {p}: snapshot={x!r} disk={y!r}")
        sys.exit(1)
    print("0 diffs (after U+FFFC quirk normalization)")

main()
