# -*- coding: utf-8 -*-
"""Checks added in answer to the simulated referee reports (November 2026). All on the common territory, official weights
unless WEIGHT_SCHEME says otherwise.
(a) Benjamini-Hochberg correction: the 14 value indicators x 3 transitions (42 tests), all 34 indicators x 3 (102), and the
    20 joint wave x region interaction tests (10 values x 2 periods).
(b) Joint (multivariate) Wald test of 'no change in any value' for each transition. Person-centred scores are linearly
    dependent, so nine of the ten values enter (stimulation is dropped; the test does not depend on which one is dropped
    when the dependence is exact). Covariance of the weighted mean vector by linearisation treating respondents as
    independent, and, for 2022->2024, design-based (strata and PSU).
(c) Raw, uncentred value scores and the respondent's mean rating over the 21 items (MRAT): standardised shifts.
(d) Round 6 has no design identifiers: by how much would the weight-only standard error of each 2013->2022 shift have to
    be inflated for the shift to lose significance at 5%, and how many shifts survive given inflation factors.
Writes <OUT>/robustness_fdr.csv, robustness_joint_tests.csv, robustness_raw_scores.csv, robustness_deff_sensitivity.csv and
robustness_checks.json. Usage (from article_A_values/analysis): python code/robustness_checks.py"""
import sys, os, json, numpy as np, pandas as pd
from scipy import stats
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import wscheme
O = wscheme.OUT
VALS = ['v_conformity','v_tradition','v_security','v_benevolence','v_universalism','v_selfdirection','v_stimulation','v_hedonism','v_achievement','v_power','ho_conservation','ho_openness','ho_selftransc','ho_selfenh']
V10 = VALS[:10]; TR = [('R6', 'R10', '2013_2022'), ('R10', 'R11', '2022_2024'), ('R6', 'R11', '2013_2024')]
def bh(p):
    p = np.asarray(p, float); n = len(p); o = np.argsort(p); q = np.empty(n); prev = 1.0
    for rank, i in zip(range(n, 0, -1), o[::-1]): prev = min(prev, p[i] * n / rank); q[i] = prev
    return q
D = pd.read_csv(O + '/table_descriptive_dynamics.csv').set_index('var'); S = {}
# (a) multiplicity
rows = [dict(var=v, transition=t, d=D.loc[v, 'd_' + t], p=D.loc[v, 'p_' + t]) for v in D.index for _, _, t in TR]
F = pd.DataFrame(rows); F['is_value'] = F['var'].isin(VALS)
F.loc[F.is_value, 'q_values_family'] = bh(F.loc[F.is_value, 'p']); F['q_all_family'] = bh(F.p)
F.to_csv(O + '/robustness_fdr.csv', index=False)
for _, _, t in TR:
    g = F[F.is_value & (F.transition == t)]
    S[f'values_sig_p_{t}'] = int((g.p < .05).sum()); S[f'values_sig_q_{t}'] = int((g.q_values_family < .05).sum())
    S[f'values_lost_after_fdr_{t}'] = sorted(g[(g.p < .05) & (g.q_values_family >= .05)]['var'])
    a = F[F.transition == t]; S[f'all_sig_p_{t}'] = int((a.p < .05).sum()); S[f'all_sig_q_{t}'] = int((a.q_all_family < .05).sum())
R = pd.read_csv(O + '/region_heterogeneity.csv'); R = R[(R.weighted == True) & R['var'].isin(V10)].groupby(['var', 'period']).p_interaction_period.first().reset_index()
R['q'] = bh(R.p_interaction_period)
for per, k in [('2013→2022', '2013_2022'), ('2022→2024', '2022_2024')]:
    g = R[R.period == per]; S[f'region_int_sig_p_{k}'] = int((g.p_interaction_period < .05).sum()); S[f'region_int_sig_q_{k}'] = int((g.q < .05).sum())
    S[f'region_int_sig_q_names_{k}'] = sorted(g[g.q < .05]['var'])
