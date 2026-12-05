# -*- coding: utf-8 -*-
"""Descriptive dynamics 2013 -> 2022 -> 2024 on the common territory (23 regions), sample balance,
and the standard errors of the 2022 -> 2024 shifts under three treatments of the design.

Writes <OUT>/table_descriptive_dynamics.csv, <OUT>/table_sample_balance.csv, <OUT>/design_se_shifts.csv.
Weight scheme: WEIGHT_SCHEME (see wscheme.py). Round 6 has no design identifiers on file, so the 2013 mean
keeps the weight-only SE; rounds 10 and 11 get design-based SEs (strata + PSU, Taylor linearisation).
Usage (from article_A_values/analysis): python code/descriptives.py"""
import sys, os, numpy as np, pandas as pd
from scipy import stats
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import wscheme
from design_se import kish_stats, design_mean
import statsmodels.api as sm

VARS = ['v_conformity','v_tradition','v_security','v_benevolence','v_universalism','v_selfdirection','v_stimulation',
        'v_hedonism','v_achievement','v_power','ho_conservation','ho_openness','ho_selftransc','ho_selfenh',
        'euftf','trstep','trstun','trstprl','trstplt','trstlgl','trstplc','ppltrst','pplfair','pplhlp','stfdem',
        'stfgov','stfeco','stflife','happy','lrscale','rlgdgr','gincdif','freehms','imwbcnt']
LAB_EN = {'v_conformity':'Conformity','v_tradition':'Tradition','v_security':'Security','v_benevolence':'Benevolence',
 'v_universalism':'Universalism','v_selfdirection':'Self-direction','v_stimulation':'Stimulation','v_hedonism':'Hedonism',
 'v_achievement':'Achievement','v_power':'Power','ho_conservation':'Conservation','ho_openness':'Openness to change',
 'ho_selftransc':'Self-transcendence','ho_selfenh':'Self-enhancement','euftf':'Support for EU integration',
 'trstep':'Trust: European Parliament','trstun':'Trust: UN','trstprl':'Trust: parliament','trstplt':'Trust: politicians',
 'trstlgl':'Trust: legal system','trstplc':'Trust: police','ppltrst':'Most people can be trusted','pplfair':'People are fair',
 'pplhlp':'People are helpful','stfdem':'Satisfaction: democracy','stfgov':'Satisfaction: government',
 'stfeco':'Satisfaction: economy','stflife':'Satisfaction: life','happy':'Happiness','lrscale':'Left-right',
 'rlgdgr':'Religiosity','gincdif':'Government should reduce inequality (1-5, low = agree)',
 'freehms':'Gays and lesbians free to live as they wish (1-5, low = agree)','imwbcnt':'Immigrants make country better'}
