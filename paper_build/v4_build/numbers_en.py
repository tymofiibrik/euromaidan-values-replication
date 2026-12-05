# All numbers used in the English manuscript are read from the replication package tables (analysis/output/*.csv,
# main specification = official ESS weights; analysis/output_raking/ = raking sensitivity).
# Nothing is re-estimated here; the only operations are selection, rounding and sign/percent formatting.
# Run from article_A_values/paper_en (it is exec'd by build/build_en.py).
import pandas as pd, numpy as np, json, glob, os
base='../analysis'
T={os.path.basename(f)[:-4]:pd.read_csv(f) for f in glob.glob(f'{base}/output/*.csv')}
D=T['table_descriptive_dynamics'].set_index('var')
BAL=pd.read_csv(f'{base}/output/table_sample_balance.csv',index_col=0)
INV=T['invariance_fit'].set_index('model'); INVP=T['invariance_partial_fit'].set_index('model'); LAT=T['latent_means_partial']
K=T['decomp_kob']; kw=K[K.weighting=='зважено'].set_index(['transition','outcome'])
DFL=T['decomp_dfl']; dw=DFL[DFL.weighting=='зважено'].set_index(['transition','outcome'])
CO=T['decomp_cohort']; cw=CO[CO.weighting=='зважено'].set_index(['transition','outcome'])
NI=T['decomp_kob_noincome']; ni=NI[NI.weighting=='зважено'].set_index(['transition','outcome'])
SL=T['decomp_kob_sensitivity_latent']; sl=SL[(SL.weighting=='зважено')&(SL.transition=='2013→2022')].set_index('outcome')
PT=T['period_test']; ptw=PT[PT.weighted==True].set_index('var'); ptu=PT[PT.weighted==False].set_index('var')
R=T['region_heterogeneity']; rw=R[R.weighted==True]
MDE=T['mde']
TC=T['territory_composition_share'].set_index('var'); TS=T['territory_sensitivity']; tsw=TS[TS.weighted==True]
CD=T['crimea_donbas_2013_vs_rest'].set_index('var')
B=T['bounding_missing_population']; B=B[B.reference=='2013_c23'].set_index('var')
DS=T['displaced_vs_stayers'].set_index('var'); DE=T['displacement_exclusion'].set_index('var'); RR=T['regional_rank_change']
PV=T['panel_vs_aggregate'].set_index('var'); PH=T['panel_heterogeneity']; LM=T['liws_moved_change'].set_index('var')
VL=T['values_politics_link']; VO=T['values_politics_oblast']; PL=T['placebo_raw_vs_centered']
VALS=['v_conformity','v_tradition','v_security','v_benevolence','v_universalism','v_selfdirection','v_stimulation','v_hedonism','v_achievement','v_power','ho_conservation','ho_openness','ho_selftransc','ho_selfenh']
V10=[v for v in VALS if v.startswith('v_')]
def sgn(x,k=2):
    s=f"{x:+.{k}f}"; return s.replace('-','−')
def num(x,k=2): return f"{x:.{k}f}".replace('-','−')
def pct(x): return f"{100*x:.0f}"
def pv(p):
    return 'p < 0.001' if p<0.001 else f"p = {p:.3f}" if (p<0.01 or 0.045<=p<0.055) else f"p = {p:.2f}"
N={}
# samples
N['N13'],N['N22'],N['N24']=[int(BAL.loc['n (common 23 regions)',c]) for c in ['R6','R10','R11']]
N['n13'],N['n22'],N['n24']=[int(D.loc['v_power',f'n{y}']) for y in (2013,2022,2024)]
N['edu13'],N['edu22'],N['edu24']=[pct(BAL.loc['higher education, weighted',c]) for c in ['R6','R10','R11']]
N['age13'],N['age24']=num(BAL.loc['age, unweighted','R6'],1),num(BAL.loc['age, unweighted','R11'],1)
# invariance
N['cfi_m']=num(INV.loc['metric','dCFI'],3); N['cfi_s']=num(INV.loc['scalar','dCFI'],3)
N['cfi_partial']=num(INVP.loc['partial_scalar','cfi.robust']-INVP.loc['metric','cfi.robust'],3)
N['lat_senh22']=num(LAT[(LAT.lhs=='senh')&(LAT.wave=='R10')].est.iloc[0],2); N['lat_senh24']=num(LAT[(LAT.lhs=='senh')&(LAT.wave=='R11')].est.iloc[0],2)
N['lat_open22']=sgn(LAT[(LAT.lhs=='open')&(LAT.wave=='R10')].est.iloc[0]); N['lat_stra22']=sgn(LAT[(LAT.lhs=='stra')&(LAT.wave=='R10')].est.iloc[0]); N['lat_cons22']=sgn(LAT[(LAT.lhs=='cons')&(LAT.wave=='R10')].est.iloc[0])
# descriptive d's
d=lambda v,a,b: D.loc[v,f'd_{a}_{b}']; p_=lambda v,a,b: D.loc[v,f'p_{a}_{b}']
for v in D.index:
    for a,b in [(2013,2022),(2022,2024),(2013,2024)]:
        N[f'd_{v}_{a}_{b}']=sgn(d(v,a,b)); N[f'dabs_{v}_{a}_{b}']=num(abs(d(v,a,b))); N[f'p_{v}_{a}_{b}']=pv(p_(v,a,b))
N['nsig1']=int((ptw.loc[VALS,'d1_p']<.05).sum()); N['nsig2']=int((ptw.loc[VALS,'d2_p']<.05).sum()); N['nsig_diff']=int((ptw.loc[VALS,'diff_p']<.05).sum())
N['nsig1_unw']=int((ptu.loc[VALS,'d1_p']<.05).sum())
N['power_d1']=num(ptw.loc['v_power','d1_d']); N['power_d2']=sgn(ptw.loc['v_power','d2_d']); N['power_diff_p']=pv(ptw.loc['v_power','diff_p'])
N['benev_p2_unw']=pv(ptu.loc['v_benevolence','d2_p'])
m2=MDE[MDE.period=='2022→2024']; m2=m2[m2['var'].isin(VALS)]
N['mde_w']=num(m2.mde_d_weighted.max()); N['mde_u']=num(m2.mde_d_unweighted.max()); N['maxobs2']=num(m2.observed_d.abs().max())
# KOB
r=kw.loc[('2013→2022','v_power')]; N['kob_pow_tot']=num(r.total,3); N['kob_pow_E2']=num(r.E2,3); N['kob_pow_lo']=num(r.E2_lo,3); N['kob_pow_hi']=num(r.E2_hi,3)
sub=kw.loc['2013→2022'].loc[VALS]; N['kob_max_sd']=num((sub.E2/sub.sd_2013).abs().max(),3); N['kob_max_sd2']=num((sub.E2/sub.sd_2013).abs().max(),2)
r=kw.loc[('2013→2022','ho_selfenh')]; N['kob_senh_tot']=num(r.total,3); N['kob_senh_E2']=num(r.E2,3)
r=kw.loc[('2013→2022','v_universalism')]; N['kob_uni_tot']=num(r.total,3); N['kob_uni_E2']=num(r.E2,3)
r=dw.loc[('2013→2022','v_power')]; N['dfl_pow']=num(r.composition,3)
r=dw.loc[('2013→2022','v_universalism')]; N['dfl_uni']=num(r.composition,3); N['dfl_uni_lo']=num(r.comp_lo,3); N['dfl_uni_hi']=num(r.comp_hi,3); N['dfl_uni_share']=pct(r.share_comp)
r=dw.loc[('2013→2022','v_hedonism')]; N['dfl_hed']=num(r.composition,3); N['dfl_hed_tot']=num(r.total,3)
for v,k in [('trstplc','plc'),]:
    r=kw.loc[('2013→2022',v)]; N[f'kob_{k}_E2']=num(r.E2,3); N[f'kob_{k}_tot']=num(r.total,3); N[f'kob_{k}_noinc']=num(ni.loc[('2013→2022',v),'E2'],3)
for v,k in [('trstun','un'),('stfdem','dem')]:
    r=kw.loc[('2022→2024',v)]; N[f'kob_{k}_E2']=num(r.E2,3); N[f'kob_{k}_tot']=num(r.total,3); N[f'kob_{k}_noinc']=num(ni.loc[('2022→2024',v),'E2'],3)