# data
h = wscheme.apply(pd.read_csv('data/values_harmonized_2013_2022_2024.csv', low_memory=False)); c23 = h.common23 == True
ITEMS = {'v_security': ['impsafe','ipstrgv'], 'v_conformity': ['ipfrule','ipbhprp'], 'v_tradition': ['ipmodst','imptrad'], 'v_benevolence': ['iphlppl','iplylfr'],
         'v_universalism': ['ipeqopt','ipudrst','impenv'], 'v_selfdirection': ['ipcrtiv','impfree'], 'v_stimulation': ['impdiff','ipadvnt'], 'v_hedonism': ['ipgdtim','impfun'],
         'v_achievement': ['ipshabt','ipsuces'], 'v_power': ['imprich','iprspot']}
ok = h.n_val_items >= 16
for v, it in ITEMS.items(): h['raw_' + v[2:]] = (7 - h[it]).mean(axis=1).where(ok)
# (b) joint Wald tests
J9 = [v for v in V10 if v != 'v_stimulation']
def mean_cov(g, cols, design=False):
    g = g.dropna(subset=cols + ['w_any']); w = g.w_any.values; Y = g[cols].values; mu = (w[:, None] * Y).sum(0) / w.sum(); n = len(g)
    Z = w[:, None] * (Y - mu) / w.sum()                       # linearised contributions
    if not design: return mu, Z.T @ Z * n / (n - 1), n
    t = pd.DataFrame(Z).assign(h=g.stratum.values, j=g.psu.values).groupby(['h', 'j']).sum()
    V = np.zeros((len(cols), len(cols))); grand = t.values.mean(0)
    for _, gg in t.groupby(level=0):
        nh = len(gg); A = gg.values - (gg.values.mean(0) if nh > 1 else grand); V += (nh / (nh - 1) if nh > 1 else 1.0) * A.T @ A
    return mu, V, n
jr = []
for a, b, t in TR:
    for design in ([False, True] if t == '2022_2024' else [False]):
        ma, Va, na = mean_cov(h[(h.wave == a) & c23], J9, design); mb, Vb, nb = mean_cov(h[(h.wave == b) & c23], J9, design)
        dlt = mb - ma; Wst = float(dlt @ np.linalg.solve(Va + Vb, dlt)); df = len(J9)
        jr.append(dict(transition=t, covariance='design-based' if design else 'independent respondents', wald=Wst, df=df, p=float(stats.chi2.sf(Wst, df)), n_a=na, n_b=nb))
JT = pd.DataFrame(jr); JT.to_csv(O + '/robustness_joint_tests.csv', index=False)
for r in jr: S[f"joint_{r['transition']}_{'design' if r['covariance'] == 'design-based' else 'indep'}"] = dict(wald=r['wald'], df=r['df'], p=r['p'])
# (c) raw scores and mean rating
def kish(y, w):
    m = y.notna() & w.notna(); y, w = y[m].values, w[m].values; n = len(y); mu = np.average(y, weights=w)
    sd = np.sqrt(np.average((y - mu) ** 2, weights=w) * n / (n - 1)); return mu, sd, sd / np.sqrt(w.sum() ** 2 / (w ** 2).sum())
rr = []
for v in ['raw_' + x[2:] for x in V10] + ['mrat']:
    st = {wv: kish(h.loc[(h.wave == wv) & c23, v].where(ok), h.loc[(h.wave == wv) & c23, 'w_any']) for wv in ('R6', 'R10', 'R11')}
    for a, b, t in TR:
        diff = st[b][0] - st[a][0]; sdp = np.sqrt((st[a][1] ** 2 + st[b][1] ** 2) / 2); z = diff / np.hypot(st[a][2], st[b][2])
        cen = D.loc['v_' + v[4:], 'd_' + t] if v != 'mrat' else np.nan
        rr.append(dict(var=v, transition=t, d_raw=diff / sdp, p_raw=float(2 * stats.norm.sf(abs(z))), d_centred=cen, p_centred=(D.loc['v_' + v[4:], 'p_' + t] if v != 'mrat' else np.nan)))
