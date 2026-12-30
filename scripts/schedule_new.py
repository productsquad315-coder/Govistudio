#!/usr/bin/env python3
"""Give every article that is not yet live a release date, in even weekly batches that mix topics.
Usage: schedule_new.py LIVE_GIT_REF FIRST_DATE BATCHES     (writes library/schedule.json, keeps dates already set)"""
import json, subprocess, sys
from collections import defaultdict
from datetime import date, timedelta
from library import ROOT, load_all
ref, first, n = sys.argv[1], date.fromisoformat(sys.argv[2]), int(sys.argv[3])
live = set(subprocess.check_output(["git", "ls-tree", "-r", "--name-only", ref, "blog"], text=True, cwd=ROOT).split())
f = ROOT / "library/schedule.json"; sched = json.loads(f.read_text()) if f.exists() else {}
by = defaultdict(list)
for p in load_all():
    if p["kind"] == "articles" and p["path"] + "/index.html" not in live and p["path"] not in sched: by[p["topic"]].append(p["path"])
mixed = [x for t in sorted(by) for x in by[t]]
for i, path in enumerate(mixed): sched[path] = (first + timedelta(days=7 * (i % n))).isoformat()
f.write_text(json.dumps(sched, indent=1, sort_keys=True) + "\n")
c = defaultdict(int)
for d in sched.values(): c[d] += 1
print(len(mixed), "newly scheduled;", dict(sorted(c.items())))