N['kob_pow_noinc']=num(ni.loc[('2013→2022','v_power'),'E2'],3)
# cohort
r=cw.loc[('2013→2022','v_power')]; N['coh_pow_intra']=num(r.intra,3); N['coh_pow_repl']=num(r.replacement,3); N['coh_pow_share']=pct(r.share_intra)
r=cw.loc[('2013→2022','v_universalism')]; N['coh_uni_intra']=num(r.intra,3); N['coh_uni_repl']=num(r.replacement,3)
r=cw.loc[('2013→2022','ho_selfenh')]; N['coh_senh_intra']=num(r.intra,3)
r=cw.loc[('2013→2022','v_hedonism')]; N['coh_hed_repl_share']=pct(r.replacement/r.total)
r=cw.loc[('2013→2022','ho_openness')]; N['coh_open_repl_share']=pct(r.replacement/r.total)
r=cw.loc[('2022→2024','v_power')]; N['coh_pow_intra2']=num(r.intra,3)
r=cw.loc[('2022→2024','trstun')]; N['coh_un_intra2']=num(r.intra,3); N['coh_un_tot2']=num(r.total,3)
# latent / raw sensitivity
N['sl_senh_E2']=num(sl.loc['fs_senh','E2'],3); N['sl_senh_tot']=num(sl.loc['fs_senh','total'],3); N['sl_rawpow_E2']=num(sl.loc['raw_power','E2'],3); N['sl_rawpow_tot']=num(sl.loc['raw_power','total'],3)
# displacement
N['n_disp_vals']=int(DS.loc['v_power','n_displaced']); N['n_stay_vals']=int(DS.loc['v_power','n_stayers'])
N['disp_sig_adj']=int((DS.loc[VALS,'p_adj_origin']<.05).sum()); N['disp_sig_raw']=int((DS.loc[VALS,'p_raw']<.05).sum())
N['disp_pow_beta']=num(DS.loc['v_power','beta_adj_origin']); N['disp_pow_p']=pv(DS.loc['v_power','p_adj_origin']); N['disp_senh_beta']=num(DS.loc['ho_selfenh','beta_adj_origin']); N['disp_senh_p']=pv(DS.loc['ho_selfenh','p_adj_origin'])
N['disp_uni_beta']=num(DS.loc['v_universalism','beta_adj_origin']); N['disp_cons_beta']=num(DS.loc['ho_conservation','beta_adj_origin']); N['disp_cons_p']=pv(DS.loc['ho_conservation','p_adj_origin'])
N['disp_un_b']=num(DS.loc['trstun','b_adj_origin']); N['disp_un_p']=pv(DS.loc['trstun','p_adj_origin']); N['disp_ep_b']=num(DS.loc['trstep','b_adj_origin']); N['disp_ep_p']=pv(DS.loc['trstep','p_adj_origin'])
N['disp_pow_draw']=num(DS.loc['v_power','d_raw']); N['disp_pow_praw']=pv(DS.loc['v_power','p_raw'])
N['excl_max']=num((DE.loc[VALS,'d_1324_all']-DE.loc[VALS,'d_1324_nodisp']).abs().max(),3)
N['excl_pow_all']=num(DE.loc['v_power','d_1324_all']); N['excl_pow_nodisp']=num(DE.loc['v_power','d_1324_nodisp'])
N['rank_same']=int(RR.same_rank.sum()); N['rank_tot']=len(RR); N['rank_maxshift']=num(RR.max_abs_delta_sd.max(),3)
# territory
tp=tsw[tsw['var']=='v_power'].set_index('sample'); N['ter_pow_all']=num(tp.loc['all','d_1324'],3); N['ter_pow_c23']=num(tp.loc['common23','d_1324'],3); N['ter_pow_nzk']=num(tp.loc['no_zap_kher','d_1324'],3); N['ter_pow_wc']=num(tp.loc['west_center','d_1324'],3)
tu=tsw[tsw['var']=='v_universalism'].set_index('sample'); N['ter_uni_all']=num(tu.loc['all','d_1324']); N['ter_uni_wc']=num(tu.loc['west_center','d_1324'])
te=tsw[tsw['var']=='euftf'].set_index('sample'); N['ter_eu_all']=num(te.loc['all','d_1324']); N['ter_eu_c23']=num(te.loc['common23','d_1324'],3); N['ter_eu_wc']=sgn(te.loc['west_center','d_1324'])
N['ter_max_share_vals']=pct(TC.loc[VALS,'share_composition'].abs().max()); N['share_eu']=pct(TC.loc['euftf','share_composition']); N['share_ep']=pct(TC.loc['trstep','share_composition'])
N['cd_eu_d']=num(abs(CD.loc['euftf','d'])); N['cd_eu_m']=num(CD.loc['euftf','mean_crimea_donbas']); N['rest_eu_m']=num(CD.loc['euftf','mean_rest']); N['cd_ep_d']=num(abs(CD.loc['trstep','d'])); N['cd_pow_d']=num(CD.loc['v_power','d']); N['cd_pow_p']=pv(CD.loc['v_power','p']); N['cd_uni_d']=num(CD.loc['v_universalism','d']); N['cd_uni_p']=pv(CD.loc['v_universalism','p'])
N['share_rlg']=pct(TC.loc['rlgdgr','share_composition']); N['ter_plc_all']=num(TC.loc['trstplc','d_1324_all']); N['ter_plc_c23']=num(TC.loc['trstplc','d_1324_c23'])
# bounding
N['b_pow_gap20']=num(B.loc['v_power','gap_sd_s20']); N['b_pow_sstar']=pct(B.loc['v_power','s_star_gap05']); N['b_senh_gap20']=num(B.loc['ho_selfenh','gap_sd_s20']); N['b_uni_sstar']=pct(B.loc['v_universalism','s_star_gap05']); N['b_sd_sstar']=pct(B.loc['v_selfdirection','s_star_gap05']); N['b_uni_gap20']=num(abs(B.loc['v_universalism','gap_sd_s20']))
# regions
def reg(v,per,rg): return rw[(rw['var']==v)&(rw.period==per)&(rw.region==rg)].iloc[0]
for rg,k in [('Захід','W'),('Центр','C'),('Південь','S'),('Схід','E')]:
    N[f'reg_pow1_{k}']=num(reg('v_power','2013→2022',rg).delta_d); N[f'reg_plc1_{k}']=num(reg('trstplc','2013→2022',rg).delta_d)
N['reg_pow1_pint']=pv(reg('v_power','2013→2022','Захід').p_interaction_period); N['reg_plc1_pint']=pv(reg('trstplc','2013→2022','Захід').p_interaction_period)
N['reg_trad1_E']=sgn(reg('v_tradition','2013→2022','Схід').delta_d); N['reg_trad1_W']=sgn(reg('v_tradition','2013→2022','Захід').delta_d); N['reg_trad1_C']=sgn(reg('v_tradition','2013→2022','Центр').delta_d)
N['reg_pow2_S']=sgn(reg('v_power','2022→2024','Південь').delta_d); N['reg_pow2_S_p']=pv(reg('v_power','2022→2024','Південь').p); N['reg_pow2_E']=sgn(reg('v_power','2022→2024','Схід').delta_d); N['reg_pow2_E_p']=pv(reg('v_power','2022→2024','Схід').p)
N['reg_ben2_S']=sgn(reg('v_benevolence','2022→2024','Південь').delta_d); N['reg_ben2_S_p']=pv(reg('v_benevolence','2022→2024','Південь').p)
N['reg_sd2_E']=sgn(reg('v_selfdirection','2022→2024','Схід').delta_d); N['reg_sd2_W']=sgn(reg('v_selfdirection','2022→2024','Захід').delta_d)
s1=rw[(rw.period=='2013→2022')&(rw['var'].isin(V10))].groupby('var').p_interaction_period.first(); N['reg_int1']=int((s1<.05).sum())
s2=rw[(rw.period=='2022→2024')&(rw['var'].isin(V10))].groupby('var').p_interaction_period.first(); N['reg_int2']=int((s2<.05).sum())
N['n_obl_E']=int(reg('v_power','2013→2022','Схід').n_oblasts_region) if False else 2   # on the common territory East = Dnipropetrovsk + Kharkiv (package README/section text)
# link / placebo
N['link_meanbeta']=num(VL[['beta_2013','beta_2022','beta_2024']].abs().stack().mean()); N['link_slopechg']=int((VL.p_equal_slopes<.05).sum()); N['link_tot']=len(VL)
N['link_sig13']=int((VL.p_2013<.05).sum()); N['link_sig22']=int((VL.p_2022<.05).sum()); N['link_sig24']=int((VL.p_2024<.05).sum())
N['obl_sig']=int((VO.p<.05).sum()); N['obl_tot']=len(VO)
N['stim_d1']=num(ptw.loc['v_stimulation','d1_d']); N['stim_p1']=pv(ptw.loc['v_stimulation','d1_p']); N['hed_d1']=num(ptw.loc['v_hedonism','d1_d']); N['hed_raw_d']=num(PL[(PL['var']=='v_hedonism')&(PL.scale=='сирі обернені')].delta_d.iloc[0])
# panel
N['panel_sig']=int((PV.panel_p<.05).sum()); N['panel_tot']=len(PV)
for v,k in [('trstprl','prl'),('stfdem','dem'),('trstplc','plc'),('trstlgl','lgl'),('stfgov','gov'),('trstun','un'),('atchctr','att'),('pplhlp','hlp'),('happy','hap'),('rlgdgr','rlg'),('stfeco','eco'),('trstep','ep')]:
    N[f'pan_{k}']=sgn(PV.loc[v,'panel_delta_ipw']); N[f'ess_{k}']=sgn(PV.loc[v,'ess_delta']); N[f'agg_{k}']=sgn(PV.loc[v,'liws_agg_delta']); N[f'ratio_{k}']=pct(PV.loc[v,'ess_delta']/PV.loc[v,'panel_delta_ipw'])
