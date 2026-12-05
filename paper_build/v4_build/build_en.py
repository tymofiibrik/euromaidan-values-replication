# Build the English manuscript (DOCX + Markdown + LaTeX + bib + Overleaf folder) from the text blocks and the result tables.
# Every number in the text is interpolated from ../analysis/output*/ through build/numbers_en.py; nothing is typed by hand.
# Run from article_A_values/paper_en:  python build/build_en.py
import re, os, json, shutil, sys, pandas as pd, numpy as np
from docx import Document
from docx.shared import Pt, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.oxml.ns import qn
exec(open('build/numbers_en.py', encoding='utf-8').read())
class NS:
    def __init__(s, d): s.__dict__.update(d)
n = NS(N)
exec(open('build/bib_en.py', encoding='utf-8').read())
exec(open('build/paper_blocks_1.py', encoding='utf-8').read()); exec(open('build/paper_blocks_2.py', encoding='utf-8').read()); exec(open('build/paper_blocks_appendix.py', encoding='utf-8').read())
OUT = '.'; STEM = 'paper_values_euromaidan_en_v4'; DATE = "29 November 2026 (working version 4, revised after the author's edit notes on version 3)"
for d_ in ('paper/tables', 'paper/figures', 'overleaf/tables', 'overleaf/figures'): os.makedirs(d_, exist_ok=True)
json.dump(N, open('numbers_en.json', 'w'), ensure_ascii=False, indent=1)
EN = {'v_conformity':'Conformity','v_tradition':'Tradition','v_security':'Security','v_benevolence':'Benevolence','v_universalism':'Universalism','v_selfdirection':'Self-direction','v_stimulation':'Stimulation','v_hedonism':'Hedonism','v_achievement':'Achievement','v_power':'Power','ho_conservation':'Conservation','ho_openness':'Openness to change','ho_selftransc':'Self-transcendence','ho_selfenh':'Self-enhancement','euftf':'Support for further EU unification','trstep':'Trust: European Parliament','trstun':'Trust: United Nations','trstprl':'Trust: parliament','trstplt':'Trust: politicians','trstprt':'Trust: parties','trstlgl':'Trust: legal system','trstplc':'Trust: police','ppltrst':'Interpersonal trust','pplfair':'People are fair','pplhlp':'People are helpful','stfdem':'Satisfaction: democracy','stfgov':'Satisfaction: government','stfeco':'Satisfaction: economy','stflife':'Life satisfaction','happy':'Happiness','lrscale':'Left–right self-placement','rlgdgr':'Religiosity','gincdif':'Govt should reduce inequality (1–5)','freehms':'Gays/lesbians free to live (1–5)','imwbcnt':'Immigrants make country better','pray':'Prayer (1–7)','rlgatnd':'Attendance (1–7)','atchctr':'Attachment to Ukraine'}
def star(p): return '***' if p < .001 else '**' if p < .01 else '*' if p < .05 else ''
def f3(x): return f"{x:.3f}".replace('-', '−')
def f2(x): return f"{x:.2f}".replace('-', '−')
ATT = ['euftf','trstep','trstun','trstprl','trstplt','trstlgl','trstplc','ppltrst','stfdem','stfgov','stfeco','stflife','happy','rlgdgr','gincdif','freehms','imwbcnt']
# ---------------- Appendix tables: (key, header, rows, caption, note) ----------------
TABLES = []
rows = [[EN[v], f3(D.loc[v,'m2013']), f3(D.loc[v,'m2022']), f3(D.loc[v,'m2024']), f2(D.loc[v,'d_2013_2022'])+star(D.loc[v,'p_2013_2022']), f2(D.loc[v,'d_2022_2024'])+star(D.loc[v,'p_2022_2024']), f2(D.loc[v,'d_2013_2024'])+star(D.loc[v,'p_2013_2024'])] for v in VALS]
TABLES.append(('A1', ['Indicator','2013','Jan 2022','2024','d 2013→22','d 2022→24','d 2013→24'], rows, f"Table A1. Weighted means and standardised changes, common territory of 23 regions (person-centred scores; n = {N['n13']}, {N['n22']}, {N['n24']})", "Weights: ESS post-stratification weights in 2013 and 2022, official ESS design weights in 2024. Cohen's d on the pooled SD; * p < 0.05, ** p < 0.01, *** p < 0.001 (weight-only standard errors, no multiplicity correction; design-based errors for 2022→24 are in Table A10). Source: table_descriptive_dynamics.csv."))
rows = [[EN[v], f2(ptw.loc[v,'d1_d'])+star(ptw.loc[v,'d1_p']), f2(ptw.loc[v,'d2_d'])+star(ptw.loc[v,'d2_p']), f3(ptw.loc[v,'diff_raw']), f"{ptw.loc[v,'diff_p']:.3f}"] for v in VALS]
TABLES.append(('A2', ['Indicator','d 2013→22','d 2022→24','Difference of shifts (raw)','p'], rows, "Table A2. Test of equality of the two period shifts (weighted; robust SE)", "H0: shift 2013→Jan 2022 equals shift Jan 2022→2024. Columns 2 and 3 are standardised shifts (Cohen's d); column 4 is the difference of the two shifts in person-centred scale points, and the p-value refers to it. Source: period_test.csv."))
m2 = MDE[MDE.period=='2022→2024']; m2 = m2[m2['var'].isin(VALS)]
rows = [[EN[r['var']], int(r.n1), int(r.n2), f"{r.neff1:.0f}", f"{r.neff2:.0f}", f3(r.mde_d_unweighted), f3(r.mde_d_weighted), f3(D.loc[r['var'], 'd_2022_2024'])] for _, r in m2.iterrows()]
TABLES.append(('A3', ['Indicator','n Jan 2022','n 2024','Effective n 2022','Effective n 2024','MDE d (unweighted)','MDE d (weighted)','Observed d'], rows, "Table A3. Minimum detectable effect for the transition January 2022→2024 (α = 0.05, power 0.80)", "Effective n by Kish. Observed d as in Table A1 (three decimals). Sources: mde.csv, table_descriptive_dynamics.csv."))
rows = []
for v in VALS:
    r = kw.loc[('2013→2022',v)]; c = cw.loc[('2013→2022',v)]
    rows.append([EN[v], f3(r.total), f"{f3(r.E2)} [{f3(r.E2_lo)}; {f3(r.E2_hi)}]", (f"{100*r.share_E2:.0f}%" if abs(r.total) > 0.05 else '—'), f3(c.intra), f3(c.replacement)])
