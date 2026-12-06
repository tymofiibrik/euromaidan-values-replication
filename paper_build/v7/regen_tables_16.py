"""Threshold 16: rebuild the appendix tables A1-A8, A10-A13 and Table 3 of the manuscript from the analysis outputs.
The table rules are those of the builder of working version 4 (paper_en/build/build_en.py). The script first rebuilds
every table from the outputs of the 17-rule analysis and checks that it equals the table in the manuscript, cell by cell
(ignoring the value lists added to group names); only then it writes the rows built from the 16-rule outputs.
Usage (from working_v7/): python3 code/regen_tables_16.py [--apply]"""
import pandas as pd, numpy as np, glob, os, re, sys
OLD = '../working_v4/replication/article_A_values/analysis'; NEW = 'a16/analysis'
MD = 'paper/paper_values_euromaidan_en_v7.md'
EN = {'v_conformity':'Conformity','v_tradition':'Tradition','v_security':'Security','v_benevolence':'Benevolence','v_universalism':'Universalism','v_selfdirection':'Self-direction','v_stimulation':'Stimulation','v_hedonism':'Hedonism','v_achievement':'Achievement','v_power':'Power','ho_conservation':'Conservation','ho_openness':'Openness to change','ho_selftransc':'Self-transcendence','ho_selfenh':'Self-enhancement'}
VALS = list(EN); V10 = [v for v in VALS if v.startswith('v_')]
MV = ['security','conformity','tradition','benevolence','universalism','selfdirection','stimulation','hedonism','achievement','power']; MG = ['conservation','openness','selftransc','selfenh']
MLAB = {**{v: EN['v_' + v] for v in MV}, **{g: EN['ho_' + g] for g in MG}}
def star(p): return '***' if p < .001 else '**' if p < .01 else '*' if p < .05 else ''
def f3(x): return f"{x:.3f}".replace('-', '−')
def f2(x): return f"{x:.2f}".replace('-', '−')
def sgn(x, k=2):
    s = f"{x:+.{k}f}"; return s.replace('-', '−')