RS = pd.DataFrame(rr); RS.to_csv(O + '/robustness_raw_scores.csv', index=False)
for _, _, t in TR:
    g = RS[(RS.transition == t) & (RS['var'] != 'mrat')]
    S[f'raw_sig_{t}'] = int((g.p_raw < .05).sum()); S[f'raw_same_sign_as_centred_{t}'] = int((np.sign(g.d_raw) == np.sign(g.d_centred)).sum())
    S[f'raw_sig_and_centred_sig_same_sign_{t}'] = int(((g.p_raw < .05) & (g.p_centred < .05) & (np.sign(g.d_raw) == np.sign(g.d_centred))).sum()); S[f'centred_sig_{t}'] = int((g.p_centred < .05).sum())
    S[f'mrat_d_{t}'] = float(RS[(RS.transition == t) & (RS['var'] == 'mrat')].d_raw.iloc[0]); S[f'mrat_p_{t}'] = float(RS[(RS.transition == t) & (RS['var'] == 'mrat')].p_raw.iloc[0])
for v in ['power', 'achievement', 'universalism', 'selfdirection', 'security', 'hedonism', 'benevolence', 'conformity']:
    S[f'raw_d_{v}_2013_2022'] = float(RS[(RS['var'] == 'raw_' + v) & (RS.transition == '2013_2022')].d_raw.iloc[0])
# (d) how much clustering would be needed to undo the 2013->2022 verdicts
DS = pd.read_csv(O + '/design_se_shifts.csv').set_index('var'); fmax = float(DS.ratio_design_to_kish.max())
z = (D.m2022 - D.m2013) / np.hypot(D.se2013, D.se2022); crit = (z.abs() / stats.norm.ppf(.975)).rename('critical_se_inflation')
Q = pd.DataFrame({'z_weight_only': z, 'critical_se_inflation': crit, 'critical_design_effect': crit ** 2}); Q['is_value'] = Q.index.isin(VALS); Q.to_csv(O + '/robustness_deff_sensitivity.csv')
sig = Q[Q.is_value & (Q.critical_se_inflation > 1)]
S.update(deff_max_ratio_2022_2024=fmax, deff_n_sig_values=int(len(sig)), deff_min_critical_inflation=float(sig.critical_se_inflation.min()), deff_min_critical_var=sig.critical_se_inflation.idxmin(),
         deff_min_critical_design_effect=float(sig.critical_design_effect.min()),
         **{f'deff_sig_at_{str(f).replace(".", "_")}': int((Q[Q.is_value].critical_se_inflation > f).sum()) for f in (round(fmax, 2), 1.5, 2.0)})
S['deff_fmax_key'] = f'deff_sig_at_{str(round(fmax, 2)).replace(".", "_")}'
# (e) values and the one identity-related item available: attachment to Ukraine (0-10; asked in rounds 10 and 11 only)
def wcorr(x, y, w):
    m = x.notna() & y.notna() & w.notna(); x, y, w = x[m].values, y[m].values, w[m].values
    mx, my = np.average(x, weights=w), np.average(y, weights=w); c = np.average((x - mx) * (y - my), weights=w)
    return float(c / np.sqrt(np.average((x - mx) ** 2, weights=w) * np.average((y - my) ** 2, weights=w))), int(m.sum())
h['axis_y'] = h.ho_selftransc - h.ho_selfenh
for wv, yr in [('R10', 2022), ('R11', 2024)]:
    g = h[(h.wave == wv) & c23]
    for v in ['axis_y', 'v_power', 'v_universalism', 'v_security']:
        r_, n_ = wcorr(g[v], g.atchctr, g.w_any); S[f'corr_atch_{v}_{yr}'] = r_; S[f'corr_atch_n_{yr}'] = n_
json.dump(S, open(O + '/robustness_checks.json', 'w'), indent=1); print(json.dumps(S, indent=1))