TABLES.append(('A4', ['Indicator','Change 2013→22','Compositional part (KOB) [95% CI]','Share','Within-cohort','Cohort replacement'], rows, "Table A4. Decomposition of the 2013→January 2022 change: observed composition (Kitagawa–Oaxaca–Blinder, two-fold pooled, weighted) and Firebaugh cohort decomposition (weighted)", "Raw person-centred scores. Covariates of the composition part: age group, sex, education, household income decile (with a category for missing income), settlement type, macro-region, employment and marital status; the version without income is in decomp_kob_noincome.csv. Share not shown when the total change is below 0.05. Bootstrap, 1 000 replications, ignoring the sample design. Sources: decomp_kob.csv, decomp_cohort.csv."))
rows = []
for v in VALS:
    r = dw.loc[('2013→2022',v)]; rows.append([EN[v], f3(r.total), f"{f3(r.composition)} [{f3(r.comp_lo)}; {f3(r.comp_hi)}]", (f"{100*r.share_comp:.0f}%" if abs(r.total) > 0.05 else '—')])
TABLES.append(('A4b', ['Indicator','Change 2013→22','Composition (DFL) [95% CI]','Share'], rows, "Table A4b. DiNardo–Fortin–Lemieux reweighting, 2013→January 2022 (weighted)", "Logit of wave membership on the same covariates as Table A4, income decile included; 500 bootstrap replications. Source: decomp_dfl.csv."))
rows = []
for v in VALS:
    t = tsw[tsw['var']==v].set_index('sample'); rows.append([EN[v], f2(t.loc['all','d_1324']), f2(t.loc['common23','d_1324']), f2(t.loc['no_zap_kher','d_1324']), f2(t.loc['west_center','d_1324']), (f"{100*TC.loc[v,'share_composition']:.0f}%" if abs(TC.loc[v,'d_1324_all']) > 0.05 else '—')])
TABLES.append(('A5', ['Indicator','All regions','Common 23','Without Zaporizhzhia & Kherson','West & Centre','Share due to Crimea/Donbas exit'], rows, "Table A5. Change 2013→2024 (weighted Cohen's d) under four delineations of territory, and the share of the all-territory change produced by Crimea and Donbas leaving the sample", "Share not shown when the total change is below 0.05 SD; a share above 100% means that the change on the common territory has the opposite sign. Sources: territory_sensitivity.csv, territory_composition_share.csv."))
rows = []
for v in VALS:
    if v in DS.index:
        r = DS.loc[v]; rows.append([EN[v], int(r.n_displaced), f2(r.mean_displaced_w), f2(r.mean_stayers_w), f2(r.d_raw)+star(r.p_raw), f2(r.beta_adj_origin)+star(r.p_adj_origin)])
TABLES.append(('A6', ['Indicator','n displaced','Mean, displaced (w)','Mean, stayers (w)','d (raw)','β (SD), demographics + region of origin'], rows, "Table A6. Displaced versus non-displaced respondents, ESS Round 11 (2024)", "OLS with HC3 standard errors; controls: age, age², sex, education, settlement type, employment, macro-region of origin. Weighted means use the official design weights. * p < 0.05, ** p < 0.01, *** p < 0.001. Source: displaced_vs_stayers.csv."))
rows = []
for v in V10:
    cells = [EN[v]]
    for per in ['2013→2022','2022→2024']:
        for rg in ['Захід','Центр','Південь','Схід']:
            q = rw[(rw['var']==v)&(rw.period==per)&(rw.region==rg)].iloc[0]; cells.append(f2(q.delta_d)+star(q.p))
    cells.append(f"{rw[(rw['var']==v)&(rw.period=='2013→2022')].p_interaction_period.iloc[0]:.3f}"); cells.append(f"{rw[(rw['var']==v)&(rw.period=='2022→2024')].p_interaction_period.iloc[0]:.3f}")
    rows.append(cells)
TABLES.append(('A7', ['Value','W 13→22','C 13→22','S 13→22','E 13→22','W 22→24','C 22→24','S 22→24','E 22→24','p int. 13→22','p int. 22→24'], rows, "Table A7. Change in values by macro-region (weighted Cohen's d) and joint tests of the wave × region interaction", "W = West, C = Centre, S = South, E = East. Stars from HC1 standard errors; interaction p-values from oblast-clustered standard errors (chi-square reference; with an F reference on 22 degrees of freedom the same interactions are significant, see region_interaction_python_vs_R.csv). Displaced respondents in 2024 assigned to region of origin. Source: region_heterogeneity.csv."))
BR = {'n (common 23 regions)':'n', 'age, unweighted':'age', 'age, weighted':'age', 'Kish effective n':'n'}
rows = [[i.replace('n (common 23 regions)', 'n (common 23 regions)').capitalize() if not i.startswith('n (') else i] + [(f"{BAL.loc[i,c]:.0f}" if BR.get(i) == 'n' else f"{BAL.loc[i,c]:.1f}" if BR.get(i) == 'age' else f"{100*BAL.loc[i,c]:.0f}%") for c in ['R6','R10','R11']] + [(f"{BALr.loc[i,'R11']:.0f}" if BR.get(i) == 'n' else f"{BALr.loc[i,'R11']:.1f}" if BR.get(i) == 'age' else f"{100*BALr.loc[i,'R11']:.0f}%")] for i in BAL.index]
TABLES.append(('A8', ['Characteristic','2013 (R6)','Jan 2022 (R10)','2024 (R11), official weights','2024 (R11), raking weights'], rows, "Table A8. Sample composition, common territory", "Weighted figures use ESS post-stratification weights (2013, 2022) and, for 2024, the official ESS design weights or the raking weights to the 2022 sex-by-age-by-macro-region structure. Source: table_sample_balance.csv (output/ and output_raking/)."))
rows = [[m, f"{INV.loc[m,'chisq']:.1f}", int(INV.loc[m,'df']), f"{INV.loc[m,'cfi']:.3f}", f"{INV.loc[m,'rmsea']:.3f}", f"{INV.loc[m,'srmr']:.3f}", ('—' if pd.isna(INV.loc[m,'dCFI']) else f3(INV.loc[m,'dCFI']))] for m in INV.index]
rows.append(['partial scalar (robust)', '—', '—', f"{INVP.loc['partial_scalar','cfi.robust']:.3f}", f"{INVP.loc['partial_scalar','rmsea.robust']:.3f}", f"{INVP.loc['partial_scalar','srmr']:.3f}", N['cfi_partial']])
TABLES.append(('A9', ['Model','χ²','df','CFI','RMSEA','SRMR','ΔCFI'], rows, "Table A9. Measurement invariance of the four higher-order dimensions across the three rounds (MGCFA, MLR, unweighted)", "Scaled chi-square; robust CFI and RMSEA. The table comes from a rerun on the common territory with the rebuilt input file (build_inv_items.py); the first version of this article reported scaled fit measures from a run whose input could not be recovered, with the same verdicts. Partial scalar model frees the intercepts of 'being successful' (ipsuces) and 'strong government' (ipstrgv); its ΔCFI is relative to the metric model on robust CFI. Sampling weights do not enter these models; a refit with the official weights (invariance_weighted_fit.csv) changes the fit measures in the third decimal, and lavaan then reports a non-positive-definite latent covariance matrix in the 2013 group. Sources: invariance_fit.csv, invariance_partial_fit.csv."))
rows = [[EN[v], f2(DSE.loc[v,'d']), f3(DSE.loc[v,'se_d_kish']), f3(DSE.loc[v,'se_d_hc1']), f3(DSE.loc[v,'se_d_design']), f"{DSE.loc[v,'p_kish']:.3f}", f"{DSE.loc[v,'p_design']:.3f}", f2(DSE.loc[v,'deff_2022']), f2(DSE.loc[v,'deff_2024'])] for v in VALS]
TABLES.append(('A10', ['Indicator','d 2022→24','SE, weight-only','SE, HC1','SE, design-based','p, weight-only','p, design-based','Design effect 2022','Design effect 2024'], rows, "Table A10. Standard errors of the standardised 2022→2024 shifts under three treatments of the sample design (official weights)", f"Weight-only: weighted SD divided by the square root of Kish's effective n (used in Tables A1–A8). HC1: heteroskedasticity-robust WLS. Design-based: Taylor linearisation with {N['w_strata10']} strata and {N['w_psu10']} primary sampling units in Round 10 and {N['w_strata11']} and {N['w_psu11']} in Round 11, single-unit strata centred at the grand mean; computed by hand in Python and R (the survey package was not available). Design effect: design-based variance of the mean over the simple-random-sampling variance. Source: design_se_shifts.csv."))
def yn(a, b): return 'yes' if (a < .05) != (b < .05) else 'no'
rows = [[EN[v], f2(D.loc[v,'d_2022_2024'])+star(D.loc[v,'p_2022_2024']), f2(Dr.loc[v,'d_2022_2024'])+star(Dr.loc[v,'p_2022_2024']), f2(D.loc[v,'d_2022_2024']-Dr.loc[v,'d_2022_2024']), yn(D.loc[v,'p_2022_2024'], Dr.loc[v,'p_2022_2024']),
         f2(D.loc[v,'d_2013_2024'])+star(D.loc[v,'p_2013_2024']), f2(Dr.loc[v,'d_2013_2024'])+star(Dr.loc[v,'p_2013_2024']), f2(D.loc[v,'d_2013_2024']-Dr.loc[v,'d_2013_2024']), yn(D.loc[v,'p_2013_2024'], Dr.loc[v,'p_2013_2024'])] for v in VALS]
