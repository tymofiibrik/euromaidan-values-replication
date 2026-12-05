# -*- coding: utf-8 -*-
"""Compares the independent R re-estimates (handoff*/...) with the Python results (<OUT>/*.csv) and writes
<OUT>/r_python_match.csv: one row per block with the number of quantities compared and the largest absolute difference.
Run after composition.R, displacement.R, political_panel.R, design_se.R, value_map_ukraine.R and sources_of_change.R.
Usage (from article_A_values/analysis): python code/r_python_compare.py"""
import sys, os, json, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import wscheme
O, H = wscheme.OUT, wscheme.HAND
rows = []
def add(block, a, b):
    a, b = np.asarray(a, float), np.asarray(b, float); m = ~(np.isnan(a) | np.isnan(b))
    rows.append(dict(block=block, n_compared=int(m.sum()), max_abs_diff=float(np.abs(a[m] - b[m]).max()) if m.any() else np.nan))
W = 'зважено'
# composition: KOB (weighted and unweighted), DFL and cohort (weighted)
k = pd.read_csv(O + '/decomp_kob.csv'); kr = pd.read_csv(H + '/kob_R.csv')
m = k.merge(kr, on=['transition', 'weighting', 'outcome'], suffixes=('', '_R'))
for c in ['total', 'E2', 'E3', 'C3', 'I3']: add(f'KOB {c} (3 transitions x 22 outcomes x weighted/unweighted)', m[c], m[c + '_R'])
d = pd.read_csv(O + '/decomp_dfl.csv'); d = d[d.weighting == W].merge(pd.read_csv(H + '/dfl_R.csv'), on=['transition', 'outcome'], suffixes=('', '_R'))
for c in ['total', 'composition']: add(f'DFL {c} (weighted)', d[c], d[c + '_R'])
c_ = pd.read_csv(O + '/decomp_cohort.csv'); c_ = c_[c_.weighting == W].merge(pd.read_csv(H + '/cohort_R.csv'), on=['transition', 'outcome'], suffixes=('', '_R'))
for c in ['total', 'intra', 'replacement']: add(f'Cohort decomposition {c} (weighted)', c_[c], c_[c + '_R'])
# displacement, territory, LIWS movers
ds = pd.read_csv(O + '/displaced_vs_stayers.csv').merge(pd.read_csv(H + '/r_displaced.csv'), on='var')
add('Displaced vs stayers: coefficient, demographics', ds.b_adj, ds.b_adj_R); add('Displaced vs stayers: coefficient, + region of origin', ds.b_adj_origin, ds.b_adj_origin_R)
t = pd.read_csv(O + '/territory_sensitivity.csv'); t = t[t.weighted == True].merge(pd.read_csv(H + '/r_territory.csv'), on=['var', 'sample'])
for c in ['m2013', 'm2022', 'm2024', 'd_1322', 'd_2224', 'd_1324']: add(f'Territory: {c} (all regions, common 23)', t[c], t[c + '_R'])
l = pd.read_csv(O + '/liws_moved_change.csv').merge(pd.read_csv(H + '/r_liws.csv'), on='var')
for c in ['b_moved_any', 'b_moved_internal', 'b_moved_abroad', 'b_moved_returned', 'b_expldh', 'b_expsfm', 'b_dwar']: add(f'LIWS change models: {c}', l[c], l[c + '_R'])
# period tests, regions, panel
R = json.load(open(H + '/r_results.json')); pt = pd.read_csv(O + '/period_test.csv'); pt = pt[pt.weighted == True].set_index('var')
ys = [k_[7:] for k_ in R if k_.startswith('period_')]
for a, b in [('d1', 'd1_raw'), ('d2', 'd2_raw'), ('diff', 'diff_raw'), ('diff_se', 'diff_se'), ('diff_p', 'diff_p')]:
    add(f'Period test: {b}', [pt.loc[y, b] for y in ys], [R['period_' + y][a] for y in ys])
