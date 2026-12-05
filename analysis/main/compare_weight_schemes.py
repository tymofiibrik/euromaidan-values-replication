# -*- coding: utf-8 -*-
"""Side-by-side comparison of every 2024-dependent estimate under the two weighting schemes of round 11:
official ESS design weights (main specification, output/) and the earlier home-made raking weights (sensitivity,
output_raking/). Also the asymmetry checks: round 10 with design weights (output_design10/) and all three rounds
with design weights (output_designall/), and design-based p-values for the 2022->2024 shifts.

One row per estimate: block, outcome, period/cell, official, raking, difference (official - raking, in SD units where
the estimate is standardised or can be standardised), the two p-values or CI verdicts, and `conclusion_changes`:
True when the two schemes disagree on significance at 0.05 (p-value or 95% CI excluding zero), or agree on
significance but disagree on sign. Rows without a test carry conclusion_changes = NA.
Writes output/weights_official_vs_raking.csv and output/weights_comparison_summary.json.
Usage (from article_A_values/analysis): python code/compare_weight_schemes.py"""
import json, numpy as np, pandas as pd
O, R, D10, DA = 'output/', 'output_raking/', 'output_design10/', 'output_designall/'
W = 'зважено'; rows = []
def verdict(po, pr, eo, er):
    if pd.isna(po) or pd.isna(pr): return np.nan
    so, sr = po < .05, pr < .05
    return bool(so != sr or (so and sr and np.sign(eo) != np.sign(er)))
def add(block, outcome, cell, unit, eo, er, po=np.nan, pr=np.nan, diff_sd=None, test='', **extra):
    rows.append(dict(block=block, outcome=outcome, cell=cell, unit=unit, official=eo, raking=er, difference=eo - er,
                     difference_sd=(eo - er) if diff_sd is None else diff_sd, p_official=po, p_raking=pr, test=test,
                     sig_official=(po < .05 if pd.notna(po) else np.nan), sig_raking=(pr < .05 if pd.notna(pr) else np.nan),
                     conclusion_changes=verdict(po, pr, eo, er), **extra))
def ci_p(lo, hi): return 0.01 if (lo > 0 or hi < 0) else 0.5   # pseudo p: only the 0.05 verdict of a 95% CI is used

# 1. descriptive shifts (Cohen's d), all 34 outcomes
T = {s: pd.read_csv(p + 'table_descriptive_dynamics.csv').set_index('var') for s, p in [('o', O), ('r', R), ('d10', D10), ('da', DA)]}
for per, lab in [('2022_2024', '2022->2024'), ('2013_2024', '2013->2024'), ('2013_2022', '2013->2022')]:
    for v in T['o'].index:
        o, r = T['o'].loc[v], T['r'].loc[v]
        add('1 Descriptive shift', v, lab, "Cohen's d", o['d_' + per], r['d_' + per], o['p_' + per], r['p_' + per], test='z, weight-only (Kish) SE', label=o['label'],
            p_official_design_based=(o['p_2022_2024_design'] if per == '2022_2024' else np.nan),
            d_round10_design_weight=T['d10'].loc[v, 'd_' + per], p_round10_design_weight=T['d10'].loc[v, 'p_' + per],
            d_all_rounds_design_weight=T['da'].loc[v, 'd_' + per], p_all_rounds_design_weight=T['da'].loc[v, 'p_' + per])
# 2. equality of the two period shifts
po, pr = [pd.read_csv(p + 'period_test.csv').query('weighted == True').set_index('var') for p in (O, R)]
for v in po.index:
    add('2 Period test (shift 1 = shift 2)', v, 'difference of shifts', 'raw scale points', po.loc[v, 'diff_raw'], pr.loc[v, 'diff_raw'], po.loc[v, 'diff_p'], pr.loc[v, 'diff_p'],
        diff_sd=po.loc[v, 'd1_d'] - po.loc[v, 'd2_d'] - (pr.loc[v, 'd1_d'] - pr.loc[v, 'd2_d']), test='Wald, HC1')
