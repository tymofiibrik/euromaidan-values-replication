# -*- coding: utf-8 -*-
"""Value map of the article (Figure 1): correspondence analysis of 'country-round x ten Schwartz values', ESS rounds 1-11.

The method is that of the public interactive map (https://github.com/tymofiibrik/europe-values-map; script values_ca_axes.py),
reproduced here step for step with the same seed, so that the article and the public map show the same coordinates:
  1. the 21 portrait items are reversed to 1-6 (6 = very much like me); respondents with at least 16 valid items are kept;
  2. ten value scores are item means; they are NOT centred on the respondent's own mean;
  3. country-round means are weighted with pspwght (for Ukraine in round 11 pspwght equals the official design weight);
     Ukraine in round 10 comes from the national file (23 common oblasts), because Ukraine is not in the integrated round-10 file;
  4. one correspondence analysis is fitted to the matrix of all country-rounds; coordinates are in principal scaling;
     signs are fixed so that hedonism is on the right and power at the top;
  5. standard errors: bootstrap of respondents within country-round (200 draws), axes held fixed.
Added for the article: the Ukrainian points of 2013 and 2024 recomputed on the 23 common oblasts from the analysis file
(supplementary rows projected on the same axes), the exact contribution of each value to each step of Ukraine's path,
the correlation of the two dimensions with the conventional higher-order difference scores, and a comparison with the
coordinates published with the interactive map.

Needs the raw integrated ESS files. Usage (from article_A_values/analysis):  python code/value_map_ca.py <folder with ess1e06_7.parquet ... ess11e04_2.parquet>
Reads : data/values_harmonized_2013_2022_2024.csv, data/ess_r11_ukraine_official_weights.csv, output/value_map_all_rounds.csv,
        data/github_value_map_coordinates.csv (coordinates published with the interactive map)
Writes: output/value_map_ca_all_rounds.csv, value_map_ca_value_positions.csv, value_map_ca_means.csv, value_map_ca_ukraine.csv,
        value_map_ca_contributions.csv, value_map_ca_numbers.json
"""
import sys, json, numpy as np, pandas as pd, pyarrow.parquet as pq

ESS = sys.argv[1].rstrip('/'); OUT = 'output'
ITEMS = {'v_security': ['impsafe', 'ipstrgv'], 'v_conformity': ['ipfrule', 'ipbhprp'], 'v_tradition': ['ipmodst', 'imptrad'], 'v_benevolence': ['iphlppl', 'iplylfr'],
         'v_universalism': ['ipeqopt', 'ipudrst', 'impenv'], 'v_selfdirection': ['ipcrtiv', 'impfree'], 'v_stimulation': ['impdiff', 'ipadvnt'],
         'v_hedonism': ['ipgdtim', 'impfun'], 'v_achievement': ['ipshabt', 'ipsuces'], 'v_power': ['imprich', 'iprspot']}
ALL = sum(ITEMS.values(), []); V = list(ITEMS)
FILES = {1: 'ess1e06_7', 2: 'ess2e03_6', 3: 'ess3e03_7', 4: 'ess4e04_6', 5: 'ess5e03_6', 6: 'ess6e02_7', 7: 'ess7e02_3', 8: 'ess8e02_3', 9: 'ess9e03_3', 10: 'ess10e03_3', 11: 'ess11e04_2'}
NB = 200; rng = np.random.default_rng(20261123)

def scores(x, cntry, w, rnd):
    for c in ALL: x[c] = pd.to_numeric(x[c], errors='coerce').where(lambda s: s.between(1, 6))
    R = 7 - x[ALL]; ok = (R.notna().sum(axis=1) >= 16) & w.notna()
    o = pd.DataFrame({v: R.loc[ok, its].mean(axis=1) for v, its in ITEMS.items()}); o['cntry'] = np.asarray(cntry)[ok.values]; o['w'] = w[ok].values; o['round'] = rnd
    return o
PL = []
for k, f in FILES.items():
    p = f'{ESS}/{f}.parquet'; sc = pq.read_schema(p).names; mp = {i: (i if i in sc else i + 'a') for i in ALL}   # round 11 item names carry the suffix 'a'
    x = pd.read_parquet(p, columns=['cntry', 'pspwght'] + list(mp.values())).rename(columns={v: kk for kk, v in mp.items()})
    PL.append(scores(x, x.cntry.values, x.pspwght, k))
assert not ((PL[9].cntry == 'UA').any())
vh = pd.read_csv('data/values_harmonized_2013_2022_2024.csv', low_memory=False); u = vh[(vh.wave == 'R10') & (vh.common23 == True)].copy()
PL.append(scores(u, np.repeat('UA', len(u)), u.pspwght, 10))
PLD = pd.concat(PL, ignore_index=True)

def wmean(X, w):
    m = ~np.isnan(X); return (np.where(m, X, 0) * w[:, None]).sum(0) / (m * w[:, None]).sum(0)