TABLES.append(('A11', ['Indicator','22→24 official','22→24 raking','Diff.','Verdict changes','13→24 official','13→24 raking','Diff.','Verdict changes'], rows, "Table A11. Standardised shifts ending in 2024 under the official ESS design weights (main specification) and under the raking weights (sensitivity), the 14 value indicators", "Cohen's d; * p < 0.05, ** p < 0.01, *** p < 0.001 (weight-only standard errors). 'Verdict changes': significance at the 5% level differs between the two schemes. The same comparison for every other estimate that involves 2024 is in the replication file weights_official_vs_raking.csv."))
rows = [[EN[v], f2(D.loc[v,'d_2013_2022'])+star(D.loc[v,'p_2013_2022']), f2(DAL.loc[v,'d_2013_2022'])+star(DAL.loc[v,'p_2013_2022']), f2(D.loc[v,'d_2022_2024'])+star(D.loc[v,'p_2022_2024']), f2(D10.loc[v,'d_2022_2024'])+star(D10.loc[v,'p_2022_2024']), f2(DAL.loc[v,'d_2013_2024'])+star(DAL.loc[v,'p_2013_2024'])] for v in VALS]
TABLES.append(('A12', ['Indicator','13→22 main','13→22 design weights in all rounds','22→24 main','22→24 design weight in Round 10','13→24 design weights in all rounds'], rows, "Table A12. The asymmetry of weights: shifts with post-stratification weights in Rounds 6 and 10 (main specification) and with design weights instead", "Main specification: post-stratification weights in Rounds 6 and 10, official design weights in Round 11. Cohen's d; stars as in Table A11. Sources: table_descriptive_dynamics.csv in output/, output_design10/ and output_designall/."))
SCL = [('total_observed','Observed change, all territory surveyed'),('territory','Loss of Crimea and Donbas from the sample'),('change_common','Change on the common territory'),('block_A','A: demography and place'),('block_B','B: occupation and work'),('block_C','C: language and religion'),('block_D','D: vote in the last national election'),('within_after_AB','Change within groups alike on A and B'),('within_after_ABCD','Change within groups alike on A–D'),('within_cohort','Within cohorts born 1930–1994'),('replacement','Cohort replacement (remainder)')]
def sccell(o, c):
    r = SC.loc[('2013→2022', o, c)]; return f"{f2(r.est)} [{f2(r.lo)}; {f2(r.hi)}]" if np.isfinite(r.lo) else f2(r.est)
rows = [[lab] + [sccell(o, c) for o in ['y','x','v_power','v_universalism']] for c, lab in SCL]
def shcell(o, c):
    r = SH.loc[('2013→2022', o, c)]; return f"{f2(r.est)} [{f2(r.lo)}; {f2(r.hi)}]" if np.isfinite(r.lo) else f2(r.est)