# 3-5. decompositions
ko, kr = [pd.read_csv(p + 'decomp_kob.csv').query('weighting == @W').set_index(['transition', 'outcome']) for p in (O, R)]
for (tr, v) in ko.index:
    if tr == '2013→2022': continue
    a, b = ko.loc[(tr, v)], kr.loc[(tr, v)]
    add('3 KOB compositional part', v, tr.replace('→', '->'), 'raw scale points', a.E2, b.E2, ci_p(a.E2_lo, a.E2_hi), ci_p(b.E2_lo, b.E2_hi), diff_sd=(a.E2 - b.E2) / a.sd_2013 if 'sd_2013' in a else np.nan, test='95% bootstrap CI excludes 0')
no, nr = [pd.read_csv(p + 'decomp_kob_noincome.csv').query('weighting == @W').set_index(['transition', 'outcome']) for p in (O, R)]
for (tr, v) in no.index:
    if tr == '2013→2022': continue
    a, b = no.loc[(tr, v)], nr.loc[(tr, v)]
    add('3b KOB compositional part, income excluded', v, tr.replace('→', '->'), 'raw scale points', a.E2, b.E2, ci_p(a.E2_lo, a.E2_hi), ci_p(b.E2_lo, b.E2_hi), diff_sd=np.nan, test='95% bootstrap CI excludes 0')
do, dr = [pd.read_csv(p + 'decomp_dfl.csv').query('weighting == @W').set_index(['transition', 'outcome']) for p in (O, R)]
for (tr, v) in do.index:
    if tr == '2013→2022': continue
    a, b = do.loc[(tr, v)], dr.loc[(tr, v)]
    add('4 DFL compositional part', v, tr.replace('→', '->'), 'raw scale points', a.composition, b.composition, ci_p(a.comp_lo, a.comp_hi), ci_p(b.comp_lo, b.comp_hi), diff_sd=(a.composition - b.composition) / a.sd_2013, test='95% bootstrap CI excludes 0')
co, cr = [pd.read_csv(p + 'decomp_cohort.csv').query('weighting == @W').set_index(['transition', 'outcome']) for p in (O, R)]
for (tr, v) in co.index:
    if tr == '2013→2022': continue
    add('5 Cohort decomposition: within-cohort change', v, tr.replace('→', '->'), 'raw scale points', co.loc[(tr, v), 'intra'], cr.loc[(tr, v), 'intra'], diff_sd=(co.loc[(tr, v), 'intra'] - cr.loc[(tr, v), 'intra']) / do.loc[(tr, v), 'sd_2013'])
    add('5 Cohort decomposition: replacement', v, tr.replace('→', '->'), 'raw scale points', co.loc[(tr, v), 'replacement'], cr.loc[(tr, v), 'replacement'], diff_sd=(co.loc[(tr, v), 'replacement'] - cr.loc[(tr, v), 'replacement']) / do.loc[(tr, v), 'sd_2013'])
try:
    lo_, lr_ = [pd.read_csv(p + 'decomp_kob_sensitivity_latent.csv').set_index(['transition', 'outcome']) for p in (O, R)]
    for (tr, v) in lo_.index:
        if tr == '2013→2022' or (tr, v) not in lr_.index: continue
        a, b = lo_.loc[(tr, v)], lr_.loc[(tr, v)]
        add('6 KOB on factor scores and raw scores', v, tr.replace('→', '->'), 'score units', a.E2, b.E2, ci_p(a.E2_lo, a.E2_hi), ci_p(b.E2_lo, b.E2_hi), diff_sd=a.E2_d - b.E2_d, test='95% bootstrap CI excludes 0')
except FileNotFoundError: pass
# 7-8. displacement
so, sr = [pd.read_csv(p + 'displaced_vs_stayers.csv').set_index('var') for p in (O, R)]
for v in so.index:
    add('7 Displaced vs stayers (2024), weighted raw difference', v, 'displaced - stayers', 'raw scale points', so.loc[v, 'diff_w'], sr.loc[v, 'diff_w'], diff_sd=(so.loc[v, 'diff_w'] - sr.loc[v, 'diff_w']) / so.loc[v, 'sd_all'])
    add('7 Displaced vs stayers (2024), OLS with controls + region of origin (unweighted in both)', v, 'beta (SD)', 'SD', so.loc[v, 'beta_adj_origin'], sr.loc[v, 'beta_adj_origin'], so.loc[v, 'p_adj_origin'], sr.loc[v, 'p_adj_origin'], test='t, HC3')
