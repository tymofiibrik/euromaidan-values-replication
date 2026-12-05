# -*- coding: utf-8 -*-
"""Order-robust version of the reweighting decomposition in sources_of_change.py: Shapley values of the four blocks
(A demography and place, B occupation and work, C language and religion, D vote) for the change on the common territory.
For every subset S of blocks the earlier sample is reweighted to the later sample's distribution of S (logit of round
membership, as in sources_of_change.py); the Shapley value of a block is its average marginal contribution over all 24
orders. The four values sum to the contribution of all four blocks together; the remainder is change within groups.
Bootstrap: respondents resampled within round, sample design ignored.
Writes <OUT>/sources_shapley.csv and handoff/sources_shapley_subsets.csv (subset means, input of the R check).
Usage (from article_A_values/analysis): python code/sources_shapley.py [n_boot=100]"""
import sys, os, itertools, math, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import wscheme
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'sources_of_change.py'), encoding='utf-8').read()
exec(src.split("TR = [('R6', 'R10'")[0].replace("NB = int(sys.argv[1]) if len(sys.argv) > 1 else 300", "NB = 0"))   # data preparation and helper functions only
NB = int(sys.argv[1]) if len(sys.argv) > 1 else 100
KEYS = ['A', 'B', 'C', 'D']; SUBS = [s for r in range(1, 5) for s in itertools.combinations(KEYS, r)]
def subset_means(d, A, B, outs):
    a = d[(d.wave == A) & (d.common23 == True) & d.cov_ok]; b = d[(d.wave == B) & (d.common23 == True) & d.cov_ok]
    M = {(): {o: avg(a[o], a.w) for o in outs}}
    for s in SUBS:
        w = dfl_weights(a, b, sum([BLOCKS[k] for k in s], [])); M[s] = {o: avg(a[o], w) for o in outs}
    return M, {o: avg(b[o], b.w) - avg(a[o], a.w) for o in outs}
def shapley(M, o):
    v = lambda s: M[tuple(sorted(s))][o] - M[()][o]; n = len(KEYS); out = {}
    for k in KEYS:
        rest = [x for x in KEYS if x != k]; tot = 0.0
        for r in range(n):
            for s in itertools.combinations(rest, r): tot += math.factorial(r) * math.factorial(n - r - 1) / math.factorial(n) * (v(s + (k,)) - v(s))
        out[k] = tot
    return out
OUTS = list(OUT); rows = []; sub_rows = []; rng = np.random.default_rng(20261127)
for A, B, lab in [('R6', 'R10', '2013→2022'), ('R10', 'R11', '2022→2024')]:
    M, chg = subset_means(E, A, B, OUTS)
    for s, mm in M.items():
        for o in OUTS: sub_rows.append(dict(transition=lab, subset=''.join(s), outcome=o, mean=mm[o]))
    pt = {o: shapley(M, o) for o in OUTS}; bs = {o: [] for o in OUTS}; sub = E[E.wave.isin([A, B])]
    for k in range(NB):
        d = pd.concat([g.sample(len(g), replace=True, random_state=int(rng.integers(1e9))) for _, g in sub.groupby('wave')])
        Mb, cb = subset_means(d, A, B, OUTS)
        for o in OUTS: sh = shapley(Mb, o); sh['within'] = cb[o] - sum(sh.values()); bs[o].append(sh)
        if (k + 1) % 25 == 0: print(lab, 'boot', k + 1, flush=True)
    for o in OUTS:
        comp = dict(pt[o]); comp['within'] = chg[o] - sum(pt[o].values()); bd = pd.DataFrame(bs[o]) if NB else None
        for k, v in comp.items():
            rows.append(dict(transition=lab, outcome=o, component='shapley_' + k if k in KEYS else 'within_groups_all_blocks', est=v, change_common=chg[o],
                             lo=bd[k].quantile(.025) if NB else np.nan, hi=bd[k].quantile(.975) if NB else np.nan))
pd.DataFrame(rows).assign(n_boot=NB).to_csv(wscheme.OUT + '/sources_shapley.csv', index=False)
pd.DataFrame(sub_rows).to_csv(wscheme.HAND + '/sources_shapley_subsets.csv', index=False)
print(pd.DataFrame(rows)[lambda d: d.outcome.isin(['y', 'x'])].round(3).to_string())
