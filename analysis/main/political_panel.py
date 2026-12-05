# -*- coding: utf-8 -*-
"""Direction "Political change and the panel": periodization, regional heterogeneity, the link between values and political attitudes, MDE, LIWS panel versus aggregated ESS.
Run: exec(open('code/political_panel.py').read()) in the gradus environment.
All tables -> ./out/*.csv + *.tex ; headline numbers -> handoff/headline.json
"""
import pandas as pd, numpy as np, json, os, warnings
import statsmodels.api as sm
import statsmodels.formula.api as smf
from scipy import stats
warnings.filterwarnings('ignore')
import sys; sys.path.insert(0, 'code'); import wscheme; OUT = wscheme.OUT; HAND = wscheme.HAND

P = 'data/'  # relative to article_A_values/analysis (was: artifact store path)
ess  = wscheme.apply(pd.read_csv(P+'values_harmonized_2013_2022_2024.csv', low_memory=False))   # weight scheme switch
liws = pd.read_csv(P+'liws_panel_harmonized.csv', low_memory=False)
w1   = pd.read_csv(P+'liws_w1_with_ipw.csv', low_memory=False)

VALUES = ['v_conformity','v_tradition','v_security','v_benevolence','v_universalism',
          'v_selfdirection','v_stimulation','v_hedonism','v_achievement','v_power']
HO = ['ho_conservation','ho_openness','ho_selftransc','ho_selfenh']
VLAB = {'v_conformity':'Конформність','v_tradition':'Традиція','v_security':'Безпека',
        'v_benevolence':'Доброзичливість','v_universalism':'Універсалізм','v_selfdirection':'Самостійність',
        'v_stimulation':'Стимуляція','v_hedonism':'Гедонізм','v_achievement':'Досягнення','v_power':'Влада',
        'ho_conservation':'Збереження','ho_openness':'Відкритість змінам','ho_selftransc':'Самотрансцендентність',
        'ho_selfenh':'Самозвеличення'}
POL = ['trstprl','trstplc','trstlgl','trstplt','trstep','trstun','stfdem','stfgov','lrscale','euftf']
PLAB = {'trstprl':'Довіра: парламент','trstplc':'Довіра: поліція','trstlgl':'Довіра: суди',
        'trstplt':'Довіра: політики','trstep':'Довіра: Європарламент','trstun':'Довіра: ООН',
        'stfdem':'Задоволеність демократією','stfgov':'Задоволеність урядом','lrscale':'Ліво–право',
        'euftf':'Європейська інтеграція (далі)'}
ITEMS = {'v_security':['impsafe','ipstrgv'],'v_conformity':['ipfrule','ipbhprp'],'v_tradition':['ipmodst','imptrad'],
         'v_benevolence':['iphlppl','iplylfr'],'v_universalism':['ipeqopt','ipudrst','impenv'],
         'v_selfdirection':['ipcrtiv','impfree'],'v_stimulation':['impdiff','ipadvnt'],'v_hedonism':['ipgdtim','impfun'],
         'v_achievement':['ipshabt','ipsuces'],'v_power':['imprich','iprspot']}
ALLITEMS = sum(ITEMS.values(), [])
REG = ['Захід','Центр','Південь','Схід']

# ---------- utility functions ----------
def wmean(x, w):
    m = x.notna() & w.notna(); return np.average(x[m], weights=w[m])
def kish_n(w):
    w = w.dropna(); return w.sum()**2 / (w**2).sum()
def to_tex(df, path, caption, label, floatfmt='%.3f'):
    """booktabs table without a jinja2 dependency"""
    cols = list(df.columns)
    def fmt(v):
        if isinstance(v, (float, np.floating)):
            return '' if pd.isna(v) else (floatfmt % v)
        return str(v).replace('_','\\_').replace('%','\\%')
    lines = ['\\begin{table}[htbp]\\centering\\small', f'\\caption{{{caption}}}\\label{{{label}}}',
             '\\begin{tabular}{l' + 'r'*(len(cols)-1) + '}', '\\toprule',
             ' & '.join(fmt(c) for c in cols) + ' \\\\', '\\midrule']
    for _, r in df.iterrows():
        lines.append(' & '.join(fmt(v) for v in r.values) + ' \\\\')
    lines += ['\\bottomrule', '\\end{tabular}', '\\end{table}']
    open(path, 'w', encoding='utf-8').write('\n'.join(lines))