eo, er = [pd.read_csv(p + 'displacement_exclusion.csv').set_index('var') for p in (O, R)]
for v in eo.index:
    add('8 Excluding the displaced: change in d 2013->2024', v, 'd(all) - d(without displaced)', "Cohen's d", eo.loc[v, 'd_1324_all'] - eo.loc[v, 'd_1324_nodisp'], er.loc[v, 'd_1324_all'] - er.loc[v, 'd_1324_nodisp'])
# 9. territory
to, tr_ = [pd.read_csv(p + 'territory_sensitivity.csv').query('weighted == True').set_index(['var', 'sample']) for p in (O, R)]
for (v, s) in to.index:
    add('9 Territory: d 2013->2024 by delineation', v, s, "Cohen's d", to.loc[(v, s), 'd_1324'], tr_.loc[(v, s), 'd_1324'], to.loc[(v, s), 'p_1324'], tr_.loc[(v, s), 'p_1324'], test='z, weight-only SE')
ho, hr = [pd.read_csv(p + 'territory_composition_share.csv').set_index('var') for p in (O, R)]
for v in ho.index:
    add('9 Territory: share of the all-territory change due to Crimea/Donbas exit', v, 'share', 'share', ho.loc[v, 'share_composition'], hr.loc[v, 'share_composition'], diff_sd=np.nan)
# 10. regions
go, gr = [pd.read_csv(p + 'region_heterogeneity.csv').query('weighted == True').set_index(['var', 'period', 'region']) for p in (O, R)]
EN = {'Захід': 'West', 'Центр': 'Centre', 'Південь': 'South', 'Схід': 'East'}
for (v, per, rg) in go.index:
    if per == '2013→2022': continue
    a, b = go.loc[(v, per, rg)], gr.loc[(v, per, rg)]
    add('10 Regions: shift by macro-region', v, per.replace('→', '->') + ' ' + EN[rg], "Cohen's d", a.delta_d, b.delta_d, a.p, b.p, test='t, HC1')
    if rg == 'Захід': add('10 Regions: joint wave x region interaction', v, per.replace('→', '->'), 'p-value', a.p_interaction_period, b.p_interaction_period, a.p_interaction_period, b.p_interaction_period, diff_sd=np.nan, test='Wald, clustered by oblast')
# 11. panel vs cross-section
ao, ar = [pd.read_csv(p + 'panel_vs_aggregate.csv').set_index('var') for p in (O, R)]
for v in ao.index:
    add('11 ESS cross-section 2022->2024 next to the LIWS panel', v, 'ESS change', 'raw scale points', ao.loc[v, 'ess_delta'], ar.loc[v, 'ess_delta'], ao.loc[v, 'ess_p'], ar.loc[v, 'ess_p'], diff_sd=ao.loc[v, 'ess_d'] - ar.loc[v, 'ess_d'], test='z',
        class_official=ao.loc[v, 'interpretation'], class_raking=ar.loc[v, 'interpretation'])
# 12. values-politics link in 2024
vo, vr = [pd.read_csv(p + 'values_politics_link.csv').set_index(['attitude', 'value']) for p in (O, R)]
for (a_, v) in vo.index:
    add('12 Value-attitude slope in 2024', a_ + ' ~ ' + v, 'beta 2024', 'SD', vo.loc[(a_, v), 'beta_2024'], vr.loc[(a_, v), 'beta_2024'], vo.loc[(a_, v), 'p_2024'], vr.loc[(a_, v), 'p_2024'], test='t, clustered')