rows += [[lab] + [shcell(o, c) for o in ['y','x','v_power','v_universalism']] for c, lab in [('shapley_A','Shapley value, block A'),('shapley_B','Shapley value, block B'),('shapley_C','Shapley value, block C'),('shapley_D','Shapley value, block D'),('within_groups_all_blocks','Within groups alike on A–D (Shapley version)')]]
TABLES.append(('A13', ['Component','Self-transcendence − self-enhancement','Openness − conservation','Power','Universalism'], rows, "Table A13. What the 2013→January 2022 change is made of: reweighting decomposition (scale points; 95% bootstrap intervals)", f"Rows 4–9: blocks enter cumulatively in the order A to D, and the contributions depend on that order; the Shapley rows average each block's contribution over all 24 orders. Blocks C and D changed together with values and are not causes. Household income is not among the covariates. {N['sc_nboot']} bootstrap replications ({N['sh_nboot']} for the Shapley rows), sample design ignored. The official 2024 weights are not involved (the comparison ends in January 2022). Sources: sources_of_change.csv, sources_shapley.csv."))
APPFIG = "Figure A1. Difference between displaced and non-displaced respondents in 2024, in standard deviations of each indicator (OLS with controls for demographics and macro-region of origin; HC3 standard errors; filled large markers p < 0.05). Source: displaced_vs_stayers.csv."
APPFIG2 = f"Figure A2. Reweighting decomposition of the change on the two value axes, 2013→January 2022 (a, c) and January 2022→2024 (b, d). Dark bar: observed change between the earlier sample on all territory surveyed and the later sample. Grey: contributions of who is in the sample (territory leaving the sample, which for 2022→2024 means the government-controlled parts of Donetsk and Luhansk oblasts surveyed in January 2022; demography and place; occupation and work; exclusion of the internally displaced). Beige: language, religion and vote, which changed together with values and are not causes. Red: change within groups alike on all four blocks. Horizontal lines are 95 per cent percentile intervals from {N['sc_nboot']} bootstrap replications (sample design ignored). Source: sources_of_change.csv."
# Appendix D tables: data sources and weights (weights_sources_audit.py)
_ws = pd.read_csv('../analysis/output/weights_sources.csv'); _wp = pd.read_csv('../analysis/output/weights_properties.csv'); _wc = pd.read_csv('../analysis/output/weights_crossfile.csv')
_wl = {'dweight, pspwght, pweight': 'design, post-stratification', 'dweight, pspwght, pweight, anweight': 'design, post-stratification', 'none': 'none'}
rows = [[f"{r.round} ({r.year})", r.file, 'not recorded' if r.edition_in_file == 'not in file' else f"{r.edition_in_file}; {r.production_date_in_file}", r.origin, f"{int(r.n):,}".replace(',', ' '), _wl[r.weights_in_file] + (' (identical)' if str(r.round) == '11' and r.weights_in_file != 'none' else ''), r.used_in_article] for r in _ws.itertuples()]
TABLES.append(('A14', ['Round (year)', 'File', 'Edition; production date (as recorded in the file)', 'Origin', 'n (Ukraine)', 'Weights in the file', 'Role in the article'], rows, "Table A14. Data files behind the three rounds", "Edition and production date are the values of the ESS variables `edition` and `proddate` inside each file. 'Download not recorded': the file was already on the author's computer and the operating system kept no record of its source; its ESS origin is inferred from those internal variables. The file `ESS10UAe3_0.sav` still carries the internal edition label 1.0 that the national team assigned in October 2025. Source: weights_sources.csv."))
rows = [[r['round'], {'dweight': 'design', 'pspwght': 'post-stratification'}[r.weight], f2(r['min']).lstrip('+'), f2(r['max']).lstrip('+'), f"{r.kish_n:,.0f}".replace(',', ' '), f2(r.deff).lstrip('+'), f"{r.women_unweighted:.1f}", f"{r.women_weighted:.1f}", f"{r.age_unweighted:.1f}", f"{r.age_weighted:.1f}"] for _, r in _wp.iterrows()]
TABLES.append(('A15', ['Round (year)', 'Weight', 'Min', 'Max', 'Effective n', 'Design effect', 'Women %, unweighted', 'Women %, weighted', 'Mean age, unweighted', 'Mean age, weighted'], rows, "Table A15. The weights released with each round and what they do to the sample (all respondents of each round)", "Effective n and design effect from weighting by Kish's approximation. In Round 11 the post-stratification weight of the release equals the design weight. Figures refer to the whole sample of each round, not to the 23 common oblasts. Source: weights_properties.csv."))
rows = [[r.check, f"{int(r.matched):,}".replace(',', ' '), f"{int(r.differ):,}".replace(',', ' '), ('' if pd.isna(r.max_abs_diff) else f"{r.max_abs_diff:.3f}")] for r in _wc.itertuples()]
TABLES.append(('A16', ['Check', 'Respondents matched', 'Respondents that differ', 'Largest absolute difference'], rows, "Table A16. Checks on the files and weights", "Weights in the analysis file are stored with mean 1 within round and are rescaled before comparison. For the value items the third column counts differing answers among all respondents and 21 items. Source: weights_crossfile.csv."))
# ---------------- Tables of the main text (working version 3): ratings on the 1-6 scale; analysis/output/main_text/*.csv ----------------
MLAB = {**{v: EN['v_' + v] for v in MV}, **{g_: EN['ho_' + g_] for g_ in MG}}
MAINTAB = {}
rows = [[MLAB[v]] + [f2(mt1.loc[v, f'mean_{y_}']) for y_ in (2005, 2006, 2009, 2011, 2013)] + [sgn(mt1.loc[v, 'diff_2005_2013']) + star(mt1.loc[v, 'p']), pp(mt1.loc[v, 'pct_2005_2013'])] for v in MV]
MAINTAB['T1'] = (['Value', '2005', '2006', '2009', '2011', '2013', 'Change 2005→2013, points', 'Change, per cent'], rows, "Table 1. Mean ratings of the ten values in Ukraine, 2005–2013 (all territory surveyed in each round)",
                 f"Mean ratings on the scale from 1 (not like me at all) to 6 (very much like me), weighted with the ESS post-stratification weight; respondents with at least 16 valid items (n = {N['mt_n05']} in 2005 and {N['mt_n13all']} in 2013). Per cent: change relative to 2005. * p < 0.05, ** p < 0.01, *** p < 0.001 (weight-only standard errors). Source: table1_2005_2013.csv.")
rows = [[MLAB[i], f2(mt2.loc[i, 'mean_2013']), f2(mt2.loc[i, 'mean_2022']), f2(mt2.loc[i, 'mean_2024']), sgn(mt2.loc[i, 'diff_1322']) + star(mt2.loc[i, 'p_1322']), pp(mt2.loc[i, 'pct_1322']), sgn(mt2.loc[i, 'diff_2224']) + star(mt2.loc[i, 'p_2224']), pp(mt2.loc[i, 'pct_2224']),
         sgn(mt2.loc[i, 'centred_diff_1322']) + star(mt2.loc[i, 'centred_p_1322']), sgn(mt2.loc[i, 'centred_diff_2224']) + star(mt2.loc[i, 'centred_p_2224'])] for i in MV + MG]
MAINTAB['T2'] = (['Indicator', '2013', 'Jan 2022', '2024', 'Change 2013→22, points', 'Per cent', 'Change 2022→24, points', 'Per cent', 'Change in priority 2013→22', 'Change in priority 2022→24'], rows,
                 "Table 2. Mean ratings of the ten values and the four value groups in July–August 2013, January–February 2022 and May–July 2024, and their change (23 oblasts surveyed in all three rounds)",
                 f"Mean ratings on the scale from 1 (not like me at all) to 6 (very much like me); n = {N['mt_n13']}, {N['mt_n22']} and {N['mt_n24']} respondents with at least 17 valid items. Per cent: change relative to the earlier round. Priority: the rating minus the respondent's own mean rating of all 21 portraits. Weights: ESS post-stratification weights in 2013 and January 2022, the official ESS design weight in 2024 (Appendix Tables A11 and A12 repeat the estimates under other weights). * p < 0.05, ** p < 0.01, *** p < 0.001 (weight-only standard errors). Source: table2_2013_2022_2024.csv.")
