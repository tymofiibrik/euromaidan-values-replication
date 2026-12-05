# -*- coding: utf-8 -*-
"""Direction "Displacement": displaced vs non-displaced (ESS R11 2024), the contribution of displacement to the aggregated change, territorial sensitivity, LIWS panel (w1→w2). All numbers in the text of the article are taken from the CSV that this script creates."""
import pandas as pd, numpy as np, statsmodels.api as sm, statsmodels.formula.api as smf, json, os, sys
sys.path.insert(0, 'code'); import wscheme; OUT = wscheme.OUT; HAND = wscheme.HAND
from scipy import stats

P = 'data/'  # relative to article_A_values/analysis (was: artifact store path)
F_ESS  = P + 'values_harmonized_2013_2022_2024.csv'
F_LIWS = P + 'liws_panel_harmonized.csv'


df   = wscheme.apply(pd.read_csv(F_ESS, low_memory=False))   # w_any = official design weight in 2024 (main) or raking (sensitivity)
liws = pd.read_csv(F_LIWS)

VALS = ['v_conformity','v_tradition','v_security','v_benevolence','v_universalism',
        'v_selfdirection','v_stimulation','v_hedonism','v_achievement','v_power']
HO   = ['ho_conservation','ho_openness','ho_selftransc','ho_selfenh']
ATT  = ['euftf','trstep','trstun','trstprl','trstplt','trstlgl','trstplc','ppltrst','pplfair','pplhlp',
        'stfdem','stfgov','stfeco','stflife','happy','lrscale','rlgdgr','gincdif','freehms','imwbcnt','atchctr']
LAB = {'v_conformity':'Конформність','v_tradition':'Традиція','v_security':'Безпека','v_benevolence':'Доброзичливість',
       'v_universalism':'Універсалізм','v_selfdirection':'Самостійність','v_stimulation':'Стимуляція','v_hedonism':'Гедонізм',
       'v_achievement':'Досягнення','v_power':'Влада','ho_conservation':'Збереження','ho_openness':'Відкритість змінам',
       'ho_selftransc':'Самотрансцендентність','ho_selfenh':'Самозвеличення',
       'euftf':'Підтримка євроінтеграції (0–10)','trstep':'Довіра до Європарламенту','trstun':'Довіра до ООН',
       'trstprl':'Довіра до ВР','trstplt':'Довіра до політиків','trstlgl':'Довіра до судів','trstplc':'Довіра до поліції',
       'ppltrst':'Міжособистісна довіра','pplfair':'Люди чесні','pplhlp':'Люди допомагають','stfdem':'Задов. демократією',
       'stfgov':'Задов. урядом','stfeco':'Задов. економікою','stflife':'Задов. життям','happy':'Щастя','lrscale':'Ліво–право',
       'rlgdgr':'Релігійність','gincdif':'Уряд має зменшувати нерівність (1–5, нижче = згода)',
       'freehms':'Свобода геїв/лесбійок (1–5, нижче = толерантніше)','imwbcnt':'Імігранти роблять країну кращою','atchctr':'Прив’язаність до України'}
GROUP = {**{v:'Цінність' for v in VALS}, **{v:'Вимір' for v in HO}, **{v:'Установка' for v in ATT}}

def wmean(x, w):
    m = x.notna() & w.notna()
    return np.average(x[m], weights=w[m]) if m.sum() else np.nan
def wsd(x, w):
    m = x.notna() & w.notna()
    if m.sum() < 2: return np.nan
    mu = np.average(x[m], weights=w[m])
    return np.sqrt(np.average((x[m]-mu)**2, weights=w[m]))
def cohen_d(a, b):
    a, b = a.dropna(), b.dropna()
    if len(a) < 2 or len(b) < 2: return np.nan
    sp = np.sqrt(((len(a)-1)*a.var(ddof=1)+(len(b)-1)*b.var(ddof=1))/(len(a)+len(b)-2))
    return (a.mean()-b.mean())/sp
def wcohen_d(x1, w1, x0, w0):
    sp = np.sqrt((wsd(x1, w1)**2 + wsd(x0, w0)**2)/2)
    return (wmean(x1, w1)-wmean(x0, w0))/sp

