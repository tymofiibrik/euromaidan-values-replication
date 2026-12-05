# -*- coding: utf-8 -*-
"""Part B: LIWS panel (w1 = 01–02/2022, w2 = 08–10/2022) versus aggregated ESS R10→R11.
Run after political_panel.py (uses ESS, liws, w1, the wmean/to_tex/stars functions, HEAD)."""
COMMON = ['trstep','trstun','trstprl','trstlgl','trstplc','trstplt','trstprt','pplfair','pplhlp',
          'stflife','stfeco','stfgov','stfdem','happy','rlgdgr','pray','rlgatnd','atchctr']
CLAB = {'trstep':'Довіра: Європарламент','trstun':'Довіра: ООН','trstprl':'Довіра: парламент','trstlgl':'Довіра: суди',
        'trstplc':'Довіра: поліція','trstplt':'Довіра: політики','trstprt':'Довіра: партії','pplfair':'Люди чесні',
        'pplhlp':'Люди допомагають','stflife':'Задоволеність життям','stfeco':'Задоволеність економікою',
        'stfgov':'Задоволеність урядом','stfdem':'Задоволеність демократією','happy':'Щастя','rlgdgr':'Релігійність',
        'pray':'Молитва (1–7)','rlgatnd':'Відвідування служб (1–7)','atchctr':'Прив\'язаність до України'}
SCALE = {c: (1,7) if c in ('pray','rlgatnd') else (0,10) for c in COMMON}

def wmean_se(x, w):
    """weighted mean and SE (linearization, Kish)"""
    m = x.notna() & w.notna(); x, w = x[m].values, w[m].values
    mu = np.average(x, weights=w); n = len(x)
    se = np.sqrt(np.sum((w*(x-mu))**2)) / w.sum() * np.sqrt(n/(n-1))
    return mu, se, n

# ---- (a) aggregated ESS R10 -> R11, weighted w_any, common23 ----
E10 = ESS[ESS.wave=='R10']; E11 = ESS[ESS.wave=='R11']
# ---- (b) LIWS w1 (all 1531, unweighted) -> w2 (595, IPW) ----
# ---- (c) within-person w1 -> w2 (paired, IPW) ----
L = liws.copy(); L['ipw'] = L.ipw.fillna(L.ipw.median())
rows = []
for c in COMMON:
    sd_pool = pd.concat([E10[c], E11[c], w1[c]]).std()
    m10, se10, n10 = wmean_se(E10[c], E10.w_any); m11, se11, n11 = wmean_se(E11[c], E11.w_any)
    dA = m11 - m10; seA = np.sqrt(se10**2 + se11**2); pA = 2*(1-stats.norm.cdf(abs(dA/seA)))
    mw1 = w1[c].mean(); sew1 = w1[c].std()/np.sqrt(w1[c].notna().sum()); nw1 = int(w1[c].notna().sum())
    mw2, sew2, nw2 = wmean_se(L[c+'_w2'], L.ipw)
    mw2_raw = L[c+'_w2'].mean()
    dB = mw2 - mw1; seB = np.sqrt(sew1**2 + sew2**2); pB = 2*(1-stats.norm.cdf(abs(dB/seB)))
    m_stay_w1 = L[c+'_w1'].mean()                     # w1-mean of those who stayed (unweighted)
    pr = L[[c+'_w1', c+'_w2','ipw']].dropna(); diff = pr[c+'_w2'] - pr[c+'_w1']
    dC, seC, nC = wmean_se(diff, pr.ipw); pC = 2*(1-stats.norm.cdf(abs(dC/seC)))
    dC_unw = diff.mean(); tC = stats.ttest_rel(pr[c+'_w2'], pr[c+'_w1'])
    up = np.average(diff > 0, weights=pr.ipw); down = np.average(diff < 0, weights=pr.ipw); same = np.average(diff == 0, weights=pr.ipw)
    rows.append(dict(var=c, label=CLAB[c], scale=f'{SCALE[c][0]}–{SCALE[c][1]}', sd_pooled=sd_pool,
        ess_m2022=m10, ess_m2024=m11, ess_n2022=n10, ess_n2024=n11, ess_delta=dA, ess_se=seA, ess_p=pA, ess_d=dA/sd_pool,
        liws_w1_all_mean=mw1, liws_w1_stayers_mean=m_stay_w1, liws_w2_ipw_mean=mw2, liws_w2_raw_mean=mw2_raw, liws_n_w1=nw1, liws_n_w2=nw2,
        liws_agg_delta=dB, liws_agg_se=seB, liws_agg_p=pB, liws_agg_d=dB/sd_pool,
        panel_n=nC, panel_delta_ipw=dC, panel_se=seC, panel_p=pC, panel_d=dC/sd_pool, panel_delta_unweighted=dC_unw, panel_p_unweighted=tC.pvalue,
        panel_median=float(diff.median()), share_up=up, share_down=down, share_same=same,
        attrition_gap_w1=m_stay_w1 - mw1))