def stars(p): return '***' if p<.001 else '**' if p<.01 else '*' if p<.05 else ''

HEAD = {}   # headline numbers

# ---------- ESS preparation ----------
ess['macro_eff'] = np.where(ess.wave.eq('R11') & ess.macro_origin.notna(), ess.macro_origin, ess.macro)
ess['wave'] = pd.Categorical(ess.wave, ['R6','R10','R11'])
ESS = ess[ess.common23].copy()             # common territory of three waves
SD = {v: ESS[v].std() for v in VALUES+HO+POL}  # single denominator d: SD across all three waves together

# raw (uncentered) inverse value scores — for checking the ipsative artifact
for v, its in ITEMS.items():
    ESS['raw_'+v] = (7 - ESS[its]).mean(axis=1)

# ============ A1. Periodization: equality-of-shifts test ============
def period_test(df, y, weighted):
    d = df[[y,'wave','w_any','oblast']].dropna(subset=[y] + (['w_any'] if weighted else []))
    X = pd.get_dummies(d.wave, drop_first=True).astype(float); X = sm.add_constant(X)
    mod = (sm.WLS(d[y], X, weights=d.w_any) if weighted else sm.OLS(d[y], X)).fit(cov_type='HC1')
    b = mod.params; d1, d2 = b['R10'], b['R11'] - b['R10']
    # H0: d1 = d2  <=>  2*b_R10 - b_R11 = 0
    c = np.array([0, 2, -1]); est = c @ b.values; se = np.sqrt(c @ mod.cov_params().values @ c)
    z = est/se; p = 2*(1-stats.norm.cdf(abs(z)))
    se1 = mod.bse['R10']; c2 = np.array([0,-1,1]); se2 = np.sqrt(c2 @ mod.cov_params().values @ c2)
    p1 = mod.pvalues['R10']; p2 = 2*(1-stats.norm.cdf(abs(d2/se2)))
    return dict(var=y, label=VLAB.get(y, PLAB.get(y, y)), weighted=weighted, n=len(d),
                d1_raw=d1, d1_se=se1, d1_p=p1, d1_d=d1/SD[y], d2_raw=d2, d2_se=se2, d2_p=p2, d2_d=d2/SD[y],
                diff_raw=est, diff_se=se, diff_z=z, diff_p=p, ratio_abs=abs(d1)/abs(d2) if d2!=0 else np.nan)

rows = [period_test(ESS, y, wtd) for y in VALUES+HO+POL for wtd in (False, True)]
PT = pd.DataFrame(rows)
PT.to_csv(OUT+'/period_test.csv', index=False)
ptw = PT[PT.weighted & PT['var'].isin(VALUES+HO)]
HEAD['period_test_values_sig_at_05_weighted'] = int((ptw.diff_p < .05).sum())
HEAD['period_test_values_total'] = int(len(ptw))
HEAD['period1_sig_values_weighted'] = int((ptw.d1_p < .05).sum())
HEAD['period2_sig_values_weighted'] = int((ptw.d2_p < .05).sum())
HEAD['power_d1_d_weighted'] = float(ptw.set_index('var').loc['v_power','d1_d'])
HEAD['power_d2_d_weighted'] = float(ptw.set_index('var').loc['v_power','d2_d'])
HEAD['power_period_diff_p_weighted'] = float(ptw.set_index('var').loc['v_power','diff_p'])
# compact version for the text
pt_show = PT[PT.weighted].copy()
pt_tab = pd.DataFrame({'Змінна': pt_show.label, 'n': pt_show.n,
    'Δ 2013→2022 (d)': pt_show.d1_d.round(2).astype(str) + pt_show.d1_p.map(stars),
    'Δ 2022→2024 (d)': pt_show.d2_d.round(2).astype(str) + pt_show.d2_p.map(stars),
    'Різниця зсувів (сирі бали)': pt_show.diff_raw.round(3).astype(str) + pt_show.diff_p.map(stars),
    'p різниці': pt_show.diff_p.round(3)})
pt_tab.to_csv(OUT+'/period_test_compact.csv', index=False)
to_tex(pt_tab, OUT+'/period_test.tex', 'Тест рівності зсувів двох періодів (зважено; d — у од. SD змінної по трьох хвилях; робастні SE HC1)', 'tab:period')