# ---------------------------------------------------------------- 1. Displaced vs non-displaced (R11)
r11 = df[(df.wave=='R11') & df.displaced.notna()].copy()
r11['age2'] = r11.age**2
CTRL = 'age + age2 + female + C(edu3) + C(domicil3) + employed'
rows = []
for v in VALS+HO+ATT:
    d1, d0 = r11.loc[r11.displaced==1, v], r11.loc[r11.displaced==0, v]
    sd_all = r11[v].std(ddof=1)
    t = stats.ttest_ind(d1.dropna(), d0.dropna(), equal_var=False)
    rec = dict(var=v, label=LAB[v], group=GROUP[v], n_displaced=int(d1.notna().sum()), n_stayers=int(d0.notna().sum()),
               mean_displaced=d1.mean(), mean_stayers=d0.mean(), diff_raw=d1.mean()-d0.mean(), d_raw=cohen_d(d1, d0), p_raw=t.pvalue,
               mean_displaced_w=wmean(d1, r11.loc[r11.displaced==1,'w_any']), mean_stayers_w=wmean(d0, r11.loc[r11.displaced==0,'w_any']))
    rec['diff_w'] = rec['mean_displaced_w']-rec['mean_stayers_w']
    sub = r11[[v,'displaced','age','age2','female','edu3','domicil3','employed','macro_origin','macro','oblast']].dropna()
    m1 = smf.ols(f'{v} ~ displaced + {CTRL}', sub).fit(cov_type='HC3')
    m2 = smf.ols(f'{v} ~ displaced + {CTRL} + C(macro_origin)', sub).fit(cov_type='HC3')
    m3 = smf.ols(f'{v} ~ displaced + {CTRL} + C(macro)', sub).fit(cov_type='HC3')   # control of the current region (for comparison)
    for k, m in [('adj', m1), ('adj_origin', m2), ('adj_current', m3)]:
        rec[f'b_{k}'] = m.params['displaced']; rec[f'se_{k}'] = m.bse['displaced']; rec[f'p_{k}'] = m.pvalues['displaced']
        rec[f'beta_{k}'] = m.params['displaced']/sd_all
    rec['n_model'] = int(m1.nobs); rec['sd_all'] = sd_all
    rows.append(rec)
disp = pd.DataFrame(rows)
disp.to_csv(OUT+'/displaced_vs_stayers.csv', index=False)

# displaced population group
comp = {}
comp['n_displaced'] = int((r11.displaced==1).sum()); comp['n_stayers'] = int((r11.displaced==0).sum())
comp['share_displaced_unw'] = float(r11.displaced.mean()); comp['share_displaced_w'] = float(wmean(r11.displaced, r11.w_any))
comp['origin_macro'] = r11[r11.displaced==1].macro_origin.value_counts().to_dict()
comp['current_macro'] = r11[r11.displaced==1].macro.value_counts().to_dict()
comp['origin_oblast_top'] = r11[r11.displaced==1].oblast_origin.value_counts().head(6).to_dict()
comp['same_macro_share'] = float((r11[r11.displaced==1].macro==r11[r11.displaced==1].macro_origin).mean())
for k in ['age','female','employed','eduyrs']:
    comp[f'{k}_displaced'] = float(r11.loc[r11.displaced==1, k].mean()); comp[f'{k}_stayers'] = float(r11.loc[r11.displaced==0, k].mean())
comp['higher_edu_displaced'] = float((r11.loc[r11.displaced==1,'edu3']=='вища').mean()); comp['higher_edu_stayers'] = float((r11.loc[r11.displaced==0,'edu3']=='вища').mean())
comp['bigcity_displaced'] = float((r11.loc[r11.displaced==1,'domicil3']=='велике місто').mean()); comp['bigcity_stayers'] = float((r11.loc[r11.displaced==0,'domicil3']=='велике місто').mean())