rows = [['H1', 'Supported', f"Largest change in a rating: {N['m2_max_d1']} points between 2013 and January 2022 and {N['m2_max_d2']} between January 2022 and 2024. Priorities changed for {N['m2_pri_nsig1']} of 14 indicators in the first interval and for none in the second. The two intervals are unequal: eight and a half years and less than two and a half."],
        ['H2', 'Not supported', f"The changed composition of the sample by age, sex, education, income, settlement type, macro-region, employment and marital status accounts for at most {N['mk_max_abs']} points of the change in any indicator (Figure 2). Excluding the internally displaced changes no estimate by more than {N['excl_max']} SD, and the exit of Crimea and Donbas from the sample by no more than {N['ter_max_dgap_vals']} SD (Appendix Tables A5 and A6). Emigration is not measured."]]
MAINTAB['T3'] = (['Hypothesis', 'Result', 'Evidence'], rows, "Table 3. The hypotheses and the results", "")
TEXTCOLS = {'T3': 'p{1.6cm}p{3.6cm}p{9.6cm}'}
APP_TAB_A = [k for k in ['A1','A2','A3','A4','A4b','A5','A6','A7','A8','A9','A10','A11','A12']]
TABLES = [t for t in TABLES if t[0] not in ('A14', 'A15', 'A16')]      # tables of the removed Appendix D
# ---------------- citations ----------------
def cite_text(m):
    keys = [k.strip().lstrip('@') for k in m.group(1).split(';')]
    return '(' + '; '.join(f"{BIB[k][0]} {BIB[k][1]}" for k in keys) + ')'
def citet_text(m):
    k = m.group(1).strip(); return f"{BIB[k][0]} ({BIB[k][1]})"
USED = set()
def collect(t):
    for m in re.finditer(r'\[@@?([^\]]+)\]', t):
        for k in m.group(1).split(';'): USED.add(k.strip().lstrip('@'))
# References to files of the replication package are removed from the text (author's request, 29 Nov 2026):
# "Source: <file>.csv." in table notes and captions, and the phrases listed below. nosrc() is applied wherever text is rendered.
_SRC = re.compile(r"\s*Sources?:\s*`?[\w\-]+\.csv\b[^\n]*$")      # the source line always closes a note or caption
_PHRASES = [" All tables are produced directly from the CSV files of the replication package named in each note.",
            "; the version without income is in decomp_kob_noincome.csv",
            ", see region_interaction_python_vs_R.csv",
            " with the rebuilt input file (build_inv_items.py)",
            " (invariance_weighted_fit.csv)",
            " The same comparison for every other estimate that involves 2024 is in the replication file weights_official_vs_raking.csv.",
            " Every figure in it is produced from the raw files by `weights_sources_audit.py`.",
            "; the script and the linked weights are in the replication package (`attach_official_weights_r11.py`, `ess_r11_ukraine_official_weights.csv`)"]
def nosrc(t):
    t = _SRC.sub('', str(t))
    for p_ in _PHRASES: t = t.replace(p_, '')
    return t
def plain(t):   # citations as text, footnote marks kept
    t = nosrc(t); t = re.sub(r'\[@@([^\]]+)\]', citet_text, t); t = re.sub(r'\[@([^\]]+)\]', cite_text, t); return t
# en and em dashes are written as -- and --- so that the file compiles the same under pdfLaTeX and XeLaTeX/Tectonic (added after the first compilation, 29 Nov 2026)
TEXMAP = [('–', '--'), ('—', '---'), ('ΔCFI', '$\\Delta$CFI'), ('α', '$\\alpha$'), ('β', '$\\beta$'), ('χ²', '$\\chi^2$'), ('→', '$\\rightarrow$'), ('−', '$-$'), ('10⁻⁸', '$10^{-8}$'), ('×', '$\\times$'), ('²', '$^2$'), ('≈', '$\\approx$'), ('≥', '$\\geq$'), ('≤', '$\\leq$'), ('±', '$\\pm$'), ('\u00a0', '~'), ('\u202f', '\\,')]
def texesc(t):   # escape LaTeX specials and map non-ASCII symbols; applied to raw text before commands are inserted
    t = nosrc(t); t = t.replace('\\', '\\textbackslash{}').replace('%', '\\%').replace('&', '\\&').replace('#', '\\#').replace('_', '\\_').replace('$', '\\$')
    for a, b in TEXMAP: t = t.replace(a, b)
    return t
def render_tex_text(t):
    fns = []
    def stash(m): fns.append(m.group(1)); return f'@@FN{len(fns)-1}@@'
    t = re.sub(r'\[\[fn:(.*?)\]\]', stash, t)
    def one(x):
        cites = []
        def st(m): cites.append(m.group(0)); return f'@@CITE{len(cites)-1}@@'
        x = re.sub(r'\[@@?[^\]]+\]', st, x)
        x = texesc(x).replace('@@CITE', '@@CITE')
        x = re.sub(r'`([^`]*)`', r'\\texttt{\1}', x)
        x = re.sub(r"(^|[\s(\[—–])'([^']*?)'(?=[\s.,;:)\]—–?!]|$)", r"\1`\2'", x)
        for i, c in enumerate(cites):
            if c.startswith('[@@'): r_ = '\\citet{' + c[3:-1].strip() + '}'
            else: r_ = '\\citep{' + ','.join(k.strip().lstrip('@') for k in c[2:-1].split(';')) + '}'
            x = x.replace(f'@@CITE{i}@@', r_)
        return x
    t = one(t)
    for i, f_ in enumerate(fns): t = t.replace(f'@@FN{i}@@', '\\footnote{' + one(f_) + '}')
    return t
# Footnotes were removed from the paper at the author's request (29 Nov 2026); their text is kept in removed_notes_v4.md.
REMOVED_NOTES = []
def _nofn(b):
    def f(t): REMOVED_NOTES.extend(re.findall(r'\[\[fn:(.*?)\]\]', t)); return re.sub(r'\[\[fn:.*?\]\]', '', t)
    return ((b[0], [f(x) for x in b[1]]) + tuple(b[2:])) if b[0] == 'list' else tuple(f(x) if isinstance(x, str) else x for x in b)
B1 = [_nofn(b) for b in B1]; B2 = [_nofn(b) for b in B2]; APPB = [_nofn(b) for b in APPB]; APPC = [_nofn(b) for b in APPC]
ALL = B1 + B2
for b in ALL + APPB + APPC:        # Appendix D (data sources and weights) was removed at the author's request (29 Nov 2026)
    if b[0] in ('p', 'fig'): collect(b[1] if b[0] == 'p' else b[2])
    if b[0] == 'list':
        for x in b[1]: collect(x)