N['pan_prl_up']=pct(PV.loc['trstprl','share_up']); N['pan_gov_up']=pct(PV.loc['stfgov','share_up'])
I=PV.interpretation; N['cls_persist']=int(I.str.contains('зберігається').sum()); N['cls_panelonly']=int(I.str.contains('не видно').sum()); N['cls_opp']=int(I.str.contains('протилежного').sum()); N['cls_stable']=int(I.str.contains('стабільність').sum())
N['panel_n_min']=int(PV.panel_n.min()); N['panel_n_max']=int(PV.panel_n.max())
ph=PH[(PH.outcome=='inst_trust')&(PH.spec=='FD')].set_index('term')
N['het_co_b']=num(ph.loc['z_w1_cons_open','beta']); N['het_co_p']=pv(ph.loc['z_w1_cons_open','p']); N['het_ss_b']=num(ph.loc['z_w1_st_se','beta']); N['het_ss_p']=pv(ph.loc['z_w1_st_se','p'])
N['het_E_b']=sgn(ph.loc['C(macro)[T.Схід]','beta']); N['het_E_p']=pv(ph.loc['C(macro)[T.Схід]','p']); N['het_base_b']=num(ph.loc['z_inst_trust_w1','beta']); N['het_age_b']=num(ph.loc['age10','beta']); N['het_age_p']=pv(ph.loc['age10','p']); N['het_mov_b']=num(ph.loc['moved_any','beta']); N['het_mov_p']=pv(ph.loc['moved_any','p']); N['het_n']=int(ph.n.iloc[0])
php=PH[(PH.outcome=='trstprl')&(PH.spec=='FD')].set_index('term'); N['het_prl_E_b']=sgn(php.loc['C(macro)[T.Схід]','beta']); N['het_prl_E_p']=pv(php.loc['C(macro)[T.Схід]','p'])
N['lm_minp']=num(LM.p_moved_any.min(),3); N['lm_house_life']=num(LM.loc['stflife','b_expldh']); N['lm_house_life_p']=pv(LM.loc['stflife','p_expldh']); N['lm_house_happy']=num(LM.loc['happy','b_expldh']); N['lm_house_gov']=num(LM.loc['stfgov','b_expldh'])

# ======================= additions of the weights revision (November 2026) =======================
def thousands(x): return f"{int(round(x)):,}".replace(',', ' ')
META=json.load(open(f'{base}/output/weights_meta.json')); WS=json.load(open(f'{base}/output/weights_comparison_summary.json'))
Dr=pd.read_csv(f'{base}/output_raking/table_descriptive_dynamics.csv').set_index('var')
D10=pd.read_csv(f'{base}/output_design10/table_descriptive_dynamics.csv').set_index('var'); DAL=pd.read_csv(f'{base}/output_designall/table_descriptive_dynamics.csv').set_index('var')
DSE=T['design_se_shifts'].set_index('var'); CMP=T['weights_official_vs_raking']
BALr=pd.read_csv(f'{base}/output_raking/table_sample_balance.csv',index_col=0)
ATT_ALL=[v for v in D.index if v not in VALS]
# weights and design
N['w_n11']=thousands(META['n_r11']); N['w_kish_off']=thousands(META['kish_official_r11']); N['w_kish_rake']=thousands(META['kish_raking_r11']); N['w_deff']=num(META['deff_official_r11'])
N['w_corr']=num(META['corr_official_raking']); N['w_strata11']=META['strata_r11']; N['w_psu11']=META['psu_r11']; N['w_strata10']=META['strata_r10']; N['w_psu10']=META['psu_r10']
N['w_min']=num(META['w_official_min']); N['w_max']=num(META['w_official_max']); N['w_kish10']=thousands(META['kish_psp_r10']); N['w_kish6']=thousands(META['kish_psp_r6'])
N['w_rake_missing']=META['n_rake_missing']
N['wom22']=pct(BAL.loc['women, weighted','R10']); N['wom24']=pct(BAL.loc['women, weighted','R11']); N['wom24_unw']=pct(BAL.loc['women, unweighted','R11']); N['wom13']=pct(BAL.loc['women, weighted','R6'])
N['agew22']=num(BAL.loc['age, weighted','R10'],1); N['agew24']=num(BAL.loc['age, weighted','R11'],1); N['agew24_rake']=num(BALr.loc['age, weighted','R11'],1)
N['rur22']=pct(BAL.loc['rural, weighted','R10']); N['rur24']=pct(BAL.loc['rural, weighted','R11']); N['wom24_rake']=pct(BALr.loc['women, weighted','R11'])
# descriptive under the two schemes
for v in D.index:
    for a,b in [(2022,2024),(2013,2024)]:
        N[f'dr_{v}_{a}_{b}']=sgn(Dr.loc[v,f'd_{a}_{b}']); N[f'pr_{v}_{a}_{b}']=pv(Dr.loc[v,f'p_{a}_{b}'])
    N[f'pdes_{v}']=pv(DSE.loc[v,'p_design']); N[f'pkish_{v}']=pv(DSE.loc[v,'p_kish'])
N['nsig2_rake']=WS['nsig_values_2022_2024']['raking']; N['nsig2_design']=WS['nsig_values_2022_2024']['official_design_based']; N['nsig2_d10']=WS['nsig_values_2022_2024']['round10_design_weight']
N['nsig1_dall']=WS['nsig_values_2013_2022']['all_rounds_design_weight']
N['w_maxdiff_2224']=num(WS['max_abs_diff_d_2022_2024'],3); N['w_maxdiff_1324']=num(WS['max_abs_diff_d_2013_2024'],3)
N['w_maxdiff_d10']=num(WS['max_abs_diff_d_official_vs_round10_design'],3); N['w_maxdiff_dall']=num(WS['max_abs_diff_d_official_vs_all_design_2013_2022'],3)
N['w_nflip_desc']=len(WS['flips_descriptive']); N['w_npairs']=WS['n_estimate_pairs']; N['w_ntests']=WS['n_with_test']; N['w_nchg']=WS['n_conclusion_changes']
d1=CMP[CMP.block=='1 Descriptive shift']; N['w_ndesc']=int(d1.cell.isin(['2022->2024','2013->2024']).sum())
N['w_flip_d10']=len(WS['flips_round10_design_2022_2024']); N['w_flip_dall_1322']=len(WS['flips_all_design_2013_2022'])
reg_=CMP[CMP.block=='10 Regions: shift by macro-region']; N['w_reg_flip']=int((reg_.conclusion_changes==True).sum()); N['w_reg_n']=len(reg_)
# design-based SE for the 2022->2024 shifts
N['dse_ratio_min']=num(DSE.ratio_design_to_kish.min()); N['dse_ratio_max']=num(DSE.ratio_design_to_kish.max()); N['dse_ratio_med_vals']=num(DSE.loc[VALS,'ratio_design_to_kish'].median()); N['dse_ratio_med_att']=num(DSE.loc[ATT_ALL,'ratio_design_to_kish'].median())
N['dse_sig_kish']=int(DSE.sig05_kish.sum()); N['dse_sig_design']=int(DSE.sig05_design.sum()); N['dse_n']=len(DSE)
N['dse_sig_kish_att']=int(DSE.loc[ATT_ALL,'sig05_kish'].sum()); N['dse_sig_design_att']=int(DSE.loc[ATT_ALL,'sig05_design'].sum()); N['dse_natt']=len(ATT_ALL)
N['dse_deff24_vals']=num(DSE.loc[VALS,'deff_2024'].median(),1); N['dse_deff24_att']=num(DSE.loc[ATT_ALL,'deff_2024'].median(),1); N['dse_deff22_vals']=num(DSE.loc[VALS,'deff_2022'].median(),1)
N['dse_life_d']=sgn(DSE.loc['stflife','d']); N['dse_life_pk']=pv(DSE.loc['stflife','p_kish']); N['dse_life_pd']=pv(DSE.loc['stflife','p_design'])
N['dse_lost']=int((DSE.sig05_kish & ~DSE.sig05_design).sum()); N['dse_maxabs_vals']=num(DSE.loc[VALS,'d'].abs().max()); N['dse_se_vals']=num(DSE.loc[VALS,'se_d_design'].max(),3)
N['dse_trstun_se']=num(DSE.loc['trstun','se_d_design'],3); N['dse_trstun_sek']=num(DSE.loc['trstun','se_d_kish'],3)
# composition after the invasion (official weights): compositional and composition-adjusted parts in SD of 2013
def kobsd(K_,DF_,tr):
    k=K_[(K_.weighting=='зважено')&(K_.transition==tr)].set_index('outcome'); sd=DF_[(DF_.weighting=='зважено')&(DF_.transition==tr)].set_index('outcome').sd_2013
    t=pd.DataFrame({c: k[c]/sd for c in ['total','E2','E2_lo','E2_hi','U2','U2_lo','U2_hi']}); t['E2sig']=(t.E2_lo>0)|(t.E2_hi<0); t['U2sig']=(t.U2_lo>0)|(t.U2_hi<0); return t