# ---------------------------------------------------------------- 2. Displacement contribution to the aggregate change
def wave_mean(sub, v, w='w_any'): return wmean(sub[v], sub[w])
r6, r10 = df[df.wave=='R6'], df[df.wave=='R10']
r11_all = df[df.wave=='R11']; r11_nd = df[(df.wave=='R11') & (df.displaced!=1)]
rows = []
for v in VALS+HO+ATT:
    m6, m10 = wave_mean(r6, v), wave_mean(r10, v)
    m11a, m11n = wave_mean(r11_all, v), wave_mean(r11_nd, v)
    m6c = wave_mean(r6[r6.common23==1], v)
    rows.append(dict(var=v, label=LAB[v], group=GROUP[v], m2013=m6, m2013_c23=m6c, m2022=m10, m2024_all=m11a, m2024_nodisp=m11n,
                     d_2224_all=wcohen_d(r11_all[v], r11_all.w_any, r10[v], r10.w_any), d_2224_nodisp=wcohen_d(r11_nd[v], r11_nd.w_any, r10[v], r10.w_any),
                     d_1324_all=wcohen_d(r11_all[v], r11_all.w_any, r6[v], r6.w_any), d_1324_nodisp=wcohen_d(r11_nd[v], r11_nd.w_any, r6[v], r6.w_any),
                     diff_m2024_excl_disp=m11n-m11a))
excl = pd.DataFrame(rows)
excl['share_of_change_1324_due_disp'] = (excl.m2024_all-excl.m2024_nodisp)/(excl.m2024_all-excl.m2013)
excl.to_csv(OUT+'/displacement_exclusion.csv', index=False)

# (b) 2024 regional means: current region vs region of origin
rows = []
for v in VALS+HO+['euftf','trstun','trstplc','atchctr']:
    for mac in ['Захід','Центр','Південь','Схід']:
        cur = r11_all[r11_all.macro==mac]; org = r11_all[r11_all.macro_origin==mac]
        rows.append(dict(var=v, label=LAB[v], macro=mac, n_current=int(cur[v].notna().sum()), n_origin=int(org[v].notna().sum()),
                         mean_current=wmean(cur[v], cur.w_any), mean_origin=wmean(org[v], org.w_any), sd_all=r11_all[v].std()))
reg = pd.DataFrame(rows); reg['delta'] = reg.mean_origin-reg.mean_current; reg['delta_sd'] = reg.delta/reg.sd_all
reg.to_csv(OUT+'/regional_means_origin_vs_current.csv', index=False)
# does the regional ranking change between waves
rank_change = []
for v, g in reg.groupby('var'):
    rc = g.set_index('macro'); rank_change.append(dict(var=v, rank_current=' > '.join(rc.mean_current.sort_values(ascending=False).index),
                                                       rank_origin=' > '.join(rc.mean_origin.sort_values(ascending=False).index),
                                                       same_rank=rc.mean_current.rank().equals(rc.mean_origin.rank()), max_abs_delta_sd=g.delta_sd.abs().max(),
                                                       range_current=rc.mean_current.max()-rc.mean_current.min(), range_origin=rc.mean_origin.max()-rc.mean_origin.min()))
rank_change = pd.DataFrame(rank_change); rank_change.to_csv(OUT+'/regional_rank_change.csv', index=False)

# (c) bounding: what the mean of the absent part of the population (abroad + occupied territory) would have to be to cancel the change
# m_full = (1-s)*m_obs + s*m_miss = m_ref  =>  m_miss = (m_ref - (1-s)*m_obs)/s ; standardized gap (m_miss - m_obs)/sd = -d_obs/s
S_GRID = [0.10, 0.15, 0.20, 0.25, 0.30]
rows = []
r6c = r6[r6.common23==1]
for v in VALS+HO+['euftf','trstun','trstplc']:
    for ref, lab in [(r6c,'2013_c23'), (r10,'2022')]:
        d_obs = wcohen_d(r11_all[v], r11_all.w_any, ref[v], ref.w_any); m_ref = wave_mean(ref, v); m_obs = wave_mean(r11_all, v)
        sd = wsd(r11_all[v], r11_all.w_any)
        rec = dict(var=v, label=LAB[v], reference=lab, m_ref=m_ref, m_obs_2024=m_obs, d_obs=d_obs, sd_2024=sd)
        for s in S_GRID:
            rec[f'm_miss_s{int(s*100)}'] = (m_ref-(1-s)*m_obs)/s; rec[f'gap_sd_s{int(s*100)}'] = -d_obs/s
        rec['s_star_gap05'] = abs(d_obs)/0.5   # share of missing, at which a gap of 0.5 SD would suffice
        rec['s_star_gap03'] = abs(d_obs)/0.3
        rows.append(rec)