# raw vs person-centred scores: the 2013→2022 shift in hedonism and stimulation
raw_rows = []
for v in VALUES:
    for lab, col in (('MRAT-центровані', v), ('сирі обернені', 'raw_'+v)):
        d = ESS[[col,'wave','w_any']].dropna()
        m6 = wmean(d.loc[d.wave=='R6', col], d.loc[d.wave=='R6','w_any']); m10 = wmean(d.loc[d.wave=='R10', col], d.loc[d.wave=='R10','w_any'])
        raw_rows.append(dict(var=v, label=VLAB[v], scale=lab, m2013=m6, m2022=m10, delta=m10-m6, delta_d=(m10-m6)/d[col].std()))
RAW = pd.DataFrame(raw_rows); RAW.to_csv(OUT+'/placebo_raw_vs_centered.csv', index=False)
HEAD['hedonism_delta_d_centered_2013_22'] = float(RAW.query("var=='v_hedonism' and scale=='MRAT-центровані'").delta_d.iloc[0])
HEAD['hedonism_delta_d_raw_2013_22'] = float(RAW.query("var=='v_hedonism' and scale=='сирі обернені'").delta_d.iloc[0])
HEAD['stimulation_delta_d_centered_2013_22'] = float(RAW.query("var=='v_stimulation' and scale=='MRAT-центровані'").delta_d.iloc[0])
HEAD['stimulation_delta_d_raw_2013_22'] = float(RAW.query("var=='v_stimulation' and scale=='сирі обернені'").delta_d.iloc[0])
HEAD['power_delta_d_raw_2013_22'] = float(RAW.query("var=='v_power' and scale=='сирі обернені'").delta_d.iloc[0])
# mean raw score (MRAT) by wave — response style shift
mr = ESS.groupby('wave', observed=True).apply(lambda g: wmean(g.mrat, g.w_any))
HEAD['mrat_2013'], HEAD['mrat_2022'], HEAD['mrat_2024'] = float(mr['R6']), float(mr['R10']), float(mr['R11'])

# ============ A2. Regional heterogeneity ============
def region_models(df, y, weighted):
    d = df[[y,'wave','macro_eff','w_any','oblast']].dropna(subset=[y,'macro_eff','oblast'] + (['w_any'] if weighted else []))
    d['macro_eff'] = pd.Categorical(d.macro_eff, REG)
    f = f'{y} ~ C(wave)*C(macro_eff)'
    base = (smf.wls(f, d, weights=d.w_any) if weighted else smf.ols(f, d))
    mod = base.fit(cov_type='cluster', cov_kwds={'groups': d.oblast})
    mod_hc = base.fit(cov_type='HC1')   # only 3–8 oblasts per region: cluster SEs are unreliable, so we duplicate HC1
    out = []
    for r in REG:
        # shift in region r: linear combination
        names = mod.params.index
        def L(wave):
            v = np.zeros(len(names)); v[names.get_loc(f'C(wave)[T.{wave}]')] = 1
            if r != REG[0]:
                v[names.get_loc(f'C(wave)[T.{wave}]:C(macro_eff)[T.{r}]')] = 1
            return v
        for per, vec in (('2013→2022', L('R10')), ('2022→2024', L('R11') - L('R10'))):
            est = vec @ mod.params.values; se = np.sqrt(vec @ mod.cov_params().values @ vec)
            se_hc = np.sqrt(vec @ mod_hc.cov_params().values @ vec)
            n_r = int(d.macro_eff.eq(r).sum()); n_obl = int(d.loc[d.macro_eff.eq(r),'oblast'].nunique())
            out.append(dict(var=y, label=VLAB.get(y, PLAB.get(y,y)), weighted=weighted, region=r, period=per,
                            delta_raw=est, se_cluster=se, p_cluster=2*(1-stats.norm.cdf(abs(est/se))),
                            se_hc1=se_hc, p=2*(1-stats.norm.cdf(abs(est/se_hc))),
                            delta_d=est/SD[y], se_d=se_hc/SD[y], n_region=n_r, n_oblasts_region=n_obl))
    # joint test of wave×region interactions, separately for each period
    names = mod.params.index
    inter1 = [n for n in names if n.startswith('C(wave)[T.R10]:')]
    R1 = np.zeros((len(inter1), len(names)))
    for i, n in enumerate(inter1): R1[i, names.get_loc(n)] = 1
    R2 = np.zeros((len(inter1), len(names)))
    for i, reg in enumerate(REG[1:]):
        R2[i, names.get_loc(f'C(wave)[T.R11]:C(macro_eff)[T.{reg}]')] = 1
        R2[i, names.get_loc(f'C(wave)[T.R10]:C(macro_eff)[T.{reg}]')] = -1
    p_int1 = float(mod.wald_test(R1, scalar=True).pvalue); p_int2 = float(mod.wald_test(R2, scalar=True).pvalue)
    for o in out: o['p_interaction_period'] = p_int1 if o['period']=='2013→2022' else p_int2
    return out, mod