PA = pd.DataFrame(rows)

def interp(r):
    sA, sB, sC = r.ess_p < .05, r.liws_agg_p < .05, r.panel_p < .05
    sameAC = np.sign(r.ess_delta) == np.sign(r.panel_delta_ipw)
    if sC and sA and sameAC:
        ratio = r.ess_delta / r.panel_delta_ipw
        return f'реальна внутрішньоособова зміна; до 2024 зберігається {"повністю" if ratio >= 0.75 else "частково"} (ESS = {100*ratio:.0f}% панельної)'
    if sC and sB and not sA: return 'реальна зміна у 2022 (панель і LIWS-агрегат), не видно в ESS 2024: відкат або компенсація композицією/вікном'
    if sC and not sA: return 'внутрішньоособова зміна є, крос-секція 2024 — ні: відкат до 2024 або компенсація композицією'
    if sA and not sC: return 'агрегована зміна без панельної: композиція/вибуття/різні вікна'
    if not sA and not sC: return 'стабільність за обома джерелами'
    return 'зміна протилежного знаку: різні вікна (10/2022 vs 2024)'
PA['interpretation'] = PA.apply(interp, axis=1)
PA.to_csv(OUT+'/panel_vs_aggregate.csv', index=False)
pa_tab = pd.DataFrame({'Змінна': PA.label, 'Шкала': PA.scale,
    'ESS 01/2022→2024 Δ': PA.ess_delta.round(2).astype(str) + PA.ess_p.map(stars),
    'LIWS агрег. w1→w2 Δ': PA.liws_agg_delta.round(2).astype(str) + PA.liws_agg_p.map(stars),
    'Панель w1→w2 Δ (IPW)': PA.panel_delta_ipw.round(2).astype(str) + PA.panel_p.map(stars),
    'Медіана Δ': PA.panel_median.round(1), '% зросли': (100*PA.share_up).round(0).astype(int), '% впали': (100*PA.share_down).round(0).astype(int),
    'Інтерпретація': PA.interpretation})
pa_tab.to_csv(OUT+'/panel_vs_aggregate_compact.csv', index=False)
to_tex(pa_tab.drop(columns=['Інтерпретація']), OUT+'/panel_vs_aggregate.tex',
       'Агреговані проти панельних оцінок зміни: ESS R10→R11 (зважено), LIWS w1 (усі)→w2 (IPW), внутрішньоособова зміна на 595 (IPW)', 'tab:panel')