K2=kobsd(K,DFL,'2022→2024'); Kr=pd.read_csv(f'{base}/output_raking/decomp_kob.csv'); DFr=pd.read_csv(f'{base}/output_raking/decomp_dfl.csv'); K2r=kobsd(Kr,DFr,'2022→2024')
K3=kobsd(K,DFL,'2013→2024'); K2n=kobsd(NI,DFL,'2022→2024')
N['c2_E2sig']=int(K2.loc[VALS,'E2sig'].sum()); N['c2_E2sig_rake']=int(K2r.loc[VALS,'E2sig'].sum()); N['c2_E2max']=num(K2.loc[VALS,'E2'].abs().max()); N['c2_E2max_rake']=num(K2r.loc[VALS,'E2'].abs().max())
N['c2_U2sig']=int(K2.loc[VALS,'U2sig'].sum()); N['c2_U2max']=num(K2.loc[VALS,'U2'].abs().max()); N['c2_U2sig_rake']=int(K2r.loc[VALS,'U2sig'].sum()); N['c2_U2max_rake']=num(K2r.loc[VALS,'U2'].abs().max())
N['c2_U2sig_noinc']=int(K2n.loc[VALS,'U2sig'].sum()); N['c2_U2max_noinc']=num(K2n.loc[VALS,'U2'].abs().max()); N['c2_E2max_noinc']=num(K2n.loc[VALS,'E2'].abs().max())
for v,k_ in [('v_benevolence','ben'),('v_hedonism','hed'),('ho_conservation','cons'),('ho_selftransc','stra'),('v_power','pow'),('rlgdgr','rlg')]:
    N[f'c2_{k_}_tot']=sgn(K2.loc[v,'total']); N[f'c2_{k_}_E2']=sgn(K2.loc[v,'E2']); N[f'c2_{k_}_U2']=sgn(K2.loc[v,'U2']); N[f'c2_{k_}_U2lo']=sgn(K2.loc[v,'U2_lo']); N[f'c2_{k_}_U2hi']=sgn(K2.loc[v,'U2_hi'])
N['c3_rlg_tot']=sgn(K3.loc['rlgdgr','total']); N['c3_rlg_E2']=sgn(K3.loc['rlgdgr','E2']); N['c3_rlg_U2']=sgn(K3.loc['rlgdgr','U2']); N['c3_rlg_U2lo']=sgn(K3.loc['rlgdgr','U2_lo']); N['c3_rlg_U2hi']=sgn(K3.loc['rlgdgr','U2_hi'])
N['c1_E2sig']=int(kobsd(K,DFL,'2013→2022').loc[VALS,'E2sig'].sum())
# value map
VM=json.load(open(f'{base}/output/value_map_numbers.json')); VCH=pd.read_csv(f'{base}/output/value_map_check.csv')
for k_ in ['dx_2005_2013','dy_2005_2013','dx_2013_2022','dy_2013_2022','dx_2022_2024','dy_2022_2024']:
    N['vm_'+k_]=sgn(VM[k_]); N['vm_'+k_+'_abs']=num(abs(VM[k_])); N['vm_'+k_+'_se']=num(VM[k_+'_se'],3)
    N['vm_'+k_+'_lo']=sgn(VM[k_]-1.96*VM[k_+'_se']); N['vm_'+k_+'_hi']=sgn(VM[k_]+1.96*VM[k_+'_se'])
for k_ in ['x_2005','y_2005','x_2013','y_2013','x_2022','y_2022','x_2024','y_2024','median_other_x','median_other_y']: N['vm_'+k_]=num(VM[k_])
N['vm_n_other']=VM['n_other']; N['vm_below_y24']=VM['n_below_ua_y_2024']; N['vm_below_x24']=VM['n_below_ua_x_2024']; N['vm_below_y13']=VM['n_below_ua_y_2013']
N['vm_above_y24']=VM['n_other']-VM['n_below_ua_y_2024']; N['vm_above_x24']=VM['n_other']-VM['n_below_ua_x_2024']
N['vm_r6_dx']=num(abs(VM['r6_whole_minus_common_x']),3); N['vm_r6_dy']=num(abs(VM['r6_whole_minus_common_y']),3)
N['vm_n05'],N['vm_n13'],N['vm_n22'],N['vm_n24']=[thousands(VM['n_ua'][i]) for i in (0,4,5,6)]
ua_chk=VCH[VCH.key.str.startswith('UA')]; N['vm_chk_n']=len(VCH); N['vm_chk_max_all']=num(max(VCH.abs_dx.max(),VCH.abs_dy.max()),3)
N['vm_chk_max_other']=num(max(VCH[~VCH.key.str.startswith('UA')].abs_dx.max(),VCH[~VCH.key.str.startswith('UA')].abs_dy.max()),3)
# value map by correspondence analysis (Figure 1; method of the public interactive map)
VC=json.load(open(f'{base}/output/value_map_ca_numbers.json')); VCR=pd.read_csv(f'{base}/output/r_python_match_value_map_ca.csv'); VCT=pd.read_csv(f'{base}/output/value_map_ca_contributions.csv').set_index(['step','value'])
f3=lambda x: ('+' if round(x,3)>0 else '−' if round(x,3)<0 else '')+f"{abs(x):.3f}"
for k_ in ['dx_2005_2013','dy_2005_2013','dx_2013_2022','dy_2013_2022','dx_2022_2024','dy_2022_2024']:
    N['vc_'+k_]=f3(VC[k_]); N['vc_'+k_+'_abs']=num(abs(VC[k_]),3); N['vc_'+k_+'_lo']=f3(VC[k_]-1.96*VC[k_+'_se']); N['vc_'+k_+'_hi']=f3(VC[k_]+1.96*VC[k_+'_se'])