collect(ABSTRACT)
missing_keys = sorted(k for k in USED if k not in BIB); assert not missing_keys, missing_keys
# ---------------- word count (main text: headings, paragraphs and lists of B1 + B2; no abstract, captions, notes, references, appendix) ----------------
def strip_marks(t): return re.sub(r'\[\[fn:.*?\]\]', '', re.sub(r'\[@@?[^\]]+\]', '', t))
main_words = sum(len(strip_marks(b[1]).split()) for b in ALL if b[0] in ('p', 'h1', 'h2')) + sum(len(strip_marks(x).split()) for b in ALL if b[0] == 'list' for x in b[1])
fn_words = sum(len(m.group(1).split()) for b in ALL if b[0] == 'p' for m in re.finditer(r'\[\[fn:(.*?)\]\]', b[1]))
NOTE = ("Working paper. Every number in the text is read programmatically from the result tables of the replication package "
        "(euromaidan-values-replication); code and harmonised data are in the package. Estimates for 2024 use the official ESS design weights.")
APPA_INTRO = "Tables A1 to A12 report the analysis on priorities (person-centred scores: the rating of a value minus the respondent's own mean rating of all 21 portraits), with change expressed as Cohen's d, the difference between two means divided by their pooled standard deviation. All tables are produced directly from the CSV files of the replication package named in each note."
# ---------------- DOCX ----------------
doc = Document(); st = doc.styles['Normal']; st.font.name = 'Times New Roman'; st.font.size = Pt(12); st.element.rPr.rFonts.set(qn('w:eastAsia'), 'Times New Roman')
st.paragraph_format.line_spacing_rule = WD_LINE_SPACING.ONE_POINT_FIVE
for lvl in (1, 2):
    h = doc.styles[f'Heading {lvl}']; h.font.name = 'Times New Roman'; h.font.size = Pt(14 if lvl == 1 else 12); h.font.bold = True; h.font.italic = (lvl == 2); h.font.color.rgb = None; h.element.rPr.rFonts.set(qn('w:eastAsia'), 'Times New Roman')
for s_ in doc.sections: s_.left_margin = s_.right_margin = Cm(2.5); s_.top_margin = s_.bottom_margin = Cm(2.5)
NOTES = []
def P(t, italic=False, size=None, align='j', bold=False):
    p = doc.add_paragraph()
    for part in re.split(r'(\[\[fn:.*?\]\])', plain(t)):
        if part.startswith('[[fn:'):
            NOTES.append(part[5:-2].replace('`', '')); r = p.add_run(str(len(NOTES))); r.font.superscript = True
        elif part:
            r = p.add_run(part.replace('`', '')); r.italic = italic; r.bold = bold
            if size: r.font.size = Pt(size)
    if align == 'j': p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    elif align == 'c': p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(6); return p
def TABLE(headers, rows, caption, note, size=8.5):
    c = P(caption, size=10, align='l'); c.runs[0].bold = True
    t = doc.add_table(rows=1, cols=len(headers)); t.style = 'Table Grid'
    for j, h in enumerate(headers):
        cell = t.rows[0].cells[j]; cell.text = ''; r = cell.paragraphs[0].add_run(str(h)); r.bold = True; r.font.size = Pt(size)
    for row in rows:
        cells = t.add_row().cells
        for j, v in enumerate(row):
            cells[j].text = ''; r = cells[j].paragraphs[0].add_run(str(v)); r.font.size = Pt(size); cells[j].paragraphs[0].paragraph_format.line_spacing_rule = WD_LINE_SPACING.SINGLE
    if note: P(note, italic=True, size=9, align='l')
def PIC(fn, cap):
    doc.add_picture(f"figures/{fn}", width=Cm(16)); doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER; P(cap, italic=True, size=10, align='l')
tp = doc.add_paragraph(); r = tp.add_run(TITLE); r.bold = True; r.font.size = Pt(16); tp.alignment = WD_ALIGN_PARAGRAPH.CENTER
P(f"{AUTHOR}, {AFFIL}", italic=True, align='c')      # the working-paper note under the author line was removed at the author's request (29 Nov 2026); the version is recorded in CHANGES_v4.md
doc.add_heading('Abstract', 1); P(ABSTRACT); P('Keywords: ' + KEYWORDS, italic=True, size=10, align='l')
def body_docx(blocks):
    for b in blocks:
        if b[0] == 'h1': doc.add_heading(b[1], 1)
        elif b[0] == 'h2': doc.add_heading(b[1], 2)
        elif b[0] == 'p': P(b[1])
        elif b[0] == 'list':
            for x in b[1]: doc.add_paragraph(plain(x), style='List Bullet').alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        elif b[0] == 'fig': PIC(b[1], b[2])
        elif b[0] == 'tab': TABLE(*MAINTAB[b[1]], size=(7.5 if len(MAINTAB[b[1]][0]) > 8 else 8.5))
body_docx(ALL)
n_main_notes = 0
doc.add_heading('References', 1)
for k in sorted(USED, key=lambda k: BIB[k][3]): P(BIB[k][3], size=11, align='l')
doc.add_heading('Appendix A: Full Tables', 1); P(APPA_INTRO, italic=True, size=10, align='l')
TD = {t[0]: t for t in TABLES}
for key in APP_TAB_A: _, hd, rows_, cap, note = TD[key]; TABLE(hd, rows_, cap, note, size=(7.5 if len(hd) > 8 else 8.5))
PIC('fig_displacement_en.png', APPFIG)
doc.add_heading('Appendix B: What the 2013–2022 Shift Is Made Of', 1); body_docx(APPB)
_, hd, rows_, cap, note = TD['A13']; TABLE(hd, rows_, cap, note); PIC('fig_sources_of_change_en.png', APPFIG2)
doc.add_heading("Appendix C: Ukraine's Path on the Two Conventional Value Axes", 1); body_docx(APPC); PIC('fig_ukraine_value_map.png', APPFIG3)
# page number at the bottom centre of every page
from docx.oxml import OxmlElement
_fp = doc.sections[0].footer.paragraphs[0]; _fp.alignment = WD_ALIGN_PARAGRAPH.CENTER; _r = _fp.add_run()
for _tag, _attr, _txt in [('w:fldChar', 'begin', None), ('w:instrText', None, 'PAGE'), ('w:fldChar', 'end', None)]:
    _e = OxmlElement(_tag)
    if _attr: _e.set(qn('w:fldCharType'), _attr)
    if _txt: _e.set(qn('xml:space'), 'preserve'); _e.text = _txt
    _r._r.append(_e)
doc.save(f'{STEM}.docx')
# ---------------- Markdown ----------------
MDN = []
def md_text(t):
    def fn(m): MDN.append(plain(m.group(1))); return f'[^{len(MDN)}]'
    return re.sub(r'\[\[fn:(.*?)\]\]', fn, plain(t))