HEAD['panel_vars_total'] = int(len(PA))
HEAD['panel_sig_within_05'] = int((PA.panel_p < .05).sum()); HEAD['ess_sig_2022_24_05'] = int((PA.ess_p < .05).sum())
HEAD['n_real_and_persist'] = int(PA.interpretation.str.startswith('реальна внутрішньоособова').sum())
HEAD['n_real_persist_full'] = int(PA.interpretation.str.contains('повністю').sum())
HEAD['n_opposite_sign'] = int(PA.interpretation.str.startswith('зміна протилежного').sum())
HEAD['n_panel_only'] = int(PA.interpretation.str.contains('крос-секція 2024 — ні|не видно в ESS').sum())
HEAD['n_agg_only'] = int(PA.interpretation.str.startswith('агрегована').sum())
HEAD['n_stable_both'] = int(PA.interpretation.str.startswith('стабільність').sum())
for c in ['trstprl','trstplc','trstlgl','trstep','trstun','stfdem','stfgov','atchctr','happy','rlgdgr','pplhlp','pplfair']:
    r = PA.set_index('var').loc[c]
    HEAD[f'panel_{c}_within_delta'] = float(r.panel_delta_ipw); HEAD[f'panel_{c}_within_p'] = float(r.panel_p)
    HEAD[f'panel_{c}_ess_delta_2022_24'] = float(r.ess_delta); HEAD[f'panel_{c}_ess_p'] = float(r.ess_p)
    HEAD[f'panel_{c}_share_up'] = float(r.share_up)
HEAD['attrition_gap_w1_max_abs'] = float(PA.attrition_gap_w1.abs().max())
HEAD['attrition_gap_w1_trstprl'] = float(PA.set_index('var').loc['trstprl','attrition_gap_w1'])
HEAD['panel_n_min'] = int(PA.panel_n.min()); HEAD['panel_n_max'] = int(PA.panel_n.max())

# ---- B3. Heterogeneity of within-person change ----
# Schwartz values in w1 (MRAT-centred reversed items), as in ESS
items = L[ALLITEMS].where((L[ALLITEMS]>=1)&(L[ALLITEMS]<=6))
rev = 7 - items; L['mrat_w1'] = rev.mean(axis=1)
for v, its in ITEMS.items(): L['w1_'+v] = rev[its].mean(axis=1) - L.mrat_w1
L['w1_ho_conservation'] = L[['w1_v_security','w1_v_conformity','w1_v_tradition']].mean(axis=1)
L['w1_ho_openness'] = L[['w1_v_selfdirection','w1_v_stimulation','w1_v_hedonism']].mean(axis=1)
L['w1_ho_selftransc'] = L[['w1_v_universalism','w1_v_benevolence']].mean(axis=1)
L['w1_ho_selfenh'] = L[['w1_v_achievement','w1_v_power']].mean(axis=1)
# verify the formula against ESS R10 (v_* is stored there)
chk = ESS[ESS.wave=='R10']; chk_rev = 7 - chk[ALLITEMS].where((chk[ALLITEMS]>=1)&(chk[ALLITEMS]<=6)); chk_mr = chk_rev.mean(axis=1)
HEAD['schwartz_formula_check_corr_power'] = float(np.corrcoef((chk_rev[ITEMS['v_power']].mean(axis=1) - chk_mr).fillna(0), chk.v_power.fillna(0))[0,1])

L['inst_trust_w1'] = L[['trstprl_w1','trstlgl_w1','trstplc_w1','trstplt_w1','trstprt_w1']].mean(axis=1)
L['inst_trust_w2'] = L[['trstprl_w2','trstlgl_w2','trstplc_w2','trstplt_w2','trstprt_w2']].mean(axis=1)
L['age10'] = L.age/10
L['edu3'] = pd.Categorical(L.edu3, ['середня і нижче','середня спец.','вища'])
L['macro'] = pd.Categorical(L.macro, REG); L['domicil3'] = pd.Categorical(L.domicil3, ['село','мале місто','велике місто'])
# 4 dimensions are MRAT-centred and nearly linearly dependent -> two bipolar Schwartz axes
L['w1_cons_open'] = L.w1_ho_conservation - L.w1_ho_openness      # saving (+) versus openness (-)
L['w1_st_se'] = L.w1_ho_selftransc - L.w1_ho_selfenh             # self-transcendence (+) versus self-enhancement (-)
for v in ['w1_cons_open','w1_st_se','w1_v_security','w1_v_conformity','inst_trust_w1','stflife_w1']:
    L['z_'+v] = (L[v]-L[v].mean())/L[v].std()