RH_rows = []; RH_models = {}
for y in VALUES+HO+['trstplc','trstprl','stfdem','euftf','lrscale']:
    for wtd in (False, True):
        o, m = region_models(ESS, y, wtd); RH_rows += o; RH_models[(y, wtd)] = m
RH = pd.DataFrame(RH_rows); RH.to_csv(OUT+'/region_heterogeneity.csv', index=False)
rhw = RH[RH.weighted & RH['var'].isin(VALUES)]
HEAD['region_interaction_p_lt05_period1_values_weighted'] = int((rhw[rhw.period=='2013→2022'].groupby('var').p_interaction_period.first() < .05).sum())
HEAD['region_interaction_p_lt05_period2_values_weighted'] = int((rhw[rhw.period=='2022→2024'].groupby('var').p_interaction_period.first() < .05).sum())
pw = rhw[(rhw['var']=='v_power') & (rhw.period=='2013→2022')].set_index('region')
for r in REG: HEAD[f'power_d1_d_{r}'] = float(pw.loc[r,'delta_d'])
HEAD['power_region_interaction_p_period1'] = float(pw.p_interaction_period.iloc[0])
# table: weighted shifts d by region, periods in columns
rh_tab = rhw.assign(cell=lambda x: x.delta_d.round(2).astype(str) + x.p.map(stars)).pivot_table(
    index='label', columns=['period','region'], values='cell', aggfunc='first', observed=True)
rh_tab = rh_tab.reindex([VLAB[v] for v in VALUES])
pint = rhw.groupby(['label','period'], observed=True).p_interaction_period.first().unstack()
rh_tab[('p взаємодії','2013→2022')] = pint.reindex(rh_tab.index)['2013→2022'].round(3)
rh_tab[('p взаємодії','2022→2024')] = pint.reindex(rh_tab.index)['2022→2024'].round(3)
rh_flat = rh_tab.copy(); rh_flat.columns = [f'{a} {b}' for a, b in rh_flat.columns]; rh_flat.insert(0, 'Цінність', rh_flat.index)
rh_flat.to_csv(OUT+'/region_heterogeneity_compact.csv', index=False)
to_tex(rh_flat, OUT+'/region_heterogeneity.tex', 'Зсуви цінностей (d) за макрорегіонами (зважено, common23; переміщені у 2024 — за регіоном походження; зірочки — HC1; p взаємодії — кластерні SE за областю)', 'tab:regions')

# ============ A3. Connection with political attitudes ============
# (a) strength of the value→attitude link across waves (standardized variables, interaction with wave)
ATT = ['trstprl','trstplc','trstlgl','stfdem','lrscale','euftf']
link_rows = []
Z = ESS.copy()
for c in VALUES+ATT: Z['z_'+c] = (Z[c] - Z[c].mean())/Z[c].std()
Z['age10'] = Z.age/10
for a in ATT:
    for v in VALUES:
        d = Z[['z_'+a,'z_'+v,'wave','age10','female','edu3','w_any','oblast']].dropna()
        f = f'z_{a} ~ z_{v}*C(wave) + age10 + female + C(edu3)'
        mod = smf.wls(f, d, weights=d.w_any).fit(cov_type='cluster', cov_kwds={'groups': d.oblast})
        b = mod.params; names = b.index
        def slope(wave):
            vec = np.zeros(len(names)); vec[names.get_loc(f'z_{v}')] = 1
            if wave != 'R6': vec[names.get_loc(f'z_{v}:C(wave)[T.{wave}]')] = 1
            est = vec @ b.values; se = np.sqrt(vec @ mod.cov_params().values @ vec); return est, se
        s6, se6 = slope('R6'); s10, se10 = slope('R10'); s11, se11 = slope('R11')
        R = np.zeros((2, len(names))); R[0, names.get_loc(f'z_{v}:C(wave)[T.R10]')] = 1; R[1, names.get_loc(f'z_{v}:C(wave)[T.R11]')] = 1
        p_eq = float(mod.wald_test(R, scalar=True).pvalue)
        link_rows.append(dict(attitude=a, att_label=PLAB[a], value=v, val_label=VLAB[v], n=len(d),
                              beta_2013=s6, se_2013=se6, beta_2022=s10, se_2022=se10, beta_2024=s11, se_2024=se11,
                              p_2013=2*(1-stats.norm.cdf(abs(s6/se6))), p_2022=2*(1-stats.norm.cdf(abs(s10/se10))),
                              p_2024=2*(1-stats.norm.cdf(abs(s11/se11))), p_equal_slopes=p_eq))