bound = pd.DataFrame(rows); bound.to_csv(OUT+'/bounding_missing_population.csv', index=False)

# ---------------------------------------------------------------- 3. Territorial sensitivity
SAMPLES = {'all': lambda d: d, 'common23': lambda d: d[d.common23==1],
           'no_zap_kher': lambda d: d[(d.common23==1) & ~d.oblast.isin(['Запорізька','Херсонська'])],
           'west_center': lambda d: d[d.macro.isin(['Захід','Центр'])]}
rows = []
for v in VALS+HO+ATT:
    for sname, f in SAMPLES.items():
        for weighted in [True, False]:
            a, b, c = f(r6), f(r10), f(r11_all)
            if weighted:
                m = [wave_mean(x, v) for x in (a, b, c)]
                d1322, d2224, d1324 = wcohen_d(b[v], b.w_any, a[v], a.w_any), wcohen_d(c[v], c.w_any, b[v], b.w_any), wcohen_d(c[v], c.w_any, a[v], a.w_any)
            else:
                m = [x[v].mean() for x in (a, b, c)]
                d1322, d2224, d1324 = cohen_d(b[v], a[v]), cohen_d(c[v], b[v]), cohen_d(c[v], a[v])
            def pw(x, y): return stats.ttest_ind(x.dropna(), y.dropna(), equal_var=False).pvalue if x.notna().sum() > 1 and y.notna().sum() > 1 else np.nan
            p1322, p2224, p1324 = pw(b[v], a[v]), pw(c[v], b[v]), pw(c[v], a[v])
            rows.append(dict(var=v, label=LAB[v], group=GROUP[v], sample=sname, weighted=weighted, n2013=int(a[v].notna().sum()), n2022=int(b[v].notna().sum()), n2024=int(c[v].notna().sum()),
                             m2013=m[0], m2022=m[1], m2024=m[2], d_1322=d1322, d_2224=d2224, d_1324=d1324, p_1322=p1322, p_2224=p2224, p_1324=p1324))
terr = pd.DataFrame(rows)
# share of the 2013→2024 change produced by Crimea/Donbas leaving the sample: (m2013_c23 - m2013_all)/(m2024 - m2013_all)
tw = terr[terr.weighted]
piv = tw.pivot(index='var', columns='sample', values=['m2013','m2024','d_1324'])
comp_part = piv[('m2013','common23')]-piv[('m2013','all')]
tot = piv[('m2024','all')]-piv[('m2013','all')]
share = pd.DataFrame({'var':piv.index, 'm2013_all':piv[('m2013','all')], 'm2013_c23':piv[('m2013','common23')], 'm2024':piv[('m2024','all')],
                      'change_1324_all':tot, 'composition_crimea_donbas':comp_part, 'share_composition':comp_part/tot,
                      'd_1324_all':piv[('d_1324','all')], 'd_1324_c23':piv[('d_1324','common23')]}).reset_index(drop=True)
share['label'] = share['var'].map(LAB); share['group'] = share['var'].map(GROUP)
# the same two quantities in SD of 2013 (weighted, all territory surveyed in 2013): used in Figure 5b of the English paper
_sd13 = {v: float(np.sqrt(np.average((r6[v].dropna() - np.average(r6[v].dropna(), weights=r6.w_any[r6[v].notna()])) ** 2, weights=r6.w_any[r6[v].notna()]))) if r6[v].notna().sum() > 1 else np.nan for v in share['var']}
share['comp_d'] = share.composition_crimea_donbas / share['var'].map(_sd13); share['tot_d'] = share.change_1324_all / share['var'].map(_sd13)
terr = terr.merge(share[['var','composition_crimea_donbas','share_composition']], on='var', how='left')
terr.to_csv(OUT+'/territory_sensitivity.csv', index=False); share.to_csv(OUT+'/territory_composition_share.csv', index=False)
# Crimea/Donbas in 2013 versus the rest — how much they differed
cd = r6[r6.common23==0]; rest = r6[r6.common23==1]
cdrows = [dict(var=v, label=LAB[v], mean_crimea_donbas=wmean(cd[v], cd.w_any), mean_rest=wmean(rest[v], rest.w_any), d=wcohen_d(cd[v], cd.w_any, rest[v], rest.w_any),
               p=stats.ttest_ind(cd[v].dropna(), rest[v].dropna(), equal_var=False).pvalue) for v in VALS+HO+ATT if v != 'atchctr']
