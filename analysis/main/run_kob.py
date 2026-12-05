# -*- coding: utf-8 -*-
"""KOB bootstrap shard: python code/run_kob.py <infile> <shard> <nshards> <nboot>"""
import sys, os, pandas as pd
sys.path.insert(0, os.path.dirname(__file__))
import composition as cp, wscheme
infile, shard, nshards, nboot = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
d = cp.prep(wscheme.apply(pd.read_csv(infile, low_memory=False)))  # weight scheme: see wscheme.py
jobs = []
for i, (a, b, lab) in enumerate(cp.TRANSITIONS):
    for j, o in enumerate(cp.OUTCOMES):
        for k, (wn, wl) in enumerate([('w_any', 'зважено'), ('w_unw', 'незважено')]):
            jobs.append((d, o, wn, wn, a, b, nboot, 1000 * i + 10 * j + k, lab, wl))
res = [cp.kob_job(j) for n, j in enumerate(jobs) if n % nshards == shard]
pd.DataFrame(res).to_csv(f'{wscheme.HAND}/kob_shard_{shard}.csv', index=False)