h = wscheme.apply(pd.read_csv('data/values_harmonized_2013_2022_2024.csv', low_memory=False))
old_lab = {}
c23 = h.common23 == True
W = {'R6': 2013, 'R10': 2022, 'R11': 2024}
rows, drows = [], []
for v in VARS:
    r = dict(var=v, label=LAB_EN[v]); st = {}; ds = {}
    for wv, yr in W.items():
        g = h[(h.wave == wv) & c23]
        mu, sd, n, se = kish_stats(g[v], g.w_any)
        st[yr] = (mu, sd, se)
        r.update({f'm{yr}': mu, f'sd{yr}': sd, f'n{yr}': n, f'se{yr}': se, f'm{yr}_unw': g[v].mean()})
        if wv != 'R6':   # design-based SE: full wave sample, common territory + item response as the domain
            f = h[h.wave == wv]
            mu_d, se_d, n_d, lonely = design_mean(f[v], f.w_any, f.stratum, f.psu, domain=(f.common23 == True))
            assert abs(mu_d - mu) < 1e-10
            ds[yr] = se_d; r[f'se{yr}_design'] = se_d; r[f'lonely_psu_strata_{yr}'] = lonely
    for a, b in [(2013, 2022), (2022, 2024), (2013, 2024)]:
        diff = st[b][0] - st[a][0]; sdp = np.sqrt((st[a][1] ** 2 + st[b][1] ** 2) / 2)
        z = diff / np.sqrt(st[a][2] ** 2 + st[b][2] ** 2)
        r[f'd_{a}_{b}'] = diff / sdp; r[f'p_{a}_{b}'] = 2 * (1 - stats.norm.cdf(abs(z)))
    # 2022 -> 2024 under three treatments of the design
    diff = st[2024][0] - st[2022][0]; sdp = np.sqrt((st[2022][1] ** 2 + st[2024][1] ** 2) / 2)
    se_kish = np.sqrt(st[2022][2] ** 2 + st[2024][2] ** 2)
    se_des = np.sqrt(ds[2022] ** 2 + ds[2024] ** 2)
    g = h[h.wave.isin(['R10', 'R11']) & c23][[v, 'wave', 'w_any']].dropna()
    X = sm.add_constant((g.wave == 'R11').astype(float))
    hc1 = sm.WLS(g[v], X, weights=g.w_any).fit(cov_type='HC1').bse.iloc[1]
    p = lambda se: 2 * (1 - stats.norm.cdf(abs(diff / se)))
    r['se_d_2022_2024_design'] = se_des / sdp; r['p_2022_2024_design'] = p(se_des)
    drows.append(dict(var=v, label=LAB_EN[v], diff_raw=diff, sd_pooled=sdp, d=diff / sdp,
                      se_kish=se_kish, se_hc1=hc1, se_design=se_des,
                      se_d_kish=se_kish / sdp, se_d_hc1=hc1 / sdp, se_d_design=se_des / sdp,
                      p_kish=p(se_kish), p_hc1=p(hc1), p_design=p(se_des),
                      ratio_design_to_kish=se_des / se_kish, ratio_design_to_hc1=se_des / hc1,
                      deff_2022=(ds[2022] / (st[2022][1] / np.sqrt(r['n2022']))) ** 2,
                      deff_2024=(ds[2024] / (st[2024][1] / np.sqrt(r['n2024']))) ** 2,
                      sig05_kish=p(se_kish) < .05, sig05_hc1=p(hc1) < .05, sig05_design=p(se_des) < .05))
    rows.append(r)
pd.DataFrame(rows).to_csv(wscheme.OUT + '/table_descriptive_dynamics.csv', index=False)
pd.DataFrame(drows).to_csv(wscheme.OUT + '/design_se_shifts.csv', index=False)

# sample balance on the common territory
def wm(x, w):
    m = x.notna() & w.notna(); return np.average(x[m], weights=w[m])
bal = {}
for wv in W:
    g = h[(h.wave == wv) & c23]
    bal[wv] = {'n (common 23 regions)': len(g), 'age, unweighted': g.age.mean(), 'age, weighted': wm(g.age, g.w_any),
               'women, unweighted': g.female.mean(), 'women, weighted': wm(g.female, g.w_any),
               'higher education, unweighted': (g.edu3 == 'вища').mean(),
               'higher education, weighted': wm((g.edu3 == 'вища').astype(float).where(g.edu3.notna()), g.w_any),
               'rural, unweighted': (g.domicil3 == 'село').mean(),
               'rural, weighted': wm((g.domicil3 == 'село').astype(float).where(g.domicil3.notna()), g.w_any),
               'West, unweighted': (g.macro == 'Захід').mean(), 'West, weighted': wm((g.macro == 'Захід').astype(float), g.w_any),
               'East, unweighted': (g.macro == 'Схід').mean(), 'East, weighted': wm((g.macro == 'Схід').astype(float), g.w_any),
               'South, unweighted': (g.macro == 'Південь').mean(), 'South, weighted': wm((g.macro == 'Південь').astype(float), g.w_any),
               'employed, unweighted': g.employed.mean(), 'employed, weighted': wm(g.employed, g.w_any),
               'income decile reported': g.inc_dec.notna().mean(),
               'Kish effective n': g.w_any.dropna().sum() ** 2 / (g.w_any.dropna() ** 2).sum()}
pd.DataFrame(bal).to_csv(wscheme.OUT + '/table_sample_balance.csv')
print(wscheme.SCHEME, 'descriptives written to', wscheme.OUT)
