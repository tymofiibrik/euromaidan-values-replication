# -*- coding: utf-8 -*-
"""DiNardo-Fortin-Lemieux reweighting and Firebaugh cohort decomposition (driver; functions in composition.py).
Writes <OUT>/decomp_dfl.csv, <OUT>/decomp_cohort.csv, <OUT>/decomp_cohort_detail.csv.
Usage (from article_A_values/analysis): python code/decomp_dfl_cohort.py <infile> [nboot_dfl=500]"""
import sys, os, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import composition as cp, wscheme
infile = sys.argv[1]; nboot = int(sys.argv[2]) if len(sys.argv) > 2 else 500
d = cp.prep(wscheme.apply(pd.read_csv(infile, low_memory=False)))
def sd2013(o, wn):
    g = d[(d.wave == 'R6') & d[o].notna()]; mu = cp.wmean(g[o].values, g[wn].values)
    return float(np.sqrt(cp.wmean((g[o].values - mu) ** 2, g[wn].values)))
dfl_rows, coh_rows, det_rows = [], [], []
for a, b, lab in cp.TRANSITIONS:
    for wn, wl in [('w_any', 'зважено'), ('w_unw', 'незважено')]:
        res, ess, m = cp.dfl(d, cp.OUTCOMES, a, b, wn, nboot=nboot, seed=2)
        res.insert(0, 'transition', lab); res.insert(1, 'weighting', wl)
        res['label'] = res.outcome.map(cp.LABELS); res['sd_2013'] = [sd2013(o, 'w_any') for o in res.outcome]   # weighted 2013 SD in both rows
        res['ess_cf'] = ess; res['pseudo_r2_logit'] = 1 - m.deviance / m.null_deviance
        dfl_rows.append(res)
        for o in cp.OUTCOMES:
            r, det = cp.cohort_decomp(d, o, a, b, wn)
            r.update(transition=lab, weighting=wl, label=cp.LABELS[o],
                     share_intra=r['intra'] / r['total'] if abs(r['total']) > 1e-9 else np.nan)
            coh_rows.append(r); det['outcome'] = o; det['transition'] = lab; det['weighting'] = wl; det_rows.append(det)
cols = ['transition','weighting','outcome','label','mean_A','mean_B','mean_B_cf','total','total_lo','total_hi','composition',
        'comp_lo','comp_hi','behaviour','share_comp','sd_2013','ess_cf','pseudo_r2_logit']
pd.concat(dfl_rows)[cols].to_csv(wscheme.OUT + '/decomp_dfl.csv', index=False)
pd.DataFrame(coh_rows)[['transition','weighting','outcome','label','mean_A','mean_B','total','intra','replacement','share_intra']].to_csv(wscheme.OUT + '/decomp_cohort.csv', index=False)
pd.concat(det_rows).to_csv(wscheme.OUT + '/decomp_cohort_detail.csv', index=False)
print(wscheme.SCHEME, 'DFL + cohort decompositions written to', wscheme.OUT)