assert VC['dx_2005_2013']+1.96*VC['dx_2005_2013_se']<0 and VC['dy_2005_2013']-1.96*VC['dy_2005_2013_se']>0 and VC['steps_y_before_2013_all_up']      # up, slightly left, every step up
assert VC['dx_2013_2022']-1.96*VC['dx_2013_2022_se']>0 and VC['dy_2013_2022']+1.96*VC['dy_2013_2022_se']<0                                             # right, slightly down
assert all(abs(VC[k_])<1.96*VC[k_+'_se'] for k_ in ('dx_2022_2024','dy_2022_2024'))                                                                    # both intervals include zero
N['vc_inertia1'],N['vc_inertia2']=[pct(v) for v in VC['inertia_share'][:2]]; N['vc_n_cr']=VC['n_country_rounds']; N['vc_n_countries']=VC['n_countries']; N['vc_n_boot']=VC['n_boot']
N['vc_n_other']=VC['n_other']; N['vc_left24']=VC['n_left_of_ua_2024']; N['vc_right24']=VC['n_other']-VC['n_left_of_ua_2024']; assert VC['n_left_of_ua_2013']==0
assert VC['ends']=={'left':['v_power','v_achievement','v_security'],'right':['v_hedonism','v_benevolence','v_universalism','v_selfdirection'],'bottom':['v_conformity','v_security','v_universalism'],'top':['v_hedonism','v_achievement','v_power']}
N['vc_r_d1_stse']=num(VC['corr']['dim1_with_selftranscendence_minus_selfenhancement']); N['vc_r_d1_oc']=num(VC['corr']['dim1_with_openness_minus_conservation'])
N['vc_r_d2_stse']=num(VC['corr']['dim2_with_selftranscendence_minus_selfenhancement']); N['vc_r_d2_oc']=num(VC['corr']['dim2_with_openness_minus_conservation'])
N['vc_r6_max']=num(max(abs(v) for v in VC['r6_whole_minus_common']),3); assert max(abs(v) for v in VC['r11_integrated_minus_common'])<1e-9
N['vc_span_x']=num(VC['range_x_other'][1]-VC['range_x_other'][0],3); N['vc_step_share_span']=pct(VC['dx_2013_2022']/(VC['range_x_other'][1]-VC['range_x_other'][0]))
raw=lambda st,v: VCT.loc[(st,v),'mean_to']-VCT.loc[(st,v),'mean_from']
N['vc_raw_ach_0513']=num(raw('R2->R6','v_achievement')); N['vc_raw_pow_0513']=num(raw('R2->R6','v_power')); N['vc_raw_hed_0513']=num(raw('R2->R6','v_hedonism')); assert min(raw('R2->R6',v_) for v_ in ('v_achievement','v_power','v_hedonism'))>0
N['vc_raw_pow_1322_abs']=num(abs(raw('R6->R10','v_power'))); N['vc_raw_hed_1322']=sgn(raw('R6->R10','v_hedonism')); N['vc_raw_uni_1322']=sgn(raw('R6->R10','v_universalism'))
assert raw('R6->R10','v_power')<0 and VC['top_x_2013_2022'][0][0]=='v_power'; N['vc_share_pow_x_1322']=pct(VCT.loc[('R6->R10','v_power'),'to_x']/VC['dx_2013_2022'])
N['vc_gh_rows']=VC['github_check']['rows']; assert VC['github_check']['max_abs_diff_coordinates']<1e-9 and VC['github_check']['max_abs_diff_se']<1e-9
assert max(VCR.abs_dx.max(),VCR.abs_dy.max())<1e-9; N['vc_r_rows']=len(VCR)
N['vc_n05'],N['vc_n13'],N['vc_n22'],N['vc_n24']=[thousands(VC['n_ua'][y_]) for y_ in ('2005','2013','2022','2024')]; N['vc_n13_common']=thousands(VC['n_2013_common'])
# data sources and weights (Appendix D; weights_sources_audit.py)
WA=json.load(open(f'{base}/output/weights_audit_numbers.json')); WP=T['weights_properties'].set_index(['round','weight']); WCX=T['weights_crossfile']
N['wa_r6_edition']=WA['r6_edition']; N['wa_r6_proddate']=WA['r6_proddate']; N['wa_r10_name']=WA['r10_name']; N['wa_r10_edition']=WA['r10_edition']; N['wa_r10_proddate']=WA['r10_proddate']
for r_,k_ in [('6 (2013)','6'),('10 (2022)','10'),('11 (2024)','11')]:
    N[f'wa_w{k_}_d']=pct(WP.loc[(r_,'dweight'),'women_weighted']/100); N[f'wa_w{k_}_p']=pct(WP.loc[(r_,'pspwght'),'women_weighted']/100); N[f'wa_w{k_}_u']=pct(WP.loc[(r_,'dweight'),'women_unweighted']/100)
assert WA['r11_psp_equals_design'] and not WA['r6_psp_equals_design'] and not WA['r10_psp_equals_design'] and WA['r11_e40_psp_equals_design'] and not WA['r11_national_has_weight']
assert (WCX.loc[[0,3,4,5],'differ']==0).all() and (WCX.loc[[0,3,4,5],'matched']==WCX.loc[[0,3,4,5],'n_b']).all()          # analysis-file weights are the source-file weights
N['wa_r6_maxdiff']=num(WA['r6_weight_edition_max_abs_diff']); N['wa_nind']=WA['n_indicators']; N['wa_r6_effect']=num(WA['r6_edition_max_effect_sd'],3); assert WA['r6_edition_max_effect_sd']<0.001
N['wa_r11_differ']=WA['r11_e40_differ']; N['wa_r11_matched']=thousands(WA['r11_e40_matched']); assert WA['r11_e40_differ']==1
assert WA['r10_current_weights_identical'] and WA['r10_current_pvq_identical'] and set(WA['r10_current_columns_differ'])=={'name','edition','proddate','icvacc19','getavc19'} and WA['r10_current_file']=='ESS10UAe4.sav'
assert abs(WA['r10_psp_max']-4)<0.001
N['wa_r11_pvq_n']=thousands(WA['r11_pvq_matched']); assert WA['r11_pvq_cells_differ']==0 and (WCX.loc[[7,8],'differ']==0).all()
N['cfi_conf']=num(INV.loc['configural','cfi'],3); N['rmsea_conf']=num(INV.loc['configural','rmsea'],3)
# plain-language shares
PS=T['plain_shares'].set_index(['kind','var','year']).share
for it in ['imprich','iprspot','ipeqopt','ipudrst','impfree','ipstrgv']:
    for y_ in (2013,2022,2024): N[f'ps_{it}_{y_}']=pct(PS[('like me (answers 1-2)',it,y_)])
for sc in ['v_power','ho_selfenh','v_universalism','ho_selftransc']:
    for y_ in (2022,2024): N[f'ps_below_{sc}_{y_}']=pct(PS[('below the 2013 median',sc,y_)])
for y_ in (2013,2022,2024): N[f'ps_st_over_se_{y_}']=pct(PS[('ranking','self-transcendence above self-enhancement',y_)])
# what the 2013-2022 shift is made of (appendix)
SC=T['sources_of_change'].set_index(['transition','outcome','component']); SCM=json.load(open(f'{base}/output/sources_of_change_meta.json'))
def sc(o,c,tr='2013→2022',col='est'): return SC.loc[(tr,o,c),col]
for o,k_ in [('y','y'),('x','x'),('v_power','pow'),('v_universalism','uni')]:
    for c in ['total_observed','territory','change_common','block_A','block_B','block_C','block_D','displacement','within_after_AB','within_after_ABCD','within_cohort','replacement']:
        N[f'sc_{k_}_{c}']=sgn(sc(o,c)); 
        if c.startswith('block') or c in ('within_after_AB','within_after_ABCD','territory'): N[f'sc_{k_}_{c}_lo']=sgn(sc(o,c,col='lo')); N[f'sc_{k_}_{c}_hi']=sgn(sc(o,c,col='hi'))
    N[f'sc_{k_}_share_AB']=pct(sc(o,'within_after_AB')/sc(o,'change_common')); N[f'sc_{k_}_share_ABCD']=pct(sc(o,'within_after_ABCD')/sc(o,'change_common'))
    N[f'sc_{k_}_breakeven']=pct(sc(o,'breakeven_share')); N[f'sc_{k_}_young15']=sgn(sc(o,'young_15')); N[f'sc_{k_}_extreme15']=sgn(sc(o,'extreme_15')); N[f'sc_{k_}_yw15']=sgn(sc(o,'young_women_15'))
N['sc_nboot']=SCM['n_boot']; N['sc_y_disp24']=sgn(sc('y','displacement','2022→2024'),3); N['sc_y_change24']=sgn(sc('y','change_common','2022→2024')); N['sc_x_change24']=sgn(sc('x','change_common','2022→2024'))
N['sc_y_within24']=sgn(sc('y','within_after_AB','2022→2024')); N['sc_y_blockA24']=sgn(sc('y','block_A','2022→2024'))