def pp(x): return f"{x:+.1f}".replace('-', '−')
def tables(base):
    T = {os.path.basename(f)[:-4]: pd.read_csv(f) for f in glob.glob(f'{base}/output/*.csv')}
    D = T['table_descriptive_dynamics'].set_index('var')
    BAL = pd.read_csv(f'{base}/output/table_sample_balance.csv', index_col=0); BALr = pd.read_csv(f'{base}/output_raking/table_sample_balance.csv', index_col=0)
    K = T['decomp_kob']; kw = K[K.weighting == 'зважено'].set_index(['transition', 'outcome'])
    DFL = T['decomp_dfl']; dw = DFL[DFL.weighting == 'зважено'].set_index(['transition', 'outcome'])
    CO = T['decomp_cohort']; cw = CO[CO.weighting == 'зважено'].set_index(['transition', 'outcome'])
    PT = T['period_test']; ptw = PT[PT.weighted == True].set_index('var')
    R = T['region_heterogeneity']; rw = R[R.weighted == True]
    MDE = T['mde']; TC = T['territory_composition_share'].set_index('var'); TS = T['territory_sensitivity']; tsw = TS[TS.weighted == True]
    DS = T['displaced_vs_stayers'].set_index('var')
    Dr = pd.read_csv(f'{base}/output_raking/table_descriptive_dynamics.csv').set_index('var')
    D10 = pd.read_csv(f'{base}/output_design10/table_descriptive_dynamics.csv').set_index('var'); DAL = pd.read_csv(f'{base}/output_designall/table_descriptive_dynamics.csv').set_index('var')
    DSE = T['design_se_shifts'].set_index('var')
    SC = T['sources_of_change'].set_index(['transition', 'outcome', 'component']); SH = T['sources_shapley'].set_index(['transition', 'outcome', 'component'])
    mt2 = pd.read_csv(f'{base}/output/main_text/table2_2013_2022_2024.csv').set_index('indicator')
    O = {}
    O['Table A1.'] = [[EN[v], f3(D.loc[v,'m2013']), f3(D.loc[v,'m2022']), f3(D.loc[v,'m2024']), f2(D.loc[v,'d_2013_2022'])+star(D.loc[v,'p_2013_2022']), f2(D.loc[v,'d_2022_2024'])+star(D.loc[v,'p_2022_2024']), f2(D.loc[v,'d_2013_2024'])+star(D.loc[v,'p_2013_2024'])] for v in VALS]
    O['Table A2.'] = [[EN[v], f2(ptw.loc[v,'d1_d'])+star(ptw.loc[v,'d1_p']), f2(ptw.loc[v,'d2_d'])+star(ptw.loc[v,'d2_p']), f3(ptw.loc[v,'diff_raw']), f"{ptw.loc[v,'diff_p']:.3f}"] for v in VALS]
    m2 = MDE[MDE.period == '2022→2024']; m2 = m2[m2['var'].isin(VALS)]
    O['Table A3.'] = [[EN[r['var']], int(r.n1), int(r.n2), f"{r.neff1:.0f}", f"{r.neff2:.0f}", f3(r.mde_d_unweighted), f3(r.mde_d_weighted), f3(D.loc[r['var'], 'd_2022_2024'])] for _, r in m2.iterrows()]
    rows = []
    for v in VALS:
        r = kw.loc[('2013→2022', v)]; c = cw.loc[('2013→2022', v)]
        rows.append([EN[v], f3(r.total), f"{f3(r.E2)} [{f3(r.E2_lo)}; {f3(r.E2_hi)}]", (f"{100*r.share_E2:.0f}%" if abs(r.total) > 0.05 else '—'), f3(c.intra), f3(c.replacement)])
    O['Table A4.'] = rows
    rows = []
    for v in VALS:
        r = dw.loc[('2013→2022', v)]; rows.append([EN[v], f3(r.total), f"{f3(r.composition)} [{f3(r.comp_lo)}; {f3(r.comp_hi)}]", (f"{100*r.share_comp:.0f}%" if abs(r.total) > 0.05 else '—')])
    O['Table A4b.'] = rows
    rows = []
    for v in VALS:
        t = tsw[tsw['var'] == v].set_index('sample'); rows.append([EN[v], f2(t.loc['all','d_1324']), f2(t.loc['common23','d_1324']), f2(t.loc['no_zap_kher','d_1324']), f2(t.loc['west_center','d_1324']), (f"{100*TC.loc[v,'share_composition']:.0f}%" if abs(TC.loc[v,'d_1324_all']) > 0.05 else '—')])
    O['Table A5.'] = rows
    rows = []
    for v in VALS:
        if v in DS.index:
            r = DS.loc[v]; rows.append([EN[v], int(r.n_displaced), f2(r.mean_displaced_w), f2(r.mean_stayers_w), f2(r.d_raw)+star(r.p_raw), f2(r.beta_adj_origin)+star(r.p_adj_origin)])
    O['Table A6.'] = rows
    rows = []
    for v in V10:
        cells = [EN[v]]
        for per in ['2013→2022', '2022→2024']:
            for rg in ['Захід', 'Центр', 'Південь', 'Схід']:
                q = rw[(rw['var'] == v) & (rw.period == per) & (rw.region == rg)].iloc[0]; cells.append(f2(q.delta_d)+star(q.p))
        cells.append(f"{rw[(rw['var']==v)&(rw.period=='2013→2022')].p_interaction_period.iloc[0]:.3f}"); cells.append(f"{rw[(rw['var']==v)&(rw.period=='2022→2024')].p_interaction_period.iloc[0]:.3f}")
        rows.append(cells)
    O['Table A7.'] = rows
    BR = {'n (common 23 regions)': 'n', 'age, unweighted': 'age', 'age, weighted': 'age', 'Kish effective n': 'n'}
    O['Table A8.'] = [[i.capitalize() if not i.startswith('n (') else i] + [(f"{BAL.loc[i,c]:.0f}" if BR.get(i) == 'n' else f"{BAL.loc[i,c]:.1f}" if BR.get(i) == 'age' else f"{100*BAL.loc[i,c]:.0f}%") for c in ['R6','R10','R11']] + [(f"{BALr.loc[i,'R11']:.0f}" if BR.get(i) == 'n' else f"{BALr.loc[i,'R11']:.1f}" if BR.get(i) == 'age' else f"{100*BALr.loc[i,'R11']:.0f}%")] for i in BAL.index]
    O['Table A10.'] = [[EN[v], f2(DSE.loc[v,'d']), f3(DSE.loc[v,'se_d_kish']), f3(DSE.loc[v,'se_d_hc1']), f3(DSE.loc[v,'se_d_design']), f"{DSE.loc[v,'p_kish']:.3f}", f"{DSE.loc[v,'p_design']:.3f}", f2(DSE.loc[v,'deff_2022']), f2(DSE.loc[v,'deff_2024'])] for v in VALS]
    def yn(a, b): return 'yes' if (a < .05) != (b < .05) else 'no'
    O['Table A11.'] = [[EN[v], f2(D.loc[v,'d_2022_2024'])+star(D.loc[v,'p_2022_2024']), f2(Dr.loc[v,'d_2022_2024'])+star(Dr.loc[v,'p_2022_2024']), f2(D.loc[v,'d_2022_2024']-Dr.loc[v,'d_2022_2024']), yn(D.loc[v,'p_2022_2024'], Dr.loc[v,'p_2022_2024']),
             f2(D.loc[v,'d_2013_2024'])+star(D.loc[v,'p_2013_2024']), f2(Dr.loc[v,'d_2013_2024'])+star(Dr.loc[v,'p_2013_2024']), f2(D.loc[v,'d_2013_2024']-Dr.loc[v,'d_2013_2024']), yn(D.loc[v,'p_2013_2024'], Dr.loc[v,'p_2013_2024'])] for v in VALS]
    O['Table A12.'] = [[EN[v], f2(D.loc[v,'d_2013_2022'])+star(D.loc[v,'p_2013_2022']), f2(DAL.loc[v,'d_2013_2022'])+star(DAL.loc[v,'p_2013_2022']), f2(D.loc[v,'d_2022_2024'])+star(D.loc[v,'p_2022_2024']), f2(D10.loc[v,'d_2022_2024'])+star(D10.loc[v,'p_2022_2024']), f2(DAL.loc[v,'d_2013_2024'])+star(DAL.loc[v,'p_2013_2024'])] for v in VALS]
    SCL = [('total_observed','Observed change, all territory surveyed'),('territory','Loss of Crimea and Donbas from the sample'),('change_common','Change on the common territory'),('block_A','A: demography and place'),('block_B','B: occupation and work'),('block_C','C: language and religion'),('block_D','D: vote in the last national election'),('within_after_AB','Change within groups alike on A and B'),('within_after_ABCD','Change within groups alike on A–D'),('within_cohort','Within cohorts born 1930–1994'),('replacement','Cohort replacement (remainder)')]
    def cell(S, o, c):
        r = S.loc[('2013→2022', o, c)]; return f"{f2(r.est)} [{f2(r.lo)}; {f2(r.hi)}]" if np.isfinite(r.lo) else f2(r.est)
    rows = [[lab] + [cell(SC, o, c) for o in ['y','x','v_power','v_universalism']] for c, lab in SCL]
    rows += [[lab] + [cell(SH, o, c) for o in ['y','x','v_power','v_universalism']] for c, lab in [('shapley_A','Shapley value, block A'),('shapley_B','Shapley value, block B'),('shapley_C','Shapley value, block C'),('shapley_D','Shapley value, block D'),('within_groups_all_blocks','Within groups alike on A–D (Shapley version)')]]
    O['Table A13.'] = rows
    O['Table 3.'] = [[MLAB[i], f2(mt2.loc[i,'mean_2013']), f2(mt2.loc[i,'mean_2022']), f2(mt2.loc[i,'mean_2024']), sgn(mt2.loc[i,'diff_1322'])+star(mt2.loc[i,'p_1322']), pp(mt2.loc[i,'pct_1322']), sgn(mt2.loc[i,'diff_2224'])+star(mt2.loc[i,'p_2224']), pp(mt2.loc[i,'pct_2224']),
             sgn(mt2.loc[i,'centred_diff_1322'])+star(mt2.loc[i,'centred_p_1322']), sgn(mt2.loc[i,'centred_diff_2224'])+star(mt2.loc[i,'centred_p_2224'])] for i in MV + MG]
    return {k: [[str(c) for c in r] for r in v] for k, v in O.items()}