OUTS = ['inst_trust','trstprl','trstplc','trstlgl','trstep','trstun','stfdem','stfgov','atchctr']
het_rows = []; het_models = {}
spec_main = ' ~ age10 + female + C(edu3) + C(domicil3) + C(macro) + moved_any + z_w1_cons_open + z_w1_st_se + z_inst_trust_w1'
spec_lagdv = spec_main + ' + y_w1'
for o in OUTS:
    d = L.copy(); d['dy'] = d[o+'_w2'] - d[o+'_w1']; d['y_w1'] = d[o+'_w1']
    need = ['dy','y_w1','age10','female','edu3','domicil3','macro','moved_any','z_w1_cons_open','z_w1_st_se','z_inst_trust_w1','ipw','oblast']
    d = d.dropna(subset=need)
    for spec_name, spec in (('FD', spec_main), ('FD+baseline', spec_lagdv)):
        mod = smf.wls('dy' + spec, d, weights=d.ipw).fit(cov_type='cluster', cov_kwds={'groups': d.oblast})
        het_models[(o, spec_name)] = mod
        for term in mod.params.index:
            if term == 'Intercept': continue
            het_rows.append(dict(outcome=o, outcome_label=('Індекс інституційної довіри (5 інститутів)' if o=='inst_trust' else CLAB[o]), spec=spec_name, n=int(mod.nobs),
                                 term=term, beta=mod.params[term], se=mod.bse[term], p=mod.pvalues[term], r2=mod.rsquared))
HET = pd.DataFrame(het_rows); HET.to_csv(OUT+'/panel_heterogeneity.csv', index=False)
TLAB = {'age10':'Вік (10 років)','female':'Жінка','C(edu3)[T.середня спец.]':'Освіта: середня спец.','C(edu3)[T.вища]':'Освіта: вища',
        'C(domicil3)[T.мале місто]':'Мале місто','C(domicil3)[T.велике місто]':'Велике місто','C(macro)[T.Центр]':'Центр','C(macro)[T.Південь]':'Південь',
        'C(macro)[T.Схід]':'Схід','moved_any':'Переїхав після 24.02','z_w1_cons_open':'Збереження − відкритість w1 (z)','z_w1_st_se':'Самотрансц. − самозвеличення w1 (z)','z_inst_trust_w1':'Інституційна довіра w1 (z)','y_w1':'Базовий рівень y (w1)'}
