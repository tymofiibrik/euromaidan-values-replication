# -*- coding: utf-8 -*-
"""Results reported in the main text of working version 3 (28 November 2026).

Two scales are used, both in points of the original answer scale of the 21 portrait items (reversed: 1 = 'not like me at all',
6 = 'very much like me'):
  rating   - the mean of the items of a value; a value-group score is the mean of its values;
  priority - the rating minus the respondent's own mean rating of all 21 portraits (the person-centred score of the appendix tables).
Tables 1 and 2 report ratings (levels, change in points and in per cent) and, in Table 2, the change in priorities next to them.
Cohort, composition and regional results are computed on both scales (column `scale`).

  table1_2005_2013.csv        ten values, Ukraine, all territory surveyed, rounds 2-6: means, change 2005->2013 (points, per cent, p)
  table2_2013_2022_2024.csv   ten values and four groups, 23 common oblasts: means, change 2013->2022 and 2022->2024 (points, per cent, p),
                              and the same changes on centred scores for comparison
  cohort_means.csv            four value groups by birth cohort and round (both scales)
  mean_rating_by_region.csv   mean rating of all 21 portraits by macro-region and round
  cohort_decomposition.csv    Firebaugh (1989) decomposition into change within cohorts and cohort replacement
  composition_kob.csv         Kitagawa-Oaxaca-Blinder decomposition (two-fold, pooled coefficients), bootstrap intervals
  regions_change.csv          change 2013->2022 by macro-region with 95% intervals
  regions_interaction.csv     Wald tests of the round x macro-region interaction (HC1 and clustered by oblast)
  main_text_numbers.json      sample sizes and summary counts

Run from article_A_values/analysis:  python code/main_text_results.py [nboot=1000]
Reads data/values_harmonized_2013_2022_2024.csv and data/ua_pvq_items_r2_r5.csv. The R twin is code/main_text_results.R."""
import sys, os, json, numpy as np, pandas as pd
from scipy import stats
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import composition as cp
NBOOT = int(sys.argv[1]) if len(sys.argv) > 1 else 1000
OUT = 'output/main_text'; os.makedirs(OUT, exist_ok=True)
ITEMS = {'security': ['impsafe', 'ipstrgv'], 'conformity': ['ipfrule', 'ipbhprp'], 'tradition': ['ipmodst', 'imptrad'], 'benevolence': ['iphlppl', 'iplylfr'],
         'universalism': ['ipeqopt', 'ipudrst', 'impenv'], 'selfdirection': ['ipcrtiv', 'impfree'], 'stimulation': ['impdiff', 'ipadvnt'],
         'hedonism': ['ipgdtim', 'impfun'], 'achievement': ['ipshabt', 'ipsuces'], 'power': ['imprich', 'iprspot']}
GROUPS = {'conservation': ['security', 'conformity', 'tradition'], 'openness': ['selfdirection', 'stimulation', 'hedonism'],
          'selftransc': ['benevolence', 'universalism'], 'selfenh': ['achievement', 'power']}
CENTRED = {**{v: 'v_' + v for v in ITEMS}, **{g: 'ho_' + g for g in GROUPS}}
ALLIT = sum(ITEMS.values(), []); V = list(ITEMS); G = list(GROUPS); IND = V + G
SCALES = {'rating': {i: 'r_' + i for i in IND}, 'priority': dict(CENTRED)}
MACRO = {'Захід': 'West', 'Центр': 'Centre', 'Південь': 'South', 'Схід': 'East'}
COHORT = {'до 1950': 'before 1950', '1950–64': '1950-64', '1965–79': '1965-79', '1980–94': '1980-94', '1995+': '1995 and later'}

def ratings(df, minvalid):
    """Value and value-group ratings on the 1-6 scale (6 = very much like me); missing if fewer than `minvalid` valid items."""
    x = df[ALLIT].apply(pd.to_numeric, errors='coerce'); x = x.where((x >= 1) & (x <= 6)); R = 7 - x
    ok = R.notna().sum(axis=1) >= minvalid
    o = pd.DataFrame({'r_' + v: R[its].mean(axis=1).where(ok) for v, its in ITEMS.items()}, index=df.index)
    for g, vs in GROUPS.items(): o['r_' + g] = o[['r_' + v for v in vs]].mean(axis=1, skipna=False)   # missing if a value of the group is missing (as the centred scores)
    return o