cdtab = pd.DataFrame(cdrows); cdtab.to_csv(OUT+'/crimea_donbas_2013_vs_rest.csv', index=False)

# ---------------------------------------------------------------- 4. LIWS panel
L = liws.copy()
ATT_L = ['atchctr','trstep','trstun','trstprl','trstlgl','trstplc','trstplt','trstprt','pplfair','pplhlp','stflife','stfeco','stfgov','stfdem','happy','rlgdgr','rlgatnd','pray','health']
for v in ATT_L: L[f'd_{v}'] = L[f'{v}_w2']-L[f'{v}_w1']
L['moved_internal'] = L.chngplr.isin([3]).astype(int)              # displaced in Ukraine (as of wave 2)
L['moved_abroad']   = L.chngplr.isin([6]).astype(int)              # abroad
L['moved_returned'] = L.chngplr.isin([2,4,5]).astype(int)          # moved away and came back
L['age2'] = L.age**2
L['dwar'] = L.dwarlst
# Schwartz values in w1 (MRAT, reverse-coded items; same procedure as in ESS)
ITEMS = {'v_conformity':['ipfrule','ipbhprp'],'v_tradition':['ipmodst','imptrad'],'v_security':['impsafe','ipstrgv'],'v_benevolence':['iphlppl','iplylfr'],
         'v_universalism':['ipeqopt','ipudrst','impenv'],'v_selfdirection':['ipcrtiv','impfree'],'v_stimulation':['impdiff','ipadvnt'],'v_hedonism':['ipgdtim','impfun'],
         'v_achievement':['ipshabt','ipsuces'],'v_power':['imprich','iprspot']}
allit = sum(ITEMS.values(), [])
rev = 7-L[allit]; mrat = rev.mean(axis=1)
for k, its in ITEMS.items(): L[k+'_w1'] = rev[its].mean(axis=1)-mrat
L['ho_conservation_w1'] = L[['v_conformity_w1','v_tradition_w1','v_security_w1']].mean(axis=1)
L['ho_openness_w1'] = L[['v_selfdirection_w1','v_stimulation_w1','v_hedonism_w1']].mean(axis=1)
L['ho_selftransc_w1'] = L[['v_benevolence_w1','v_universalism_w1']].mean(axis=1)
L['ho_selfenh_w1'] = L[['v_achievement_w1','v_power_w1']].mean(axis=1)
VALS_W1 = [k+'_w1' for k in list(ITEMS)] + ['ho_conservation_w1','ho_openness_w1','ho_selftransc_w1','ho_selfenh_w1']