keys, N, G = [], [], []
for (c, r), g in PLD.groupby(['cntry', 'round']):
    keys.append((c, r)); N.append(wmean(g[V].values, g.w.values)); G.append((g[V].values, g.w.values))
N = np.array(N)
P = N / N.sum(); r_, c_ = P.sum(1), P.sum(0); S = (P - np.outer(r_, c_)) / np.sqrt(np.outer(r_, c_)); U, s, Vt = np.linalg.svd(S, full_matrices=False)
Gam = (Vt.T / np.sqrt(c_)[:, None])[:, :2]; Gp = (Vt.T * s / np.sqrt(c_)[:, None])[:, :2]
sg = np.array([np.sign(Gp[V.index('v_hedonism'), 0]), np.sign(Gp[V.index('v_power'), 1])]); Gam, Gp = Gam * sg, Gp * sg
proj = lambda M: (M / M.sum(1, keepdims=True)) @ Gam
def boot_se(X, w, gen):
    n = len(w); ii = gen.integers(0, n, (NB, n)); Xb, wb = X[ii], w[ii]; m = ~np.isnan(Xb)
    return proj((np.where(m, Xb, 0) * wb[:, :, None]).sum(1) / (m * wb[:, :, None]).sum(1)).std(0)
F = proj(N); SE = np.array([boot_se(X, w, rng) for X, w in G])
CA = pd.DataFrame({'ca_x': F[:, 0], 'ca_y': F[:, 1], 'se_x': SE[:, 0], 'se_y': SE[:, 1], 'n': [len(w) for _, w in G]}, index=pd.MultiIndex.from_tuples(keys, names=['cntry', 'round'])).reset_index()
for j, v in enumerate(V): CA['raw_' + v] = N[:, j]
TH = pd.read_csv(f'{OUT}/value_map_all_rounds.csv')        # conventional difference-score axes of every country-round (value_map_coordinates.py)
CA = CA.merge(TH[['cntry', 'round', 'year_min', 'year_max']], on=['cntry', 'round'], how='left')
CA.to_csv(f'{OUT}/value_map_ca_all_rounds.csv', index=False)
pd.DataFrame(np.column_stack([Gp, Gam, c_]), index=V, columns=['x', 'y', 'std_x', 'std_y', 'mass']).to_csv(f'{OUT}/value_map_ca_value_positions.csv')
pd.DataFrame(N, columns=V).assign(cntry=[k[0] for k in keys], round=[k[1] for k in keys])[['cntry', 'round'] + V].to_csv(f'{OUT}/value_map_ca_means.csv', index=False)

# ---- Ukraine: the seven plotted points, and 2013 / 2024 recomputed on the 23 common oblasts (supplementary rows, same axes)
rng2 = np.random.default_rng(20261128)
w11 = pd.read_csv('data/ess_r11_ukraine_official_weights.csv'); idc = [c for c in w11.columns if c.startswith('idno')][0]
def supp(wave, wcol=None, wser=None):
    d = vh[(vh.wave == wave) & (vh.common23 == True)].copy(); w = d[wcol] if wcol else d.idno.map(wser)
    o = scores(d, np.repeat('UA', len(d)), w, 0); X, ww = o[V].values, o.w.values
    m = wmean(X, ww); f = proj(m[None, :])[0]; se = boot_se(X, ww, rng2); return dict(ca_x=f[0], ca_y=f[1], se_x=se[0], se_y=se[1], n=len(ww)), m
c6, m6 = supp('R6', 'pspwght'); c11, m11 = supp('R11', wser=w11.set_index(idc).dweight)
YEAR = {2: 2005, 3: 2006, 4: 2009, 5: 2011, 6: 2013, 10: 2022, 11: 2024}            # first fieldwork year of each Ukrainian round
ua = CA[CA.cntry == 'UA'].sort_values('round').copy(); ua['year'] = ua['round'].map(YEAR); assert ua.year.notna().all() and len(ua) == 7; ua['territory'] = np.where(ua['round'] == 10, '23 common oblasts (national file)', 'whole territory surveyed (integrated ESS file)')
UA = pd.concat([ua[['round', 'year', 'ca_x', 'ca_y', 'se_x', 'se_y', 'n', 'territory']].assign(plotted=True),
                pd.DataFrame([dict(round=6, year=2013, territory='23 common oblasts (analysis file)', plotted=False, **c6), dict(round=11, year=2024, territory='23 common oblasts (analysis file, official design weight)', plotted=False, **c11)])], ignore_index=True)
UA.to_csv(f'{OUT}/value_map_ca_ukraine.csv', index=False)

# ---- exact contribution of each value to each step: coordinate = profile @ Gam, so the step is the sum over values of (change in profile share) x (standard coordinate)
prof = lambda r: N[keys.index(('UA', r))] / N[keys.index(('UA', r))].sum()
rows = []
for a, b in [(2, 6), (6, 10), (10, 11), (2, 11)]:
    dp = prof(b) - prof(a)
    for j, v in enumerate(V): rows.append(dict(step=f'R{a}->R{b}', value=v, mean_from=N[keys.index(('UA', a)), j], mean_to=N[keys.index(('UA', b)), j], d_share=dp[j], to_x=dp[j] * Gam[j, 0], to_y=dp[j] * Gam[j, 1]))