def wstat(y, w):
    """Weighted mean, weighted variance and Kish's effective sample size."""
    k = y.notna() & w.notna(); y = y[k].values.astype(float); w = w[k].values.astype(float)
    m = np.sum(w * y) / np.sum(w); v = np.sum(w * (y - m) ** 2) / np.sum(w); neff = np.sum(w) ** 2 / np.sum(w ** 2)
    return m, v, neff, len(y)

def change(yA, wA, yB, wB):
    """Difference of two weighted means with a weight-only standard error (weighted SD / sqrt(effective n))."""
    mA, vA, nA, cA = wstat(yA, wA); mB, vB, nB, cB = wstat(yB, wB)
    se = np.sqrt(vA / nA + vB / nB); d = mB - mA
    return dict(mean_a=mA, mean_b=mB, diff=d, pct=100 * d / mA, se=se, lo=d - 1.96 * se, hi=d + 1.96 * se, p=2 * stats.norm.sf(abs(d / se)), n_a=cA, n_b=cB)

H = pd.read_csv('data/values_harmonized_2013_2022_2024.csv', low_memory=False)
H = pd.concat([H, ratings(H, 16)], axis=1)
for i in IND:                                              # same respondents as the centred scores of the appendix
    assert (H['r_' + i].notna() == H[CENTRED[i]].notna()).all(), i
_x = H[ALLIT].apply(pd.to_numeric, errors='coerce'); _x = _x.where((_x >= 1) & (_x <= 6))
H['mrat17'] = H['mrat'].where(_x.notna().sum(axis=1) >= 16)   # mean rating of all 21 portraits, for the respondents of Table 2 (at least 16 valid items)
H['w_any'] = H['w_official']                               # round weight released with each round (see Appendix D)

# ---------------------------------------------------------------- Table 1: 2005-2013, all territory surveyed
U = pd.read_csv('data/ua_pvq_items_r2_r5.csv'); U = pd.concat([U, ratings(U, 16)], axis=1)
R6 = H[H.wave == 'R6'].copy(); R6r = ratings(R6, 16); R6r['pspwght'] = R6.pspwght.values; R6r['essround'] = 6
E = pd.concat([U[['essround', 'pspwght'] + ['r_' + v for v in V]], R6r[['essround', 'pspwght'] + ['r_' + v for v in V]]], ignore_index=True)
YEAR = {2: 2005, 3: 2006, 4: 2009, 5: 2011, 6: 2013}
rows = []
for v in V:
    r = {'value': v}
    for k, yr in YEAR.items():
        g = E[E.essround == k]; r[f'mean_{yr}'] = wstat(g['r_' + v], g.pspwght)[0]
    a = E[E.essround == 2]; b = E[E.essround == 6]; c = change(a['r_' + v], a.pspwght, b['r_' + v], b.pspwght)
    r.update(diff_2005_2013=c['diff'], pct_2005_2013=c['pct'], se=c['se'], lo=c['lo'], hi=c['hi'], p=c['p'], n_2005=c['n_a'], n_2013=c['n_b']); rows.append(r)
T1 = pd.DataFrame(rows); T1.to_csv(f'{OUT}/table1_2005_2013.csv', index=False)

# ---------------------------------------------------------------- Table 2: 2013, January 2022, 2024, common territory
C = H[H.common23 == True].copy(); W = {'R6': C[C.wave == 'R6'], 'R10': C[C.wave == 'R10'], 'R11': C[C.wave == 'R11']}
rows = []
for i in IND:
    r = {'indicator': i, 'kind': 'value' if i in V else 'group'}
    for a, b, lab in [('R6', 'R10', '1322'), ('R10', 'R11', '2224'), ('R6', 'R11', '1324')]:
        c = change(W[a]['r_' + i], W[a].w_any, W[b]['r_' + i], W[b].w_any); k = change(W[a][CENTRED[i]], W[a].w_any, W[b][CENTRED[i]], W[b].w_any)
        if lab == '1322': r.update(mean_2013=c['mean_a'], mean_2022=c['mean_b'], n_2013=c['n_a'], n_2022=c['n_b'])
        if lab == '2224': r.update(mean_2024=c['mean_b'], n_2024=c['n_b'])
        r.update({f'diff_{lab}': c['diff'], f'pct_{lab}': c['pct'], f'lo_{lab}': c['lo'], f'hi_{lab}': c['hi'], f'p_{lab}': c['p'],
                  f'centred_diff_{lab}': k['diff'], f'centred_p_{lab}': k['p']})
    rows.append(r)
T2 = pd.DataFrame(rows); T2.to_csv(f'{OUT}/table2_2013_2022_2024.csv', index=False)
mr = {lab: change(W[a].mrat17, W[a].w_any, W[b].mrat17, W[b].w_any) for a, b, lab in [('R6', 'R10', '1322'), ('R10', 'R11', '2224')]}   # mean rating of all 21 portraits