def md_table(hd, rows_, cap, note):
    cap, note = nosrc(cap), nosrc(note)
    s_ = [f'**{cap}**', '', '| ' + ' | '.join(str(h) for h in hd) + ' |', '|' + '---|' * len(hd)] + ['| ' + ' | '.join(str(c) for c in r_) + ' |' for r_ in rows_]
    return '\n'.join(s_ + (['', f'*{note}*', ''] if note else ['']))
def body_md(blocks):
    o = []
    for b in blocks:
        if b[0] == 'h1': o.append(f'## {b[1]}\n')
        elif b[0] == 'h2': o.append(f'### {b[1]}\n')
        elif b[0] == 'p': o.append(md_text(b[1]) + '\n')
        elif b[0] == 'list': o.append('\n'.join('- ' + md_text(x) for x in b[1]) + '\n')
        elif b[0] == 'fig': o.append(f'![{b[2].split(".")[0]}](figures/{b[1]})\n\n*{md_text(b[2])}*\n')
        elif b[0] == 'tab': o.append(md_table(*MAINTAB[b[1]]))
    return o
md = [f'# {TITLE}\n', f'*{AUTHOR}, {AFFIL}*\n', '## Abstract\n', md_text(ABSTRACT) + '\n', f'*Keywords: {KEYWORDS}*\n'] + body_md(ALL)
md += ['## References\n'] + [BIB[k][3] + '\n' for k in sorted(USED, key=lambda k: BIB[k][3])]
md += ['## Appendix A: Full Tables\n', f'*{nosrc(APPA_INTRO)}*\n'] + [md_table(*TD[k][1:]) for k in APP_TAB_A] + [f'![Figure A1](figures/fig_displacement_en.png)\n\n*{nosrc(APPFIG)}*\n']
md += ['## Appendix B: What the 2013–2022 Shift Is Made Of\n'] + body_md(APPB) + [md_table(*TD['A13'][1:]), f'![Figure A2](figures/fig_sources_of_change_en.png)\n\n*{nosrc(APPFIG2)}*\n']
md += ["## Appendix C: Ukraine's Path on the Two Conventional Value Axes\n"] + body_md(APPC) + [f'![Figure A3](figures/fig_ukraine_value_map.png)\n\n*{md_text(APPFIG3)}*\n']
open(f'{STEM}.md', 'w', encoding='utf-8').write('\n'.join(md))
# ---------------- LaTeX ----------------
def texcell(x): return texesc(str(x))
def write_table(key, hd, rows_, cap, note, folder):
    if key in TEXTCOLS:   # table of text: fixed-width paragraph columns, no rescaling
        s_ = ['\\begin{table}[htbp]\\centering\\small', '\\caption{' + texcell(cap.split('. ', 1)[1]) + '}\\label{tab:' + key + '}', '\\begin{tabular}{' + TEXTCOLS[key] + '}\\toprule', ' & '.join(texcell(h) for h in hd) + '\\\\\\midrule']
        s_ += [' & '.join('\\raggedright ' + texcell(c) if j < len(r_) - 1 else texcell(c) for j, c in enumerate(r_)) + '\\\\[3pt]' for r_ in rows_]
        s_ += ['\\bottomrule\\end{tabular}', *(['\\begin{minipage}{0.95\\textwidth}\\vspace{2pt}\\footnotesize ' + texcell(note) + '\\end{minipage}'] if note else []), '\\end{table}']
        open(f'{folder}/tables/table_{key}.tex', 'w', encoding='utf-8').write('\n'.join(s_) + '\n'); return
    cols = 'l' + 'r' * (len(hd) - 1); small = '\\scriptsize' if len(hd) > 6 else '\\small'
    wrap = len(hd) > 6
    head = ' & '.join(('\\parbox[b]{1.35cm}{\\raggedleft ' + texcell(h) + '}' if (wrap and j > 0) else texcell(h)) for j, h in enumerate(hd))
    s_ = ['\\begin{table}[htbp]\\centering' + small, '\\caption{' + texcell(cap.split('. ', 1)[1]) + '}\\label{tab:' + key + '}', '\\resizebox{\\ifdim\\width>\\textwidth\\textwidth\\else\\width\\fi}{!}{%', '\\begin{tabular}{' + cols + '}\\toprule', head + '\\\\\\midrule']
    s_ += [' & '.join(texcell(c) for c in r_) + '\\\\' for r_ in rows_]
    s_ += ['\\bottomrule\\end{tabular}}', *(['\\begin{minipage}{0.95\\textwidth}\\vspace{2pt}\\footnotesize ' + texcell(note) + '\\end{minipage}'] if note else []), '\\end{table}']
    open(f'{folder}/tables/table_{key}.tex', 'w', encoding='utf-8').write('\n'.join(s_) + '\n')
def fig_tex(fn, cap, lab): return '\\begin{figure}[htbp]\\centering\\includegraphics[width=\\textwidth]{figures/' + fn + '}\\caption{' + render_tex_text(cap).split('. ', 1)[1] + '}\\label{fig:' + lab + '}\\end{figure}\n'
def body_tex(blocks):
    o = []
    for b in blocks:
        if b[0] == 'h1': o.append('\\section*{' + render_tex_text(b[1]) + '}\\addcontentsline{toc}{section}{' + render_tex_text(b[1]) + '}')
        elif b[0] == 'h2': o.append('\\subsection*{' + render_tex_text(b[1]) + '}')
        elif b[0] == 'p': o.append(render_tex_text(b[1]) + '\n')
        elif b[0] == 'list': o.append('\\begin{itemize}[leftmargin=*]\n' + '\n'.join('\\item ' + render_tex_text(x) for x in b[1]) + '\n\\end{itemize}\n')
        elif b[0] == 'fig': o.append(fig_tex(b[1], b[2], b[1].replace('.png', '').replace('_en', '')))
        elif b[0] == 'tab': o.append('\\input{tables/table_' + b[1] + '.tex}')
    return o