# territory, flips and block counts used in the weighting section
N['ter_max_dgap_vals']=num((TC.loc[VALS,'d_1324_all']-TC.loc[VALS,'d_1324_c23']).abs().max(),3)
N['ter_ep_all']=sgn(TC.loc['trstep','d_1324_all']); N['ter_ep_c23']=sgn(TC.loc['trstep','d_1324_c23'])
ENL={'v_conformity':'conformity','v_tradition':'tradition','v_security':'security','v_benevolence':'benevolence','v_universalism':'universalism','v_selfdirection':'self-direction','v_stimulation':'stimulation','v_hedonism':'hedonism','v_achievement':'achievement','v_power':'power','ho_conservation':'conservation','ho_openness':'openness to change','ho_selftransc':'self-transcendence','ho_selfenh':'self-enhancement','euftf':'support for European unification','trstep':'trust in the European Parliament','trstun':'trust in the United Nations','trstprl':'trust in parliament','trstplt':'trust in politicians','trstlgl':'trust in the legal system','trstplc':'trust in the police','ppltrst':'interpersonal trust','pplfair':'the view that people are fair','pplhlp':'the view that people are helpful','stfdem':'satisfaction with democracy','stfgov':'satisfaction with the government','stfeco':'satisfaction with the economy','stflife':'satisfaction with life','happy':'happiness','lrscale':'left-right self-placement','rlgdgr':'religiosity','gincdif':'support for redistribution','freehms':'tolerance of gays and lesbians','imwbcnt':'the view that immigrants make the country better'}
def join_en(xs): xs=list(xs); return xs[0] if len(xs)==1 else ', '.join(xs[:-1])+' and '+xs[-1]
f24=[r.outcome for r in d1[(d1.cell=='2013->2024')&(d1.conclusion_changes==True)].itertuples()]; f22=[r.outcome for r in d1[(d1.cell=='2022->2024')&(d1.conclusion_changes==True)].itertuples()]
N['w_nflip_2224']=len(f22); N['w_nflip_1324']=len(f24); N['w_flip_2224_names']=join_en(ENL[v] for v in f22)
N['w_flip_1324_list']='; '.join(f"{ENL[v]} ({sgn(D.loc[v,'d_2013_2024'])}, {pv(D.loc[v,'p_2013_2024'])}, against {sgn(Dr.loc[v,'d_2013_2024'])}, {pv(Dr.loc[v,'p_2013_2024'])})" for v in f24)
N['w_maxdiff_2224_name']=ENL[WS['max_abs_diff_d_2022_2024_outcome']]; N['w_maxdiff_1324_name']=ENL[WS['max_abs_diff_d_2013_2024_outcome']]
N['w_flip_dall_names']=join_en(ENL[v] for v in WS['flips_all_design_2013_2022']) if WS['flips_all_design_2013_2022'] else 'none'
bb=WS['by_block']
def blk(prefix): k_=[k for k in bb if k.startswith(prefix)]; return sum(bb[k][0] for k in k_), sum(bb[k][1] for k in k_)
N['w_chg_disp'],N['w_n_disp']=blk('7 '); N['w_chg_terr'],N['w_n_terr']=blk('9 '); N['w_chg_panel'],N['w_n_panel']=blk('11 ')
N['w_chg_decomp'],N['w_n_decomp']=[sum(x) for x in zip(blk('3'),blk('4'))]; N['w_chg_reg'],N['w_n_reg']=blk('10 ')
N['w_chg_other']=N['w_nchg']-N['w_chg_decomp']-N['w_chg_reg']
N['dr_abs_ben_2224']=num(abs(Dr.loc['v_benevolence','d_2022_2024']))
for c in ['block_A','block_B','block_C','block_D']:
    for o,k_ in [('y','y'),('x','x')]: N[f'sc_{k_}_{c}_ci']=f"{sgn(sc(o,c,col='lo'))} to {sgn(sc(o,c,col='hi'))}"
N['sc_n13']=SCM['n_common']['R6']; N['sc_n22']=SCM['n_common']['R10']; N['sc_n24']=SCM['n_common']['R11']; N['sc_ndisp']=SCM['n_displaced_2024']

def cnt(x): return 'none' if int(x)==0 else str(int(x))
for k_ in ['nsig2','nsig2_design','nsig2_d10','w_flip_d10','c2_U2sig_noinc','nsig2_rake']: N[k_+'_txt']=cnt(N[k_])
N['Nsig2_txt']=N['nsig2_txt'].capitalize()
# guard for a sentence of the weighting section: the five core values have the same sign and verdict for 2013->2024 under both schemes
for v in ['v_power','v_achievement','v_universalism','v_selfdirection','v_security']:
    assert np.sign(D.loc[v,'d_2013_2024'])==np.sign(Dr.loc[v,'d_2013_2024']) and (D.loc[v,'p_2013_2024']<.05)==(Dr.loc[v,'p_2013_2024']<.05), v

# measurement invariance refitted with the official weights (check; the reported models are unweighted)
INVW=T['invariance_weighted_fit'].set_index('model'); LATW=T['latent_means_partial_weighted']
N['cfi_s_w']=num(INVW.loc['scalar','cfi.robust']-INVW.loc['metric','cfi.robust'],3); N['cfi_partial_w']=num(INVW.loc['partial_scalar','cfi.robust']-INVW.loc['metric','cfi.robust'],3)
N['cfi_s_rob']=num(INVP.loc['scalar','cfi.robust']-INVP.loc['metric','cfi.robust'],3)
N['lat_senh22_w']=num(LATW[(LATW.lhs=='senh')&(LATW.wave=='R10')].est.iloc[0],2); N['lat_senh24_w']=num(LATW[(LATW.lhs=='senh')&(LATW.wave=='R11')].est.iloc[0],2)

# ======================= additions in answer to the simulated referee reports =======================
RB=json.load(open(f'{base}/output/robustness_checks.json')); SH=T['sources_shapley'].set_index(['transition','outcome','component'])
def chi(k): return f"{RB[k]['wald']:.1f}"
N['jt1_chi']=chi('joint_2013_2022_indep'); N['jt1_p']=pv(RB['joint_2013_2022_indep']['p']); N['jt_df']=RB['joint_2013_2022_indep']['df']
N['jt2_chi']=chi('joint_2022_2024_indep'); N['jt2_p']=pv(RB['joint_2022_2024_indep']['p']); N['jt2d_chi']=chi('joint_2022_2024_design'); N['jt2d_p']=pv(RB['joint_2022_2024_design']['p'])
N['fdr_v1']=RB['values_sig_q_2013_2022']; N['fdr_v2']=RB['values_sig_q_2022_2024']; N['fdr_v2_txt']=cnt(RB['values_sig_q_2022_2024']); N['fdr_reg1']=RB['region_int_sig_q_2013_2022']; N['fdr_reg2']=RB['region_int_sig_q_2022_2024']
N['fdr_all2_p']=RB['all_sig_p_2022_2024']; N['fdr_all2_q']=RB['all_sig_q_2022_2024']; N['fdr_all1_p']=RB['all_sig_p_2013_2022']; N['fdr_all1_q']=RB['all_sig_q_2013_2022']
N['raw_pow1_abs']=num(abs(RB['raw_d_power_2013_2022'])); assert RB['raw_d_power_2013_2022']<0
N['raw_sig1']=RB['raw_sig_2013_2022']; N['raw_same1']=RB['raw_same_sign_as_centred_2013_2022']; N['raw_pow1']=sgn(RB['raw_d_power_2013_2022']); N['raw_uni1']=sgn(RB['raw_d_universalism_2013_2022'])
N['raw_sd1']=sgn(RB['raw_d_selfdirection_2013_2022']); N['raw_sec1']=sgn(RB['raw_d_security_2013_2022']); N['mrat_d1']=sgn(RB['mrat_d_2013_2022']); N['mrat_p1']=pv(RB['mrat_p_2013_2022'])
N['deff_fmax']=num(RB['deff_max_ratio_2022_2024']); N['deff_n']=RB['deff_n_sig_values']; N['deff_at_fmax']=RB[RB['deff_fmax_key']]; N['deff_at_15']=RB['deff_sig_at_1_5']; N['deff_at_20']=RB['deff_sig_at_2_0']
N['deff_crit_min']=num(RB['deff_min_critical_inflation']); N['deff_crit_name']=ENL[RB['deff_min_critical_var']]
N['atch_y22']=num(RB['corr_atch_axis_y_2022']); N['atch_y24']=num(RB['corr_atch_axis_y_2024']); N['atch_pow22']=num(RB['corr_atch_v_power_2022']); N['atch_pow24']=num(RB['corr_atch_v_power_2024'])
def shv(o,c,col='est'): return SH.loc[('2013→2022',o,c),col]
for o,k_ in [('y','y'),('x','x'),('v_power','pow')]:
    for c in ['shapley_A','shapley_B','shapley_C','shapley_D','within_groups_all_blocks']:
        N[f'sh_{k_}_{c}']=sgn(shv(o,c)); N[f'sh_{k_}_{c}_ci']=f"{sgn(shv(o,c,'lo'))} to {sgn(shv(o,c,'hi'))}"
    N[f'sh_{k_}_AB']=sgn(shv(o,'shapley_A')+shv(o,'shapley_B')); N[f'sh_{k_}_share_within']=pct(shv(o,'within_groups_all_blocks')/shv(o,'shapley_A','change_common'))
    N[f'sh_{k_}_share_notAB']=pct(1-(shv(o,'shapley_A')+shv(o,'shapley_B'))/shv(o,'shapley_A','change_common'))