# ---------------------------------------------------------------- cohorts
D = cp.prep(H)                                             # common territory, complete covariates (same sample as the appendix decompositions)
rows = []
for sc, col in SCALES.items():
    for (wv, co), g in D.dropna(subset=['cohort']).groupby(['wave', 'cohort']):
        r = {'scale': sc, 'wave': wv, 'year': {'R6': 2013, 'R10': 2022, 'R11': 2024}[wv], 'cohort': COHORT[co], 'n': int(g['r_power'].notna().sum())}
        for i in G: r[i] = wstat(g[col[i]], g.w_any)[0]
        rows.append(r)
CM = pd.DataFrame(rows); CM.to_csv(f'{OUT}/cohort_means.csv', index=False)
rows = []
for sc, col in SCALES.items():
    for a, b, lab in [('R6', 'R10', '2013-2022'), ('R10', 'R11', '2022-2024')]:
        for i in IND:
            r, det = cp.cohort_decomp(D, col[i], a, b, 'w_any'); r.update(scale=sc, indicator=i, transition=lab, share_within=r['intra'] / r['total'] if abs(r['total']) > 1e-9 else np.nan)
            det = det.dropna(subset=['yA', 'yB']); r.update(n_cohorts=len(det), n_cohorts_same_sign=int((np.sign(det.yB - det.yA) == np.sign(r['total'])).sum())); rows.append(r)
CD = pd.DataFrame(rows).rename(columns={'intra': 'within_cohort'})[['scale', 'transition', 'indicator', 'total', 'within_cohort', 'replacement', 'share_within', 'n_cohorts', 'n_cohorts_same_sign', 'check']]
CD.to_csv(f'{OUT}/cohort_decomposition.csv', index=False)

# ---------------------------------------------------------------- composition (Kitagawa-Oaxaca-Blinder)
rows = []
for s_, (sc, col) in enumerate(SCALES.items()):
    for t, (a, b, lab) in enumerate([('R6', 'R10', '2013-2022'), ('R10', 'R11', '2022-2024')]):
        for j, i in enumerate(IND):
            r = cp.kob(D, col[i], 'w_any', 'w_any', a, b, nboot=NBOOT, seed=5000 + 1000 * s_ + 100 * t + j)
            rows.append(dict(scale=sc, transition=lab, indicator=i, n_a=r['nA'], n_b=r['nB'], total=r['total'], total_lo=r['total_lo'], total_hi=r['total_hi'],
                             composition=r['E2'], composition_lo=r['E2_lo'], composition_hi=r['E2_hi'], within_groups=r['U2'], within_lo=r['U2_lo'], within_hi=r['U2_hi'],
                             **{'composition_' + g_: r['E2_' + g_] for g_ in cp.COVGROUPS}))
KB = pd.DataFrame(rows); KB.to_csv(f'{OUT}/composition_kob.csv', index=False)

# ---------------------------------------------------------------- regions, 2013 -> January 2022
rows = []
for sc, col in SCALES.items():
    for mk, me in MACRO.items():
        a = W['R6'][W['R6'].macro == mk]; b = W['R10'][W['R10'].macro == mk]
        for i in IND:
            c = change(a[col[i]], a.w_any, b[col[i]], b.w_any); rows.append(dict(scale=sc, macro=me, indicator=i, **{k: c[k] for k in ('mean_a', 'mean_b', 'diff', 'pct', 'lo', 'hi', 'p', 'n_a', 'n_b')}))
RG = pd.DataFrame(rows); RG.to_csv(f'{OUT}/regions_change.csv', index=False)
OBL = C[C.wave.isin(['R6', 'R10'])].groupby('macro').oblast.unique()
def wald_interaction(sc, i):
    yc = SCALES[sc][i]; d = C[C.wave.isin(['R6', 'R10']) & C[yc].notna() & C.macro.notna()]
    late = (d.wave == 'R10').values.astype(float); m = [(d.macro == k).values.astype(float) for k in ['Захід', 'Південь', 'Схід']]   # reference: Centre
    X = np.column_stack([np.ones(len(d)), late] + m + [late * x for x in m]); y = d[yc].values.astype(float); w = d.w_any.values.astype(float)
    XtWX = X.T @ (X * w[:, None]); bread = np.linalg.inv(XtWX); beta = bread @ (X.T @ (w * y)); u = (X * (w * (y - X @ beta))[:, None])
    n, k = X.shape; Rm = np.zeros((3, k)); Rm[0, 5] = Rm[1, 6] = Rm[2, 7] = 1; out = {}
    V_hc1 = bread @ (u.T @ u) @ bread * n / (n - k)
    cl = pd.factorize(d.oblast)[0]; S = np.zeros((cl.max() + 1, k)); np.add.at(S, cl, u); Gc = cl.max() + 1
    V_cl = bread @ (S.T @ S) @ bread * Gc / (Gc - 1) * (n - 1) / (n - k)
    for nm, Vc in [('hc1', V_hc1), ('cluster', V_cl)]:
        b_ = Rm @ beta; Wd = float(b_ @ np.linalg.solve(Rm @ Vc @ Rm.T, b_)); out['wald_' + nm] = Wd; out['p_' + nm] = float(stats.chi2.sf(Wd, 3))
    return dict(scale=sc, indicator=i, n=n, n_oblasts=int(Gc), **out)
