# -*- coding: utf-8 -*-
"""Design-based standard errors by Taylor linearisation, written out by hand (no `survey` package).

Weighted mean as a ratio estimator: ybar = sum(w*y)/sum(w). Linearised value z_i = w_i*(y_i - ybar)/sum(w)
for units in the domain (item observed, territory filter) and 0 otherwise. With strata h and PSUs j:
    Var(ybar) = sum_h  n_h/(n_h - 1) * sum_j (z_hj - zbar_h)^2 ,   z_hj = sum of z_i in PSU j of stratum h,
n_h = number of PSUs in stratum h in the full sample (domain estimation keeps all PSUs).
Strata with a single PSU cannot contribute a within-stratum variance; they are centred at the grand mean of
PSU totals (the conservative 'adjust' rule of survey::options(survey.lonely.psu='adjust')).
No finite-population correction (sampling fractions are negligible)."""
import numpy as np, pandas as pd

def kish_stats(y, w):
    """Weighted mean, weighted SD (n/(n-1)), n, and the weight-only SE used in the earlier version: SD/sqrt(Kish n)."""
    m = y.notna() & w.notna(); y, w = y[m].values.astype(float), w[m].values.astype(float); n = len(y)
    mu = np.average(y, weights=w); sd = np.sqrt(np.average((y - mu) ** 2, weights=w) * n / (n - 1))
    neff = w.sum() ** 2 / (w ** 2).sum()
    return mu, sd, n, sd / np.sqrt(neff)

def design_mean(y, w, stratum, psu, domain=None):
    """Design-based mean and SE. y, w, stratum, psu: Series over the FULL wave sample; domain: boolean Series."""
    y = pd.to_numeric(y, errors='coerce')
    dom = y.notna() & w.notna()
    if domain is not None: dom &= domain.astype(bool)
    wv = w.fillna(0).values.astype(float); yv = y.fillna(0).values.astype(float); dv = dom.values
    W = (wv * dv).sum(); mu = (wv * yv * dv).sum() / W
    z = np.where(dv, wv * (yv - mu) / W, 0.0)
    t = pd.DataFrame({'h': stratum.values, 'j': psu.values, 'z': z}).groupby(['h', 'j'], as_index=False).z.sum()
    grand = t.z.mean(); var = 0.0; lonely = 0
    for _, g in t.groupby('h'):
        nh = len(g)
        if nh > 1: var += nh / (nh - 1) * ((g.z - g.z.mean()) ** 2).sum()
        else: var += (g.z.iloc[0] - grand) ** 2; lonely += 1
    return mu, float(np.sqrt(var)), int(dv.sum()), lonely