def make_tex(bibname):
    tex = ['\\documentclass[12pt,a4paper]{article}', '\\usepackage[utf8]{inputenc}\\usepackage[T1]{fontenc}\\usepackage{lmodern}\\usepackage{textcomp}', '\\usepackage[margin=2.5cm]{geometry}\\usepackage{setspace}\\onehalfspacing',
           '\\usepackage{graphicx}\\usepackage{booktabs}\\usepackage{amsmath}\\usepackage[authoryear,round]{natbib}\\usepackage{enumitem}\\usepackage[hidelinks]{hyperref}', '\\bibliographystyle{apalike}',
           '\\title{' + render_tex_text(TITLE) + '}', '\\author{' + AUTHOR + '\\\\ \\small ' + AFFIL + '}', '\\date{}', '\\begin{document}\\maketitle',
           '\\begin{abstract}\\noindent ' + render_tex_text(ABSTRACT) + '\\\\[4pt]\\noindent\\textit{Keywords:} ' + render_tex_text(KEYWORDS) + '\\end{abstract}']
    tex += body_tex(ALL)
    tex.append('\\bibliography{' + bibname + '}')
    tex.append('\\clearpage\\appendix\\section*{Appendix A: Full Tables}\\renewcommand{\\thetable}{A\\arabic{table}}\\setcounter{table}{0}\\renewcommand{\\thefigure}{A\\arabic{figure}}\\setcounter{figure}{0}')
    for key in APP_TAB_A:
        if key == 'A4b': tex.append('\\addtocounter{table}{-1}\\renewcommand{\\thetable}{A4b}')
        tex.append('\\input{tables/table_' + key + '.tex}')
        if key == 'A4b': tex.append('\\renewcommand{\\thetable}{A\\arabic{table}}')
    tex.append(fig_tex('fig_displacement_en.png', APPFIG, 'displacement'))
    tex.append('\\clearpage\\section*{Appendix B: What the 2013--2022 Shift Is Made Of}')
    tex += body_tex(APPB); tex.append('\\input{tables/table_A13.tex}'); tex.append(fig_tex('fig_sources_of_change_en.png', APPFIG2, 'sources'))
    tex.append("\\clearpage\\section*{Appendix C: Ukraine's Path on the Two Conventional Value Axes}")
    tex += body_tex(APPC); tex.append(fig_tex('fig_ukraine_value_map.png', APPFIG3, 'value_map_conventional'))
    tex.append('\\end{document}')
    return '\n'.join(tex) + '\n'
bibtxt = '\n\n'.join(BIB[k][2] for k in sorted(USED)) + '\n'
FIGS = sorted({b[1] for b in ALL if b[0] == 'fig'} | {'fig_displacement_en.png', 'fig_sources_of_change_en.png', 'fig_ukraine_value_map.png'})
for folder, main, bibname in [('paper', 'values_euromaidan.tex', 'refs'), ('overleaf', 'main.tex', 'refs')]:
    import filecmp
    for f_ in os.listdir(f'{folder}/tables'): os.remove(f'{folder}/tables/{f_}')
    for f_ in os.listdir(f'{folder}/figures'):
        if f_ not in FIGS: os.remove(f'{folder}/figures/{f_}')
    for t in TABLES: write_table(*t, folder)
    for k_, t in MAINTAB.items(): write_table(k_, *t, folder)
    for f_ in FIGS:
        if not (os.path.exists(f'{folder}/figures/{f_}') and filecmp.cmp(f'figures/{f_}', f'{folder}/figures/{f_}', shallow=False)): shutil.copy(f'figures/{f_}', f'{folder}/figures/{f_}')
    open(f'{folder}/{main}', 'w', encoding='utf-8').write(make_tex(bibname)); open(f'{folder}/{bibname}.bib', 'w', encoding='utf-8').write(bibtxt)
for old_ in ('paper/references_values.bib', 'references_values.bib', 'paper_values_onuch_style.docx'):
    if os.path.exists(old_): os.remove(old_)
shutil.copy('paper/values_euromaidan.tex', f'{STEM}.tex'); open('refs.bib', 'w', encoding='utf-8').write(bibtxt)
open('overleaf/README.txt', 'w').write("Upload this folder to Overleaf (New Project > Upload Project, as a zip). Compiler: pdfLaTeX; bibliography: BibTeX.\nMain file: main.tex. All paths are relative; no shell-escape; standard packages only.\n")
# ---------------- checks ----------------
body_txt = ' '.join([plain(b[1]) for b in ALL if b[0] == 'p'] + [plain(x) for b in ALL if b[0] == 'list' for x in b[1]] + [plain(b[2]) for b in ALL if b[0] == 'fig'] + [' '.join(map(str, t[0])) + ' ' + ' '.join(str(c) for r_ in t[1] for c in r_) + ' ' + t[2] + ' ' + t[3] for t in MAINTAB.values()])
norm = lambda s_: s_.replace('−', '-').replace('\u00a0', ' ')
abs_nums = re.findall(r'\d+(?:\.\d+)?', norm(ABSTRACT)); body_nums = set(re.findall(r'\d+(?:\.\d+)?', norm(body_txt)))
abs_missing = sorted({x for x in abs_nums if x not in body_nums})
cyr = re.compile('[\u0400-\u04FF]')
texs = {f: open(f, encoding='utf-8').read() for f in ['paper/values_euromaidan.tex', 'overleaf/main.tex']}
cyr_hits = {f: len(cyr.findall(t)) for f, t in list(texs.items()) + [(f'{STEM}.md', open(f'{STEM}.md', encoding='utf-8').read()), ('refs.bib', bibtxt)] + [(f'tables/{t[0]}', ' '.join(map(str, t[1])) + ' '.join(str(c) for r_ in t[2] for c in r_) + t[3] + t[4]) for t in TABLES] + [(f'tables/{k_}', ' '.join(map(str, t[0])) + ' '.join(str(c) for r_ in t[1] for c in r_) + t[2] + t[3]) for k_, t in MAINTAB.items()]}
doc_txt = ' '.join(p.text for p in Document(f'{STEM}.docx').paragraphs) + ' '.join(c.text for t in Document(f'{STEM}.docx').tables for row in t.rows for c in row.cells)
cyr_hits[f'{STEM}.docx'] = len(cyr.findall(doc_txt))
open('removed_notes_v4.md', 'w', encoding='utf-8').write('# Footnotes removed from working version 4 on 29 November 2026\n\n' + '\n\n'.join(f'{i}. {plain(x)}' for i, x in enumerate(REMOVED_NOTES, 1)) + '\n')
report = dict(main_words=main_words, footnote_words=fn_words, abstract_words=len(ABSTRACT.split()), n_refs=len(USED), notes=len(NOTES), tables_main=len(MAINTAB), tables=len(TABLES), figures_main=sum(b[0] == 'fig' for b in ALL), figures_appendix=3,
              abstract_numbers=len(abs_nums), abstract_numbers_missing_in_body=abs_missing, cyrillic_characters=cyr_hits, cite_keys_missing_in_bib=missing_keys,
              prove_occurrences=len(re.findall(r'\bprov(e|es|ed|en|ing)\b', body_txt + ABSTRACT, flags=re.I)), n_numbers=len(N))
json.dump(report, open('build/build_report.json', 'w'), indent=1); print(json.dumps(report, indent=1))
assert not abs_missing, abs_missing
assert sum(cyr_hits.values()) == 0, cyr_hits
