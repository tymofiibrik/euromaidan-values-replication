# -*- coding: utf-8 -*-
"""Sensitivity of the composition result to the measurement caveat: Kitagawa-Oaxaca-Blinder decomposition on
(a) factor scores of the partial-scalar MGCFA (handoff/factor_scores_partial.csv, from invariance_scores.R) and
(b) raw, uncentred scores (mean of the available reversed items of each dimension; power; universalism).
Weights follow WEIGHT_SCHEME (wscheme.py). Writes <OUT>/decomp_kob_sensitivity_latent.csv.
Usage (from article_A_values/analysis): python code/kob_latent_sensitivity.py [nboot=300]"""
import sys, os, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import composition as cp, wscheme
nboot = int(sys.argv[1]) if len(sys.argv) > 1 else 300
h = pd.read_csv('data/values_harmonized_2013_2022_2024.csv', low_memory=False); h['rid'] = h.index
fs = pd.read_csv('handoff/factor_scores_partial.csv')
h = h.merge(fs, on='rid', how='left')
R = 7 - h[['ipcrtiv','imprich','ipeqopt','ipshabt','impsafe','impdiff','ipfrule','ipudrst','ipmodst','ipgdtim','impfree','iphlppl',
           'ipsuces','ipstrgv','ipadvnt','ipbhprp','iprspot','iplylfr','impenv','imptrad','impfun']]
RAW = {'raw_conservation': ['impsafe','ipstrgv','ipfrule','ipbhprp','ipmodst','imptrad'], 'raw_openness': ['ipcrtiv','impfree','impdiff','ipadvnt','ipgdtim','impfun'],
       'raw_selftransc': ['iphlppl','iplylfr','ipeqopt','ipudrst','impenv'], 'raw_selfenh': ['ipshabt','ipsuces','imprich','iprspot'],
       'raw_power': ['imprich','iprspot'], 'raw_universalism': ['ipeqopt','ipudrst','impenv']}
for k, c in RAW.items(): h[k] = R[c].mean(axis=1)   # all respondents with at least one of the items, as in the first version
LAB = {'fs_cons': 'Conservation (factor score)', 'fs_open': 'Openness (factor score)', 'fs_stra': 'Self-transcendence (factor score)',
       'fs_senh': 'Self-enhancement (factor score)', 'raw_conservation': 'Conservation (raw)', 'raw_openness': 'Openness (raw)',
       'raw_selftransc': 'Self-transcendence (raw)', 'raw_selfenh': 'Self-enhancement (raw)', 'raw_power': 'Power (raw)', 'raw_universalism': 'Universalism (raw)'}
d = cp.prep(wscheme.apply(h)); rows = []
for i, (a, b, lab) in enumerate(cp.TRANSITIONS):
    for j, o in enumerate(LAB):
        r = cp.kob(d, o, 'w_any', 'w_any', a, b, nboot=nboot, seed=5000 + 10 * i + j)
        g = d[(d.wave == 'R6') & d[o].notna()]; mu = cp.wmean(g[o].values, g.w_any.values)
        sd = float(np.sqrt(cp.wmean((g[o].values - mu) ** 2, g.w_any.values)))
        rows.append(dict(transition=lab, weighting='зважено', outcome=o, label=LAB[o], nA=r['nA'], nB=r['nB'], total=r['total'], E2=r['E2'],
                         E2_lo=r['E2_lo'], E2_hi=r['E2_hi'], sd_2013=sd, total_d=r['total'] / sd, E2_d=r['E2'] / sd,
                         share_E2=r['E2'] / r['total'] if abs(r['total']) > 1e-9 else np.nan))
pd.DataFrame(rows).to_csv(wscheme.OUT + '/decomp_kob_sensitivity_latent.csv', index=False)
print(wscheme.SCHEME, 'latent/raw KOB sensitivity written to', wscheme.OUT)