old, new = tables(OLD), tables(NEW)
md = open(MD, encoding='utf8').read().split('\n')
def norm(c): return re.sub(r'\s*\([^)]*\)$', '', c.strip()).replace('+', '+')
cur = None; i_row = {}; out = list(md); report = []; bad = 0; changed = 0
for ln, line in enumerate(md):
    m = re.match(r'\*\*(Table [A-Z]?\d+b?\.)', line)
    if m: cur = m.group(1); i_row[cur] = 0; hdr = True; continue
    if line.startswith('#') or line.startswith('*Figure'): cur = None
    if cur not in old or not line.startswith('|') or '---' in line: continue
    cells = [c.strip() for c in line.strip().strip('|').split('|')]
    k = i_row[cur]
    if hdr: hdr = False; continue          # header row
    if k >= len(old[cur]): report.append(f'EXTRA ROW {cur} L{ln+1}: {line[:90]}'); bad += 1; continue
    o, n = old[cur][k], new[cur][k]; i_row[cur] += 1
    same = len(cells) == len(o) and norm(cells[0]) == norm(o[0]) and all(a == b for a, b in zip(cells[1:], o[1:]))
    if not same:
        bad += 1; report.append(f'NOT REPRODUCED {cur} L{ln+1}\n   paper: {cells}\n   17-rule outputs: {o}'); continue
    if n[1:] != o[1:]:
        changed += 1; diffs = [f'{a} -> {b}' for a, b in zip(o[1:], n[1:]) if a != b]
        report.append(f'{cur} L{ln+1} {cells[0][:28]}: ' + '; '.join(diffs))
        out[ln] = '| ' + ' | '.join([cells[0]] + n[1:]) + ' |'
for t in old:
    if i_row.get(t, 0) != len(old[t]): report.append(f'ROW COUNT {t}: paper {i_row.get(t, 0)}, outputs {len(old[t])}'); bad += 1
os.makedirs('scratch16', exist_ok=True)
open('scratch16/regen_tables_report.txt', 'w').write('\n'.join(report))
print('tables:', len(old), '| rows not reproduced from the 17-rule outputs:', bad, '| rows changed by the 16 rule:', changed)
if '--apply' in sys.argv and bad == 0: open('scratch16/paper_tables16.md', 'w', encoding='utf8').write('\n'.join(out)); print('written scratch16/paper_tables16.md')