N['sh_nboot']=int(T['sources_shapley'].n_boot.iloc[0])
N['ter_rlg_all']=sgn(TC.loc['rlgdgr','d_1324_all']); N['ter_rlg_c23']=sgn(TC.loc['rlgdgr','d_1324_c23'])
N['maxobs2']=num(D.loc[VALS,'d_2022_2024'].abs().max(),3)   # largest post-invasion |d| from the same table as Table A1 (three decimals)

# ---------------- main text of working version 3: ratings on the 1-6 answer scale and priorities (analysis/output/main_text/*.csv; code/main_text_results.py and .R)
MT={k:pd.read_csv(f'{base}/output/main_text/{k}.csv') for k in ['table1_2005_2013','table2_2013_2022_2024','cohort_means','cohort_decomposition','composition_kob','regions_change','regions_interaction','mean_rating_by_region']}
MTN=json.load(open(f'{base}/output/main_text/main_text_numbers.json'))
MV=['security','conformity','tradition','benevolence','universalism','selfdirection','stimulation','hedonism','achievement','power']; MG=['conservation','openness','selftransc','selfenh']
mt1=MT['table1_2005_2013'].set_index('value'); mt2=MT['table2_2013_2022_2024'].set_index('indicator')
def pp(x): return f"{x:+.1f}".replace('-','−')            # per cent with sign, one decimal
def p3(p): return '<0.001' if p<0.001 else f"{p:.3f}"
N['mt_n05']=thousands(MTN['n_2005']); N['mt_n13all']=thousands(MTN['n_2013_all']); N['mt_n13']=thousands(MTN['n_2013']); N['mt_n22']=thousands(MTN['n_2022']); N['mt_n24']=thousands(MTN['n_2024']); N['mt_nboot']=thousands(MTN['nboot'])
assert MTN['table1_max_abs_diff_from_map_means']<0.001      # Table 1 reproduces the means behind the value map
for v in MV:
    r=mt1.loc[v]; N[f'm1_{v}_d']=sgn(r.diff_2005_2013); N[f'm1_{v}_pct']=pp(r.pct_2005_2013); N[f'm1_{v}_05']=num(r.mean_2005); N[f'm1_{v}_13']=num(r.mean_2013)
for i in MV+MG:
    r=mt2.loc[i]; N[f'm2_{i}_13']=num(r.mean_2013); N[f'm2_{i}_22']=num(r.mean_2022); N[f'm2_{i}_24']=num(r.mean_2024)
    N[f'm2_{i}_d1']=sgn(r.diff_1322); N[f'm2_{i}_pct1']=pp(r.pct_1322); N[f'm2_{i}_d2']=sgn(r.diff_2224); N[f'm2_{i}_pct2']=pp(r.pct_2224); N[f'm2_{i}_c1']=sgn(r.centred_diff_1322); N[f'm2_{i}_c2']=sgn(r.centred_diff_2224)
    N[f'm2_{i}_d1abs']=num(abs(r.diff_1322)); N[f'm2_{i}_pct1abs']=f"{abs(r.pct_1322):.0f}"; N[f'm2_{i}_p1']=pv(r.p_1322); N[f'm2_{i}_p2']=pv(r.p_2224)
s1_=mt1[mt1.p<.05]; up1=sorted(s1_[s1_.diff_2005_2013>0].index, key=lambda v:-mt1.loc[v,'diff_2005_2013'])
assert up1==['stimulation','achievement','power','hedonism','selfdirection','benevolence'] and (s1_.diff_2005_2013>0).all()       # 2005-2013: these six rose, in this order; nothing fell
assert set(mt1.index[mt1.p>=.05])=={'security','conformity','tradition','universalism'}
N['m1_nsig']=len(s1_)
mv2=mt2.loc[MV]; sig1=mv2[mv2.p_1322<.05]; sig2=mv2[mv2.p_2224<.05]
assert set(sig1.index[sig1.diff_1322<0])=={'power','achievement'} and set(sig1.index[sig1.diff_1322>0])=={'hedonism','universalism','selfdirection','security','benevolence','stimulation'} and set(mv2.index[mv2.p_1322>=.05])=={'conformity','tradition'}
assert set(sig2.index)=={'stimulation','achievement','selfdirection'} and (sig2.diff_2224<0).all() and (mt2.diff_2224<0).all()   # after the invasion every rating is slightly lower; three values at p < 0.05
N['m2_nsig_val1']=len(sig1); N['m2_nsig_val2']=len(sig2); N['m2_nsig1']=int((mt2.p_1322<.05).sum()); N['m2_nsig2']=int((mt2.p_2224<.05).sum())
N['m2_pri_nsig1']=int((mt2.centred_p_1322<.05).sum()); N['m2_pri_nsig2']=int((mt2.centred_p_2224<.05).sum()); assert N['m2_pri_nsig2']==0 and N['m2_pri_nsig1']==N['nsig1']
N['m2_max_d2']=num(mt2.diff_2224.abs().max()); N['m2_max_pct2']=f"{mt2.pct_2224.abs().max():.0f}"; N['m2_max_d1']=num(mt2.diff_1322.abs().max()); assert mt2.diff_1322.abs().idxmax()=='power'
N['m2_max_pri_d2']=num(mt2.centred_diff_2224.abs().max())
N['m2_mrat_d1']=sgn(MTN['mean_rating_diff_1322']); N['m2_mrat_p1']=pv(MTN['mean_rating_p_1322']); N['m2_mrat_d2']=sgn(MTN['mean_rating_diff_2224']); N['m2_mrat_p2']=pv(MTN['mean_rating_p_2224'])
assert mt2.loc['conformity','centred_p_1322']<.05 and mt2.loc['conformity','centred_diff_1322']<0 and mt2.loc['conservation','centred_p_1322']>.5 and mt2.loc['conservation','p_1322']<.05
# composition (Kitagawa-Oaxaca-Blinder), ratings and priorities, 2013 -> January 2022
kb=MT['composition_kob']; kbr=kb[(kb.scale=='rating')&(kb.transition=='2013-2022')].set_index('indicator'); kbp=kb[(kb.scale=='priority')&(kb.transition=='2013-2022')].set_index('indicator')
for i in ['universalism','power','selfenh','selftransc','hedonism','security']:
    r=kbr.loc[i]; N[f'mk_{i}_tot']=sgn(r.total); N[f'mk_{i}_comp']=sgn(r.composition); N[f'mk_{i}_lo']=sgn(r.composition_lo); N[f'mk_{i}_hi']=sgn(r.composition_hi)
N['mk_max_abs']=num(kbr.composition.abs().max()); N['mk_max_abs_pri']=num(kbp.composition.abs().max()); N['mk_max_which']=kbr.composition.abs().idxmax(); assert N['mk_max_which']=='hedonism'
big=[i for i in MV if mt2.loc[i,'p_1322']<.05]; N['mk_max_share']=f"{100*max(abs(kbr.loc[i,'composition']/kbr.loc[i,'total']) for i in big if i!='stimulation' and i!='achievement'):.0f}"
N['mk_nA']=thousands(int(kbr.n_a.max())); N['mk_nB']=thousands(int(kbr.n_b.max()))
assert all(abs(kbr.loc[i,'composition'])<abs(kbr.loc[i,'total'])*0.25 for i in ['power','universalism','selfdirection','security','hedonism','benevolence'])
# cohorts
cdm=MT['cohort_decomposition']; cdr=cdm[(cdm.scale=='rating')&(cdm.transition=='2013-2022')].set_index('indicator'); cdp=cdm[(cdm.scale=='priority')&(cdm.transition=='2013-2022')].set_index('indicator')
for i in MG+['power','universalism']:
    r=cdr.loc[i]; N[f'mc_{i}_tot']=sgn(r.total); N[f'mc_{i}_within']=sgn(r.within_cohort); N[f'mc_{i}_repl']=sgn(r.replacement); N[f'mc_{i}_same']=int(r.n_cohorts_same_sign)
assert cdr.loc['selfenh','n_cohorts_same_sign']==5 and cdr.loc['selftransc','n_cohorts_same_sign']==5 and cdr.loc['openness','n_cohorts_same_sign']==4 and cdr.loc['conservation','n_cohorts_same_sign']==4 and cdr.loc['power','n_cohorts_same_sign']==5
assert cdp.loc['selfenh','n_cohorts_same_sign']==5 and cdp.loc['selftransc','n_cohorts_same_sign']==5
cmn=MT['cohort_means']; cmr=cmn[cmn.scale=='rating']
def coh(g,c,y): return float(cmr[(cmr.cohort==c)&(cmr.year==y)][g].iloc[0])
for c,k in [('before 1950','old'),('1995 and later','young'),('1980-94','c8094')]:
    for g in MG: N[f'mc_{g}_{k}_13']=num(coh(g,c,2013)); N[f'mc_{g}_{k}_22']=num(coh(g,c,2022))