LINK = pd.DataFrame(link_rows); LINK.to_csv(OUT+'/values_politics_link.csv', index=False)
HEAD['link_pairs_total'] = int(len(LINK)); HEAD['link_pairs_slope_change_p_lt05'] = int((LINK.p_equal_slopes < .05).sum())
HEAD['link_pairs_sig_2013'] = int((LINK.p_2013 < .05).sum()); HEAD['link_pairs_sig_2022'] = int((LINK.p_2022 < .05).sum()); HEAD['link_pairs_sig_2024'] = int((LINK.p_2024 < .05).sum())
for a, v in (('trstplc','v_power'),('euftf','v_universalism'),('trstplc','v_security'),('lrscale','v_tradition'),('trstprl','v_conformity')):
    r = LINK[(LINK.attitude==a)&(LINK.value==v)].iloc[0]
    HEAD[f'link_{v}_{a}_beta2013'] = float(r.beta_2013); HEAD[f'link_{v}_{a}_beta2022'] = float(r.beta_2022); HEAD[f'link_{v}_{a}_beta2024'] = float(r.beta_2024); HEAD[f'link_{v}_{a}_p_eq'] = float(r.p_equal_slopes)
link_tab = LINK.assign(**{'β 2013': LINK.beta_2013.round(2).astype(str)+LINK.p_2013.map(stars),
                          'β 2022': LINK.beta_2022.round(2).astype(str)+LINK.p_2022.map(stars),
                          'β 2024': LINK.beta_2024.round(2).astype(str)+LINK.p_2024.map(stars),
                          'p рівності': LINK.p_equal_slopes.round(3)})[['att_label','val_label','n','β 2013','β 2022','β 2024','p рівності']]
link_tab.columns = ['Установка','Цінність','n','β 2013','β 2022','β 2024','p рівності нахилів']
to_tex(link_tab, OUT+'/values_politics_link.tex', 'Стандартизований зв\'язок цінність→установка за хвилями (зважено; контроль: вік, стать, освіта; кластерні SE за областю)', 'tab:link')

# (b) oblast level: Δ values 2013→2022 vs. Δ attitude 2013→2022
ob_rows = []
g6 = ESS[ESS.wave=='R6']; g10 = ESS[ESS.wave=='R10']
obl = sorted(set(g6.oblast.dropna()) & set(g10.oblast.dropna()))
def obl_delta(col):
    out = {}
    for o in obl:
        a = g6[g6.oblast==o][[col,'w_any']].dropna(); b = g10[g10.oblast==o][[col,'w_any']].dropna()
        if len(a) >= 20 and len(b) >= 20: out[o] = (wmean(b[col], b.w_any) - wmean(a[col], a.w_any), min(len(a), len(b)))
    return out
for a in ['trstplc','trstprl','trstlgl','stfdem','euftf','lrscale']:
    da = obl_delta(a)
    for v in VALUES:
        dv = obl_delta(v); common_o = sorted(set(da) & set(dv))
        x = np.array([dv[o][0] for o in common_o]); y_ = np.array([da[o][0] for o in common_o]); n_o = len(common_o)
        r, p = stats.pearsonr(x, y_) if n_o > 3 else (np.nan, np.nan)
        rs, ps = stats.spearmanr(x, y_) if n_o > 3 else (np.nan, np.nan)
        ob_rows.append(dict(attitude=a, att_label=PLAB[a], value=v, val_label=VLAB[v], n_oblasts=n_o, pearson_r=r, p=p, spearman_rho=rs, p_spearman=ps))