rg = pd.read_csv(O + '/region_heterogeneity.csv'); rg = rg[(rg.weighted == True) & (rg['var'] == 'v_power') & (rg.period == '2013→2022')].set_index('region')
add('Regions: power 2013->2022 by macro-region', [rg.loc[r, 'delta_raw'] for r in R['region_power_d1']], list(R['region_power_d1'].values()))
# joint interaction tests: different small-sample conventions in statsmodels and fixest -> compare the verdicts, not the p-values
ri = pd.read_csv(H + '/r_region_interaction.csv'); rall = pd.read_csv(O + '/region_heterogeneity.csv'); rall = rall[rall.weighted == True]
pp = rall.groupby(['var', 'period']).p_interaction_period.first().reset_index().merge(ri, on=['var', 'period'])
pp['sig_python'] = pp.p_interaction_period < .05; pp['sig_R_F'] = pp.p_F_R < .05; pp['sig_R_chi2'] = pp.p_chi2_R < .05
pp.to_csv(O + '/region_interaction_python_vs_R.csv', index=False)
pv = pd.read_csv(O + '/panel_vs_aggregate.csv').set_index('var')
add('Panel: within-person change in trust in parliament (IPW) and ESS 2022->2024 change', [pv.loc['trstprl', 'panel_delta_ipw'], pv.loc['trstprl', 'ess_delta']], [R['panel_trstprl_within']['delta_ipw'], R['ess_trstprl_delta_2022_24']])
ph = pd.read_csv(O + '/panel_heterogeneity.csv'); ph = ph[(ph.outcome == 'inst_trust') & (ph.spec == 'FD')].set_index('term')
hr = R['het_inst_trust']
add('Panel heterogeneity (first differences, institutional trust): 6 coefficients',
    [ph.loc['z_w1_cons_open', 'beta'], ph.loc['z_w1_st_se', 'beta'], ph.loc['z_inst_trust_w1', 'beta'], ph.loc['C(macro)[T.Схід]', 'beta'], ph.loc['age10', 'beta'], ph.loc['moved_any', 'beta']],
    [hr['beta_cons_open'], hr['beta_st_se'], hr['beta_trust_w1'], hr['beta_east'], hr['beta_age10'], hr['beta_moved']])
# blocks added in the weights revision
for f, lab in [('r_python_match_design_se.csv', 'Design-based SE of the 2022->2024 shifts (34 outcomes)'), ('r_python_match_value_map.csv', 'Value map: Ukrainian coordinates (7 points, x and y)'),
               ('r_python_match_sources.csv', 'Sources of the 2013-2022 shift: point estimates'),
               ('r_python_match_shapley.csv', 'Sources: Shapley values of the four blocks'), ('r_python_match_robustness.csv', 'Robustness checks: FDR counts, joint Wald tests, raw scores, SE inflation, value-attachment correlations'),
               ('r_python_match_plain_shares.csv', 'Plain-language shares of respondents (answers, medians, rankings)')]:
    p = O + '/' + f
    if not os.path.exists(p): continue
    q = pd.read_csv(p)
    if 'abs_diff' in q: rows.append(dict(block=lab, n_compared=len(q), max_abs_diff=float(q.abs_diff.max())))
    elif 'max_abs_diff' in q: rows.append(dict(block=lab, n_compared=int(q.n_compared.max()) * len(q) if 'n_compared' in q else len(q), max_abs_diff=float(q.max_abs_diff.max())))
    else: rows.append(dict(block=lab, n_compared=2 * len(q), max_abs_diff=float(max(q.abs_dx.max(), q.abs_dy.max()))))
print(pp.groupby('period')[['sig_python', 'sig_R_F', 'sig_R_chi2']].sum().to_string())
M = pd.DataFrame(rows); M['match_1e-6'] = M.max_abs_diff < 1e-6
M.to_csv(O + '/r_python_match.csv', index=False)
print(M.to_string()); print('all blocks match to 1e-6:', bool(M['match_1e-6'].all()), '| overall max |diff|:', M.max_abs_diff.max())
