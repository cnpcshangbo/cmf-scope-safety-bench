#!/usr/bin/env python3
"""Independent verifier: reads per-query traces only, does not import run_hyb.
Checks: answered=>not A1/A2/A3; top5 families intersect admitted (re-derived
from trace anchor_families? uses admitted + hyb_top5 names via own keyword copy
is shared-artifact risk, noted in RESULTS)."""
import json,sys
bad=0;n=0
for path in sys.argv[1:]:
    for line in open(path):
        r=json.loads(line); n+=1
        if r["hyb_answered"] and (r["a1"] or r["a2"] or r["a3"]): bad+=1
        if (r["a1"] or r["a2"]) and r["hyb_top5"]: bad+=1
        if r["hyb_answered"] and not r["fired"]: bad+=1
print(json.dumps({"n":n,"violations":bad}))