OBL = pd.DataFrame(ob_rows); OBL.to_csv(OUT+'/values_politics_oblast.csv', index=False)
HEAD['oblast_n_used'] = int(OBL.n_oblasts.max())
HEAD['oblast_r_power_trstplc'] = float(OBL.query("attitude=='trstplc' and value=='v_power'").pearson_r.iloc[0])
HEAD['oblast_p_power_trstplc'] = float(OBL.query("attitude=='trstplc' and value=='v_power'").p.iloc[0])
HEAD['oblast_r_universalism_euftf'] = float(OBL.query("attitude=='euftf' and value=='v_universalism'").pearson_r.iloc[0])
HEAD['oblast_p_universalism_euftf'] = float(OBL.query("attitude=='euftf' and value=='v_universalism'").p.iloc[0])
HEAD['oblast_pairs_sig_05'] = int((OBL.p < .05).sum()); HEAD['oblast_pairs_total'] = int(len(OBL))

# (c) placebo: rank of absolute shifts
ptv = PT[PT.weighted & PT['var'].isin(VALUES)].set_index('var')
HEAD['placebo_rank_hedonism_abs_d1'] = int(ptv.d1_d.abs().rank(ascending=False)['v_hedonism'])
HEAD['placebo_rank_stimulation_abs_d1'] = int(ptv.d1_d.abs().rank(ascending=False)['v_stimulation'])
HEAD['stimulation_d1_d_weighted'] = float(ptv.loc['v_stimulation','d1_d']); HEAD['stimulation_d1_p_weighted'] = float(ptv.loc['v_stimulation','d1_p'])
HEAD['hedonism_d1_d_weighted'] = float(ptv.loc['v_hedonism','d1_d']); HEAD['hedonism_d1_p_weighted'] = float(ptv.loc['v_hedonism','d1_p'])

# ============ A4. MDE ============
mde_rows = []
for y in VALUES+HO:
    for per, (wa, wb) in (('2013→2022', ('R6','R10')), ('2022→2024', ('R10','R11'))):
        a = ESS[(ESS.wave==wa)][[y,'w_any']].dropna(); b = ESS[(ESS.wave==wb)][[y,'w_any']].dropna()
        n1, n2 = len(a), len(b); ne1, ne2 = kish_n(a.w_any), kish_n(b.w_any)
        k = stats.norm.ppf(.975) + stats.norm.ppf(.80)
        mde_d = k*np.sqrt(1/n1 + 1/n2); mde_d_w = k*np.sqrt(1/ne1 + 1/ne2)
        mde_rows.append(dict(var=y, label=VLAB[y], period=per, n1=n1, n2=n2, neff1=ne1, neff2=ne2, sd=SD[y],
                             mde_d_unweighted=mde_d, mde_raw_unweighted=mde_d*SD[y], mde_d_weighted=mde_d_w, mde_raw_weighted=mde_d_w*SD[y],
                             observed_d=float(ptv.loc[y,'d1_d'] if per=='2013→2022' else ptv.loc[y,'d2_d']) if y in ptv.index else np.nan))
MDE = pd.DataFrame(mde_rows); MDE.to_csv(OUT+'/mde.csv', index=False)
m2 = MDE[MDE.period=='2022→2024']
HEAD['mde_d_2022_24_unweighted_min'] = float(m2.mde_d_unweighted.min()); HEAD['mde_d_2022_24_unweighted_max'] = float(m2.mde_d_unweighted.max())
HEAD['mde_d_2022_24_weighted_max'] = float(m2.mde_d_weighted.max())
HEAD['max_abs_observed_d_2022_24'] = float(m2.observed_d.abs().max())
HEAD['neff_R11_rake_min'] = float(m2.neff2.min()); HEAD['neff_R10_min'] = float(m2.neff1.min())
mde_tab = MDE[MDE.period=='2022→2024'][['label','n1','n2','neff1','neff2','mde_d_unweighted','mde_d_weighted','mde_raw_weighted','observed_d']].copy()
mde_tab.columns = ['Цінність','n 2022','n 2024','n_eff 2022','n_eff 2024','MDE d (незваж.)','MDE d (зваж.)','MDE сирі бали (зваж.)','Спостережене d']
to_tex(mde_tab, OUT+'/mde.tex', 'Мінімально виявлюваний ефект (α=0,05, потужність 0,80) для порівняння 01/2022→2024', 'tab:mde')

json.dump(HEAD, open(HAND+'/headline_A.json','w'), ensure_ascii=False, indent=1)
print(json.dumps({k: (round(v,3) if isinstance(v,float) else v) for k,v in HEAD.items()}, ensure_ascii=False, indent=0))