# 13-14. MDE and bounds
mo, mr = [pd.read_csv(p + 'mde.csv').query("period == '2022→2024'").set_index('var') for p in (O, R)]
for v in mo.index: add('13 Minimum detectable effect 2022->2024 (weighted)', v, 'MDE', "Cohen's d", mo.loc[v, 'mde_d_weighted'], mr.loc[v, 'mde_d_weighted'])
bo, br = [pd.read_csv(p + 'bounding_missing_population.csv').query("reference == '2013_c23'").set_index('var') for p in (O, R)]
for v in bo.index: add('14 Bound for the absent population: required gap at a 20% share', v, 'gap (SD)', 'SD', bo.loc[v, 'gap_sd_s20'], br.loc[v, 'gap_sd_s20'])
C = pd.DataFrame(rows)
for c in C.columns:
    if C[c].dtype == object and C[c].astype(str).str.contains('[А-Яа-яІіЇїЄє]').any():
        C[c] = C[c].replace({'реальна зміна, що зберігається': 'within-person change, persists in 2024', 'зміна в панелі, якої не видно в ESS 2024': 'panel change not visible in 2024',
                             'зміна протилежного знака': 'opposite sign'}, regex=False)
C.to_csv(O + 'weights_official_vs_raking.csv', index=False)
t = C[C.conclusion_changes.notna()]
VALS = [v for v in T['o'].index if v.startswith(('v_', 'ho_'))]
d1 = C[C.block == '1 Descriptive shift']
S = dict(n_estimate_pairs=int(len(C)), n_with_test=int(len(t)), n_conclusion_changes=int(t.conclusion_changes.astype(bool).sum()),
         by_block={b: [int(g.conclusion_changes.astype(bool).sum()), int(len(g))] for b, g in t.groupby('block')},
         max_abs_diff_d_2022_2024=float(d1[d1.cell == '2022->2024'].difference.abs().max()), max_abs_diff_d_2022_2024_outcome=d1.loc[d1[d1.cell == '2022->2024'].difference.abs().idxmax(), 'outcome'],
         max_abs_diff_d_2013_2024=float(d1[d1.cell == '2013->2024'].difference.abs().max()), max_abs_diff_d_2013_2024_outcome=d1.loc[d1[d1.cell == '2013->2024'].difference.abs().idxmax(), 'outcome'],
         max_abs_diff_sd_all_blocks=float(C[C.unit.isin(["Cohen's d", 'SD'])].difference_sd.abs().max()),
         flips_descriptive=[f"{r.outcome} {r.cell}" for r in d1[d1.conclusion_changes == True].itertuples()],
         nsig_values_2022_2024=dict(official=int((d1[(d1.cell == '2022->2024') & d1.outcome.isin(VALS)].p_official < .05).sum()), raking=int((d1[(d1.cell == '2022->2024') & d1.outcome.isin(VALS)].p_raking < .05).sum()),
                                    official_design_based=int((d1[(d1.cell == '2022->2024') & d1.outcome.isin(VALS)].p_official_design_based < .05).sum()),
                                    round10_design_weight=int((d1[(d1.cell == '2022->2024') & d1.outcome.isin(VALS)].p_round10_design_weight < .05).sum())),
         nsig_values_2013_2022=dict(official=int((d1[(d1.cell == '2013->2022') & d1.outcome.isin(VALS)].p_official < .05).sum()), all_rounds_design_weight=int((d1[(d1.cell == '2013->2022') & d1.outcome.isin(VALS)].p_all_rounds_design_weight < .05).sum())),
         max_abs_diff_d_official_vs_round10_design=float((d1[d1.cell == '2022->2024'].official - d1[d1.cell == '2022->2024'].d_round10_design_weight).abs().max()),
         max_abs_diff_d_official_vs_all_design_2013_2022=float((d1[d1.cell == '2013->2022'].official - d1[d1.cell == '2013->2022'].d_all_rounds_design_weight).abs().max()),
         flips_round10_design_2022_2024=[r.outcome for r in d1[d1.cell == '2022->2024'].itertuples() if (r.p_official < .05) != (r.p_round10_design_weight < .05)],
         flips_all_design_2013_2022=[r.outcome for r in d1[d1.cell == '2013->2022'].itertuples() if (r.p_official < .05) != (r.p_all_rounds_design_weight < .05)],
         flips_all_design_2013_2024=[r.outcome for r in d1[d1.cell == '2013->2024'].itertuples() if (r.p_official < .05) != (r.p_all_rounds_design_weight < .05)])
json.dump(S, open(O + 'weights_comparison_summary.json', 'w'), indent=1)
print(json.dumps(S, indent=1))