assert coh('openness','1980-94',2022)<coh('openness','1980-94',2013) and coh('conservation','1995 and later',2022)<coh('conservation','1995 and later',2013)   # the two exceptions named in the text
N['mc_n_small']=int(cmr.n.min())
# regions
rgm=MT['regions_change']; rgp=rgm[rgm.scale=='priority'].set_index(['indicator','macro']); rgr=rgm[rgm.scale=='rating'].set_index(['indicator','macro']); rim=MT['regions_interaction']; mrr=MT['mean_rating_by_region'].set_index('macro')
for m_,k in [('West','W'),('Centre','C'),('South','S'),('East','E')]:
    for i in ['power','selfenh','selftransc','openness','conservation','universalism','tradition']:
        N[f'mr_{i}_{k}']=sgn(rgp.loc[(i,m_),'diff'])
    N[f'mrr_power_{k}']=sgn(rgr.loc[('power',m_),'diff']); N[f'mrr_power_pct_{k}']=pp(rgr.loc[('power',m_),'pct']); N[f'mr_mrat_{k}']=sgn(mrr.loc[m_,'diff']); N[f'mr_n13_{k}']=int(rgp.loc[('power',m_),'n_a']); N[f'mr_n22_{k}']=int(rgp.loc[('power',m_),'n_b'])
assert all(rgp.loc[('power',m_),'hi']<0 for m_ in ['West','Centre','South','East']) and all(rgp.loc[('selfenh',m_),'hi']<0 for m_ in ['West','Centre','South','East'])   # priority of power and of self-enhancement fell in all four macro-regions
assert rgp.loc[('power','South'),'diff']==rgp.loc['power','diff'].min() and rgp.loc[('power','East'),'diff']==rgp.loc['power','diff'].max()       # largest fall in the South, smallest in the East
assert rgr.loc[('power','East'),'lo']<0<rgr.loc[('power','East'),'hi'] and all(rgr.loc[('power',m_),'hi']<0 for m_ in ['West','Centre','South'])       # rating of power: East not distinguishable from zero
N['mr_selftransc_nsig']=int(sum(rgp.loc[('selftransc',m_),'lo']>0 for m_ in ['West','Centre','South','East']))
N['mr_selftransc_npos']=int(sum(rgp.loc[('selftransc',m_),'diff']>0 for m_ in ['West','Centre','South','East']))
rip=rim[(rim.scale=='priority')&rim.indicator.isin(MV)]; N['mr_int_hc1']=int((rip.p_hc1<.05).sum()); N['mr_int_cl']=int((rip.p_cluster<.05).sum()); assert set(rip.indicator[rip.p_cluster<.05])=={'tradition'}
N['mr_pow_p_hc1']=pv(float(rip[rip.indicator=='power'].p_hc1.iloc[0])); N['mr_pow_p_cl']=pv(float(rip[rip.indicator=='power'].p_cluster.iloc[0]))
assert mrr.loc['West','p']<.05 and mrr.loc['East','p']<.05 and mrr.loc['Centre','p']>.05 and mrr.loc['South','p']>.05
assert MTN['macro_oblasts']=={'West':8,'South':4,'East':2,'Centre':9}

# ---- further checks behind sentences of working version 3
OBL_EN={'Вінницька':'Vinnytsia','Житомирська':'Zhytomyr','Київська':'Kyiv oblast','Кіровоградська':'Kirovohrad','Полтавська':'Poltava','Сумська':'Sumy','Черкаська':'Cherkasy','Чернігівська':'Chernihiv','м. Київ':'the city of Kyiv',
        'Івано-Франківська':'Ivano-Frankivsk','Волинська':'Volyn','Закарпатська':'Zakarpattia','Львівська':'Lviv','Рівненська':'Rivne','Тернопільська':'Ternopil','Хмельницька':'Khmelnytskyi','Чернівецька':'Chernivtsi',
        'Дніпропетровська':'Dnipropetrovsk','Харківська':'Kharkiv','Запорізька':'Zaporizhzhia','Миколаївська':'Mykolaiv','Одеська':'Odesa','Херсонська':'Kherson'}
_h=pd.read_csv(f'{base}/data/values_harmonized_2013_2022_2024.csv',usecols=['oblast','macro','common23'],low_memory=False); _h=_h[_h.common23==True]
for mk,k in [('Захід','W'),('Центр','C'),('Південь','S'),('Схід','E')]:
    ob=sorted(OBL_EN[o] for o in _h[_h.macro==mk].oblast.unique()); assert len(ob)==MTN['macro_oblasts'][{'W':'West','C':'Centre','S':'South','E':'East'}[k]]
    N[f'mr_obl_{k}']=', '.join(ob[:-1])+' and '+ob[-1]; N[f'mr_nobl_{k}']=len(ob)
assert _h.oblast.nunique()==23 and N['mr_obl_E']=='Dnipropetrovsk and Kharkiv'
pri_dn=set(mt2.index[(mt2.centred_p_1322<.05)&(mt2.centred_diff_1322<0)]); pri_up=set(mt2.index[(mt2.centred_p_1322<.05)&(mt2.centred_diff_1322>0)])
assert pri_dn=={'power','achievement','conformity','selfenh'} and pri_up=={'universalism','hedonism','selfdirection','security','benevolence','openness','selftransc'}
assert mt2.loc['security','diff_2224']<0 and mt2.loc['security','p_2224']>.05 and mt2.loc['conformity','p_2224']>.05 and mt2.loc['tradition','p_2224']>.05 and mt2.loc['tradition','p_1322']>.05 and mt2.loc['conformity','p_1322']>.05
assert mt2.loc['conservation','diff_1322']>0 and mt2.loc['security','diff_1322']>0.2
for g_ in ['selfenh','selftransc']:
    for c_,k in [('before 1950','b50'),('1950-64','c5064'),('1965-79','c6579'),('1980-94','c8094'),('1995 and later','c95')]: N[f'mc_{g_}_{k}_d']=sgn(coh(g_,c_,2022)-coh(g_,c_,2013))
_d={c_:coh('selfenh',c_,2022)-coh('selfenh',c_,2013) for c_ in ['before 1950','1950-64','1965-79','1980-94','1995 and later']}
assert sorted(_d,key=_d.get)[:2]==['1950-64','1980-94'] and max(_d.values())<0           # the two largest falls; every cohort fell
assert rgp.loc[('selfenh','South'),'diff']==rgp.loc['selfenh','diff'].min() and rgp.loc[('selfenh','East'),'diff']==rgp.loc['selfenh','diff'].max()
for i_ in ['selftransc','openness']:
    assert all(rgp.loc[(i_,m_),'lo']>0 for m_ in ['West','Centre','South']) and rgp.loc[(i_,'East'),'lo']<0<rgp.loc[(i_,'East'),'hi']
assert N['nsig2_design']==0 and N['nsig2_rake']==1
N['m2_stim_p1']=pv(mt2.loc['stimulation','p_1322'])
for i_ in ['universalism','selfdirection']: assert mt2.loc[i_,'pct_1322']>0
N['mk_power_lo']=sgn(kbr.loc['power','composition_lo']); N['mk_power_hi']=sgn(kbr.loc['power','composition_hi'])
assert N['m1_nsig']==6 and N['m2_nsig_val2']==3
for k_ in [k for k in N if k.startswith(('mr_selftransc_n',))]: N[k_]=int(N[k_])

# ---- wording helpers of working version 3
_W={0:'none',1:'one',2:'two',3:'three',4:'four',5:'five',6:'six',7:'seven',8:'eight',9:'nine',10:'ten'}
for k_ in ['m1_nsig','m2_nsig_val2','mr_int_hc1','mr_int_cl','nsig2_rake']: N['w_'+k_]=_W[int(N[k_])]
for m_,k in [('West','W'),('Centre','C'),('South','S'),('East','E')]: N[f'mr_selfenh_{k}_abs']=num(abs(rgp.loc[('selfenh',m_),'diff'])); assert rgp.loc[('selfenh',m_),'diff']<0
for i_ in ['universalism','selfdirection']: N[f'm2_{i_}_pct1a']=f"{abs(mt2.loc[i_,'pct_1322']):.1f}"
assert abs(kbr.loc['universalism','total']-mt2.loc['universalism','diff_1322'])<0.01 and abs(kbr.loc['power','total']-mt2.loc['power','diff_1322'])<0.01   # the decomposition sample (complete covariates) gives the same totals to two decimals