hm = HET[HET.spec=='FD'].assign(cell=lambda x: x.beta.round(2).astype(str) + x.p.map(stars)).pivot(index='term', columns='outcome', values='cell')
hm = hm.reindex(list(TLAB)[:-1])[OUTS]; hm.index = [TLAB[t] for t in hm.index]
hm.columns = ['Інд. довіра','Парламент','Поліція','Суди','Європарл.','ООН','Демократія','Уряд','Прив\'язаність']
hm.insert(0, 'Предиктор (w1)', hm.index)
nrow = HET[HET.spec=='FD'].groupby('outcome').n.first().reindex(OUTS)
hm.loc[len(hm)] = ['n'] + [str(int(x)) for x in nrow.values]
hm.to_csv(OUT+'/panel_heterogeneity_compact.csv', index=False)
to_tex(hm, OUT+'/panel_heterogeneity.tex', 'Гетерогенність внутрішньоособової зміни w1→w2 (перші різниці, IPW, кластерні SE за областю; референції: середня і нижче освіта, село, Захід)', 'tab:panelhet')
fd = HET[HET.spec=='FD']
HEAD['het_consopen_inst_trust_beta'] = float(fd.query("outcome=='inst_trust' and term=='z_w1_cons_open'").beta.iloc[0])
HEAD['het_consopen_inst_trust_p'] = float(fd.query("outcome=='inst_trust' and term=='z_w1_cons_open'").p.iloc[0])
HEAD['het_stse_inst_trust_beta'] = float(fd.query("outcome=='inst_trust' and term=='z_w1_st_se'").beta.iloc[0])
HEAD['het_stse_inst_trust_p'] = float(fd.query("outcome=='inst_trust' and term=='z_w1_st_se'").p.iloc[0])
HEAD['het_consopen_min_p_any_outcome'] = float(fd[fd.term=='z_w1_cons_open'].p.min())
HEAD['het_stse_min_p_any_outcome'] = float(fd[fd.term=='z_w1_st_se'].p.min())
HEAD['het_east_trstprl_beta'] = float(fd.query("outcome=='trstprl' and term=='C(macro)[T.Схід]'").beta.iloc[0])
HEAD['het_east_trstprl_p'] = float(fd.query("outcome=='trstprl' and term=='C(macro)[T.Схід]'").p.iloc[0])
HEAD['het_south_trstun_beta'] = float(fd.query("outcome=='trstun' and term=='C(macro)[T.Південь]'").beta.iloc[0])
HEAD['het_edu_high_trstun_beta'] = float(fd.query("outcome=='trstun' and term=='C(edu3)[T.вища]'").beta.iloc[0])
HEAD['het_edu_high_trstun_p'] = float(fd.query("outcome=='trstun' and term=='C(edu3)[T.вища]'").p.iloc[0])
HEAD['het_age_stfdem_beta'] = float(fd.query("outcome=='stfdem' and term=='age10'").beta.iloc[0])
HEAD['het_age_stfdem_p'] = float(fd.query("outcome=='stfdem' and term=='age10'").p.iloc[0])
HEAD['het_trustw1_inst_trust_beta'] = float(fd.query("outcome=='inst_trust' and term=='z_inst_trust_w1'").beta.iloc[0])
HEAD['het_trustw1_inst_trust_p'] = float(fd.query("outcome=='inst_trust' and term=='z_inst_trust_w1'").p.iloc[0])
HEAD['het_age_inst_trust_beta'] = float(fd.query("outcome=='inst_trust' and term=='age10'").beta.iloc[0])
HEAD['het_age_inst_trust_p'] = float(fd.query("outcome=='inst_trust' and term=='age10'").p.iloc[0])
HEAD['het_moved_inst_trust_beta'] = float(fd.query("outcome=='inst_trust' and term=='moved_any'").beta.iloc[0])
HEAD['het_moved_inst_trust_p'] = float(fd.query("outcome=='inst_trust' and term=='moved_any'").p.iloc[0])
HEAD['het_east_inst_trust_beta'] = float(fd.query("outcome=='inst_trust' and term=='C(macro)[T.Схід]'").beta.iloc[0])
HEAD['het_east_inst_trust_p'] = float(fd.query("outcome=='inst_trust' and term=='C(macro)[T.Схід]'").p.iloc[0])
HEAD['het_n_value_terms_sig_05_FD'] = int(((fd.term.str.startswith('z_w1_')) & (fd.p < .05)).sum()); HEAD['het_n_value_terms_total_FD'] = int(fd.term.str.startswith('z_w1_').sum())
HEAD['het_inst_trust_n'] = int(nrow['inst_trust']); HEAD['het_inst_trust_r2_FD'] = float(fd[fd.outcome=='inst_trust'].r2.iloc[0])
# panel-wave change in the institutional trust index
pr = L[['inst_trust_w1','inst_trust_w2','ipw']].dropna(); dI, seI, nI = wmean_se(pr.inst_trust_w2 - pr.inst_trust_w1, pr.ipw)
HEAD['panel_inst_trust_within_delta'] = float(dI); HEAD['panel_inst_trust_within_se'] = float(seI)

# data for cross-checking with R
L.to_csv(HAND+'/liws_prepared.csv', index=False)
ESS.to_csv(HAND+'/ess_common23.csv', index=False)
json.dump(HEAD, open(HAND+'/headline_AB.json','w'), ensure_ascii=False, indent=1)
print(pa_tab.drop(columns=['Інтерпретація']).to_string())
print(PA[['label','interpretation']].to_string())
print(hm.to_string())
print({k: round(v,3) if isinstance(v,float) else v for k, v in HEAD.items() if k.startswith(('panel_','het_','n_','attrition','schwartz','ess_sig'))})
