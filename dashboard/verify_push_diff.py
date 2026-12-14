#!/usr/bin/env python3
"""Leaf-by-leaf diff: artifact read-back (stdin, envelope {"data":{"snapshot":...},"ok":true})
vs dashboard-data.json on disk. Float/int tolerant. Prints diff paths or '0 diffs'."""
import json, sys, numbers

def leaves(obj, path=""):
    if isinstance(obj, dict):
        for k, v in obj.items():
            yield from leaves(v, f"{path}.{k}" if path else str(k))
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            yield from leaves(v, f"{path}[{i}]")
    else:
        yield (path, obj)

def norm(v):
    if isinstance(v, bool):
        return v
    if isinstance(v, numbers.Number):
        return float(v)
    return v

def main():
    envelope = json.load(sys.stdin)
    snap = envelope["data"]["snapshot"]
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
        print(f"{len(diffs)} DIFFS:")
        for p, x, y in diffs[:50]:
            print(f"  {p}: snapshot={x!r} disk={y!r}")
        sys.exit(1)
    print("0 diffs")

main()