CT = pd.DataFrame(rows); CT.to_csv(f'{OUT}/value_map_ca_contributions.csv', index=False)

# ---- numbers for the text
g = lambda r, c: float(ua.loc[ua['round'] == r, c].iloc[0])
NUM = {'inertia_share': [float(x) for x in (s ** 2 / (s ** 2).sum())[:3]], 'n_country_rounds': int(len(CA)), 'n_countries': int(CA.cntry.nunique()), 'n_boot': NB}
for a, b, lab in [(2, 6, '2005_2013'), (6, 10, '2013_2022'), (10, 11, '2022_2024'), (2, 11, '2005_2024')]:
    for c in 'xy':
        NUM[f'd{c}_{lab}'] = g(b, 'ca_' + c) - g(a, 'ca_' + c); NUM[f'd{c}_{lab}_se'] = float(np.hypot(g(a, 'se_' + c), g(b, 'se_' + c)))
    ct = CT[CT.step == f'R{a}->R{b}'].set_index('value')
    assert abs(ct.to_x.sum() - NUM[f'dx_{lab}']) < 1e-12 and abs(ct.to_y.sum() - NUM[f'dy_{lab}']) < 1e-12
    for c in 'xy':
        o = ct['to_' + c].sort_values(key=lambda z: -z * np.sign(NUM[f'd{c}_{lab}']))      # largest contributions in the direction of the step first
        NUM[f'top_{c}_{lab}'] = [[v, float(o[v]), float(ct.loc[v, 'mean_to'] - ct.loc[v, 'mean_from'])] for v in o.index[:4]]
for r, y in [(2, 2005), (6, 2013), (10, 2022), (11, 2024)]: NUM[f'x_{y}'], NUM[f'y_{y}'] = g(r, 'ca_x'), g(r, 'ca_y')
NUM['steps_y_before_2013_all_up'] = bool((np.diff([g(r, 'ca_y') for r in (2, 3, 4, 5, 6)]) > 0).all())
NUM['r6_whole_minus_common'] = [g(6, 'ca_x') - c6['ca_x'], g(6, 'ca_y') - c6['ca_y']]; NUM['r11_integrated_minus_common'] = [g(11, 'ca_x') - c11['ca_x'], g(11, 'ca_y') - c11['ca_y']]
NUM['n_ua'] = {int(r.year): int(r.n) for r in ua.itertuples()}; NUM['n_2013_common'] = int(c6['n'])
EU = CA[(CA['round'] == 11) & (CA.cntry != 'UA')]
NUM.update(n_other=int(len(EU)), n_left_of_ua_2024=int((EU.ca_x < g(11, 'ca_x')).sum()), n_below_ua_2024=int((EU.ca_y < g(11, 'ca_y')).sum()), n_left_of_ua_2013=int((EU.ca_x < g(6, 'ca_x')).sum()),
           left_of_ua_2024=sorted(EU.cntry[EU.ca_x < g(11, 'ca_x')]), range_x_other=[float(EU.ca_x.min()), float(EU.ca_x.max())], range_y_other=[float(EU.ca_y.min()), float(EU.ca_y.max())])
M = CA.merge(TH[['cntry', 'round', 'x', 'y']], on=['cntry', 'round']); NUM['n_matched_theoretical'] = int(len(M))
cc = lambda a, b: float(np.corrcoef(M[a], M[b])[0, 1])
NUM['corr'] = {'dim1_with_selftranscendence_minus_selfenhancement': cc('ca_x', 'y'), 'dim1_with_openness_minus_conservation': cc('ca_x', 'x'),
               'dim2_with_selftranscendence_minus_selfenhancement': cc('ca_y', 'y'), 'dim2_with_openness_minus_conservation': cc('ca_y', 'x')}
pos = pd.DataFrame(Gp, index=V, columns=['x', 'y'])
NUM['ends'] = {'left': list(pos.x.sort_values().index[:3]), 'right': list(pos.x.sort_values().index[::-1][:4]), 'bottom': list(pos.y.sort_values().index[:3]), 'top': list(pos.y.sort_values().index[::-1][:3])}
try:
    gh = pd.read_csv('data/github_value_map_coordinates.csv').merge(CA, on=['cntry', 'round'], suffixes=('_gh', ''))
    NUM['github_check'] = {'rows': int(len(gh)), 'max_abs_diff_coordinates': float(np.abs(gh[['ca_x', 'ca_y']].values - gh[['ca_x_gh', 'ca_y_gh']].values).max()),
                           'max_abs_diff_se': float(np.abs(gh[['se_x', 'se_y']].values - gh[['se_x_gh', 'se_y_gh']].values).max())}
except FileNotFoundError: NUM['github_check'] = None
json.dump(NUM, open(f'{OUT}/value_map_ca_numbers.json', 'w'), indent=1)
print(json.dumps(NUM, indent=None)[:3000])