CTRL_L = 'age + age2 + female + C(edu3) + C(domicil3) + C(macro)'
rows = []
for v in ATT_L:
    sub = L[[f'd_{v}', f'{v}_w1', 'moved_any','moved_internal','moved_abroad','moved_returned','expldh','expsfm','dwar','age','age2','female','edu3','domicil3','macro','ipw']].dropna()
    sd_d = sub[f'd_{v}'].std()
    mA = smf.wls(f'd_{v} ~ moved_any + {CTRL_L}', sub, weights=sub.ipw).fit(cov_type='HC3')
    mB = smf.wls(f'd_{v} ~ moved_internal + moved_abroad + moved_returned + expldh + expsfm + dwar + {CTRL_L}', sub, weights=sub.ipw).fit(cov_type='HC3')
    mC = smf.ols(f'd_{v} ~ moved_internal + moved_abroad + moved_returned + expldh + expsfm + dwar + {CTRL_L}', sub).fit(cov_type='HC3')  # unweighted
    rec = dict(var=v, label=LAB.get(v, v), n=int(mB.nobs), mean_change_all=wmean(sub[f'd_{v}'], sub.ipw), sd_change=sd_d,
               mean_change_stayers=sub.loc[sub.moved_any==0, f'd_{v}'].mean(), mean_change_movers=sub.loc[sub.moved_any==1, f'd_{v}'].mean(),
               b_moved_any=mA.params['moved_any'], se_moved_any=mA.bse['moved_any'], p_moved_any=mA.pvalues['moved_any'])
    for k in ['moved_internal','moved_abroad','moved_returned','expldh','expsfm','dwar']:
        rec[f'b_{k}'] = mB.params[k]; rec[f'se_{k}'] = mB.bse[k]; rec[f'p_{k}'] = mB.pvalues[k]; rec[f'b_{k}_unw'] = mC.params[k]
    rec['beta_moved_internal'] = rec['b_moved_internal']/sd_d; rec['beta_moved_abroad'] = rec['b_moved_abroad']/sd_d
    rows.append(rec)
lchg = pd.DataFrame(rows); lchg.to_csv(OUT+'/liws_moved_change.csv', index=False)

# selection: did future displaced respondents already differ in wave 1 (attitudes + Schwartz values)
rows = []
for v in [f'{a}_w1' for a in ATT_L] + VALS_W1:
    sub = L[[v,'moved_any','moved_internal','moved_abroad','moved_returned','age','age2','female','edu3','domicil3','macro','ipw']].dropna()
    m = smf.wls(f'{v} ~ moved_internal + moved_abroad + moved_returned + {CTRL_L}', sub, weights=sub.ipw).fit(cov_type='HC3')
    m0 = smf.wls(f'{v} ~ moved_any + {CTRL_L}', sub, weights=sub.ipw).fit(cov_type='HC3')
    t = stats.ttest_ind(sub.loc[sub.moved_any==1, v], sub.loc[sub.moved_any==0, v], equal_var=False)
    rows.append(dict(var=v, label=LAB.get(v.replace('_w1',''), v), n=int(m.nobs), mean_stayers=sub.loc[sub.moved_any==0, v].mean(), mean_movers=sub.loc[sub.moved_any==1, v].mean(),
                     d_raw=cohen_d(sub.loc[sub.moved_any==1, v], sub.loc[sub.moved_any==0, v]), p_raw=t.pvalue,
                     b_moved_any=m0.params['moved_any'], se_moved_any=m0.bse['moved_any'], p_moved_any=m0.pvalues['moved_any'],
                     b_internal=m.params['moved_internal'], p_internal=m.pvalues['moved_internal'], b_abroad=m.params['moved_abroad'], p_abroad=m.pvalues['moved_abroad'],
                     b_returned=m.params['moved_returned'], p_returned=m.pvalues['moved_returned']))
lsel = pd.DataFrame(rows); lsel.to_csv(OUT+'/liws_selection_w1.csv', index=False)
# direct check of dwarlst: correlation with the sum of events
L['exp_sum'] = L[['expdi','exple','expdph','expdmh','expsfm','expldh','expldp','expinj']].sum(axis=1)
dwar_corr = L[['dwar','exp_sum']].corr().iloc[0,1]
lcomp = dict(n_panel=int(len(L)), n_moved_any=int(L.moved_any.sum()), n_internal=int(L.moved_internal.sum()), n_abroad=int(L.moved_abroad.sum()), n_returned=int(L.moved_returned.sum()),
             dwar_corr_expsum=float(dwar_corr), dwar_mean=float(L.dwar.mean()), expldh_share=float(L.expldh.mean()), expsfm_share=float(L.expsfm.mean()))

json.dump(dict(comp=comp, lcomp=lcomp), open(HAND+'/displacement_meta.json','w'), ensure_ascii=False, indent=1, default=float)
print('done', disp.shape, excl.shape, terr.shape, lchg.shape, lsel.shape)