RI = pd.DataFrame([wald_interaction(sc, i) for sc in SCALES for i in IND]); RI.to_csv(f'{OUT}/regions_interaction.csv', index=False)
rows = []
for mk, me in MACRO.items():
    a = W['R6'][W['R6'].macro == mk]; b = W['R10'][W['R10'].macro == mk]; c = change(a.mrat17, a.w_any, b.mrat17, b.w_any)
    rows.append(dict(macro=me, oblasts=len(OBL[mk]), mean_2013=c['mean_a'], mean_2022=c['mean_b'], diff=c['diff'], lo=c['lo'], hi=c['hi'], p=c['p'], n_2013=c['n_a'], n_2022=c['n_b']))
MRR = pd.DataFrame(rows); MRR.to_csv(f'{OUT}/mean_rating_by_region.csv', index=False)

# ---------------------------------------------------------------- summary numbers
mapm = pd.read_csv('output/value_map_ca_means.csv'); mapm = mapm[mapm.cntry == 'UA'].set_index('round')
t2v = T2[T2.kind == 'value']
NUM = dict(nboot=NBOOT, n_2005=int(T1.n_2005.max()), n_2013_all=int(T1.n_2013.max()), n_2013=int(T2.n_2013.max()), n_2022=int(T2.n_2022.max()), n_2024=int(T2.n_2024.max()),
           table1_max_abs_diff_from_map_means=float(max(abs(T1.set_index('value')[f'mean_{yr}'][v] - mapm.loc[k, 'v_' + v]) for k, yr in YEAR.items() for v in V)),
           values_sig_1322=int((t2v.p_1322 < .05).sum()), values_sig_2224=int((t2v.p_2224 < .05).sum()), ind_sig_1322=int((T2.p_1322 < .05).sum()), ind_sig_2224=int((T2.p_2224 < .05).sum()),
           centred_ind_sig_1322=int((T2.centred_p_1322 < .05).sum()), centred_ind_sig_2224=int((T2.centred_p_2224 < .05).sum()),
           max_abs_diff_2224=float(T2.diff_2224.abs().max()), max_abs_pct_2224=float(T2.pct_2224.abs().max()), max_abs_diff_2224_indicator=T2.loc[T2.diff_2224.abs().idxmax(), 'indicator'],
           mean_rating_diff_1322=mr['1322']['diff'], mean_rating_p_1322=mr['1322']['p'], mean_rating_diff_2224=mr['2224']['diff'], mean_rating_p_2224=mr['2224']['p'],
           kob_max_abs_composition_1322={sc: float(KB[(KB.transition == '2013-2022') & (KB.scale == sc)].composition.abs().max()) for sc in SCALES},
           kob_composition_sig_1322={sc: int(((KB.transition == '2013-2022') & (KB.scale == sc) & ((KB.composition_lo > 0) | (KB.composition_hi < 0))).sum()) for sc in SCALES},
           regions_interaction_sig_values_hc1={sc: int((RI[RI.indicator.isin(V) & (RI.scale == sc)].p_hc1 < .05).sum()) for sc in SCALES}, regions_interaction_sig_values_cluster={sc: int((RI[RI.indicator.isin(V) & (RI.scale == sc)].p_cluster < .05).sum()) for sc in SCALES},
           macro_oblasts={MACRO[k]: len(v) for k, v in OBL.items()}, n_prepared={w_: int((D.wave == w_).sum()) for w_ in ['R6', 'R10', 'R11']})
json.dump(NUM, open(f'{OUT}/main_text_numbers.json', 'w'), indent=1, ensure_ascii=False)
print(json.dumps(NUM, indent=1, ensure_ascii=False))
