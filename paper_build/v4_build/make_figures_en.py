# Re-render the package figures in English using ONLY values already stored in ../analysis/output/*.csv
# (main specification: official ESS weights). Run from article_A_values/paper_en: python build/make_figures_en.py
# No statistics are recomputed; this script plots tabulated point estimates and intervals.
# Figure 1 (value map) is drawn by ../analysis/code/fig_value_map_ca.py and Figure A3 by ../analysis/code/fig_value_map.py.
import os, pandas as pd, numpy as np, matplotlib as mpl, matplotlib.pyplot as plt
mpl.use('Agg')
base='../analysis'; OUT='figures'; os.makedirs(OUT,exist_ok=True)
rd=lambda k: pd.read_csv(f'{base}/output/{k}.csv')
try: apply_figure_style(sizes=(9,8,7))
except NameError: plt.rcParams.update({'font.size':9,'axes.titlesize':9,'axes.labelsize':9,'xtick.labelsize':7,'ytick.labelsize':7,'legend.fontsize':8,'font.family':'sans-serif','axes.spines.top':False,'axes.spines.right':False})
EN={'v_conformity':'Conformity','v_tradition':'Tradition','v_security':'Security','v_benevolence':'Benevolence','v_universalism':'Universalism',
 'v_selfdirection':'Self-direction','v_stimulation':'Stimulation','v_hedonism':'Hedonism','v_achievement':'Achievement','v_power':'Power',
 'ho_conservation':'Conservation','ho_openness':'Openness to change','ho_selftransc':'Self-transcendence','ho_selfenh':'Self-enhancement',
 'euftf':'Support for further EU unification','trstep':'Trust: European Parliament','trstun':'Trust: United Nations','trstprl':'Trust: parliament',
 'trstplt':'Trust: politicians','trstprt':'Trust: parties','trstlgl':'Trust: legal system','trstplc':'Trust: police','ppltrst':'Interpersonal trust',
 'pplfair':'People are fair','pplhlp':'People are helpful','stfdem':'Satisfaction: democracy','stfgov':'Satisfaction: government',
 'stfeco':'Satisfaction: economy','stflife':'Life satisfaction','happy':'Happiness','lrscale':'Left–right','rlgdgr':'Religiosity',
 'gincdif':'Govt should reduce inequality*','freehms':'Gays/lesbians free to live*',
 'imwbcnt':'Immigrants make country better','pray':'Prayer (1–7)','rlgatnd':'Attendance (1–7)','atchctr':'Attachment to Ukraine','inst_trust':'Institutional trust index'}
REG={'Захід':'West','Центр':'Centre','Південь':'South','Схід':'East'}
COH={'до 1950':'born before 1950','1950–64':'1950–64','1965–79':'1965–79','1980–94':'1980–94','1995+':'1995+'}
C1,C2='#1f77b4','#e6842a'   # period colours threaded through all figures
V10=['v_universalism','v_hedonism','v_selfdirection','v_security','v_benevolence','v_stimulation','v_tradition','v_conformity','v_achievement','v_power']
HO=['ho_conservation','ho_openness','ho_selftransc','ho_selfenh']
def savecheck(fig,name):
    fig.canvas.draw(); r=fig.canvas.get_renderer()        # extents are taken from a completed draw of the figure as laid out, before saving
    texts=[(t,t.get_window_extent(r)) for t in fig.findobj(mpl.text.Text) if t.get_text().strip() and t.get_visible()]
    ov=[(a.get_text(),b.get_text()) for i,(a,ba) in enumerate(texts) for b,bb in texts[i+1:] if ba.overlaps(bb)]
    fig.savefig(f'{OUT}/{name}',dpi=300,bbox_inches='tight')
    print(name,'text overlaps:',len(ov),ov[:4])

# ---------- Figures of the main text (working version 3): ratings on the 1-6 scale, tables written by analysis/code/main_text_results.py ----------
MTV=['power','achievement','conformity','tradition','stimulation','benevolence','security','selfdirection','universalism','hedonism']
MTL={'security':'Security','conformity':'Conformity','tradition':'Tradition','benevolence':'Benevolence','universalism':'Universalism','selfdirection':'Self-direction','stimulation':'Stimulation',
     'hedonism':'Hedonism','achievement':'Achievement','power':'Power','conservation':'Conservation','openness':'Openness to change','selftransc':'Self-transcendence','selfenh':'Self-enhancement'}
T2=rd('main_text/table2_2013_2022_2024').set_index('indicator')
order=list(T2.loc[MTV].sort_values('diff_1322').index)
mn=lambda x: "0%" if abs(x)<0.5 else f"{x:+.0f}%".replace('-','−')

# ---------- Figure 2: observed change 2013 -> January 2022 and the part due to the changed make-up of the sample ----------
KB=rd('main_text/composition_kob'); KB=KB[(KB.scale=='rating')&(KB.transition=='2013-2022')].set_index('indicator').loc[order]
fig,ax=plt.subplots(figsize=(6.4,4.2)); y=np.arange(len(order)); hgt=0.36
ax.barh(y+hgt/2,KB.total,height=hgt,color='0.72',label='Observed change in the mean')
ax.barh(y-hgt/2,KB.composition,height=hgt,color=C1,label='Part due to the changed make-up of the sample')
ax.errorbar(KB.composition,y-hgt/2,xerr=[KB.composition-KB.composition_lo,KB.composition_hi-KB.composition],fmt='none',ecolor='0.2',elinewidth=0.8,capsize=1.5)
ax.axvline(0,color='0.4',lw=0.8); ax.set_yticks(y); ax.set_yticklabels([MTL[v] for v in order]); ax.set_xlabel('Change in rating, July 2013 → January 2022 (points on the 1–6 scale)')
ax.set_title('The changed make-up of the sample accounts for little of the change',loc='left')
fig.legend(*ax.get_legend_handles_labels(),loc='lower center',ncol=2,frameon=False,bbox_to_anchor=(0.5,-0.01)); fig.tight_layout(rect=(0,0.06,1,1)); savecheck(fig,'fig_composition_en.png')

# ---------- Figure 3: the four value groups by birth cohort ----------
CMT=rd('main_text/cohort_means'); CMT=CMT[CMT.scale=='rating']; COHS=['before 1950','1950-64','1965-79','1980-94','1995 and later']; COHL=['before\n1950','1950–64','1965–79','1980–94','1995\nand later']
YC={2013:'#7f8c8d',2022:C1,2024:C2}; YL={2013:'July–August 2013',2022:'January–February 2022',2024:'May–July 2024'}
fig,axes=plt.subplots(2,2,figsize=(7.4,5.6),sharex=True,sharey=True)
for ax,(g,let) in zip(axes.ravel(),[('selfenh','a'),('selftransc','b'),('openness','c'),('conservation','d')]):
    for yr in (2013,2022,2024):
        c=CMT[CMT.year==yr].set_index('cohort').loc[COHS]; ax.plot(range(5),c[g],marker='o',ms=4,lw=1.5,color=YC[yr],ls='--' if yr==2024 else '-',label=YL[yr])
    ax.set_title(f'{let}  {MTL[g]}',loc='left'); ax.set_xticks(range(5)); ax.set_xticklabels(COHL)
for ax in axes[:,0]: ax.set_ylabel('Mean rating (1–6)')
for ax in axes[1,:]: ax.set_xlabel('Year of birth',labelpad=6)
fig.legend(*axes[0,0].get_legend_handles_labels(),loc='lower center',ncol=3,frameon=False,bbox_to_anchor=(0.5,-0.01)); fig.tight_layout(rect=(0,0.05,1,1)); savecheck(fig,'fig_cohorts_en.png')

# ---------- Figure 4: change in the priority of the four value groups by macro-region, 2013 -> January 2022 ----------
RGT=rd('main_text/regions_change'); RGT=RGT[RGT.scale=='priority'].set_index(['indicator','macro']); MAC=['West','Centre','South','East']; MC={'West':'#1f77b4','Centre':'#2ca02c','South':'#e6842a','East':'#8e44ad'}; MM={'West':'o','Centre':'s','South':'^','East':'D'}
GRP=['selfenh','selftransc','openness','conservation']
fig,ax=plt.subplots(figsize=(6.4,3.9))
for j,mk in enumerate(MAC):
    yy=np.arange(len(GRP))+(j-1.5)*0.17; d=np.array([RGT.loc[(g,mk),'diff'] for g in GRP]); lo=np.array([RGT.loc[(g,mk),'lo'] for g in GRP]); hi=np.array([RGT.loc[(g,mk),'hi'] for g in GRP])
    ax.errorbar(d,yy,xerr=[d-lo,hi-d],fmt=MM[mk],color=MC[mk],ms=4.5,elinewidth=1,capsize=1.5,label=mk)
ax.axvline(0,color='0.4',lw=0.8); ax.set_yticks(range(len(GRP))); ax.set_yticklabels([MTL[g] for g in GRP]); ax.invert_yaxis()
ax.set_xlabel('Change in priority, July 2013 → January 2022 (points)'); ax.set_title('Self-enhancement lost priority in all four macro-regions',loc='left')
fig.legend(*ax.get_legend_handles_labels(),loc='lower center',ncol=4,frameon=False,bbox_to_anchor=(0.5,-0.01),title=None); fig.tight_layout(rect=(0,0.07,1,1)); savecheck(fig,'fig_regions_en.png')

# ---------- Appendix Figure A1: displacement (the panel half of this figure was removed with the panel section, 28 Nov 2026) ----------
DS=rd('displaced_vs_stayers').set_index('var')
fig,ax=plt.subplots(figsize=(7,5.5))
items=[i for i in V10+HO if i in DS.index]; y=np.arange(len(items)); s=DS.loc[items]
ratio=(s.beta_adj_origin/s.b_adj_origin).replace([np.inf,-np.inf],np.nan).fillna(1.0)   # scale factor raw→SD taken from the table's own columns
ax.errorbar(s.beta_adj_origin,y,xerr=1.96*s.se_adj_origin*ratio.abs(),fmt='o',color=C1,ms=4,capsize=1.5)
for yy,p in zip(y,s.p_adj_origin):
    if p<.05: ax.plot(s.beta_adj_origin.iloc[yy],yy,'o',color=C1,ms=7,mfc=C1)
ax.set_yticks(y); ax.set_yticklabels([EN[v] for v in items]); ax.invert_yaxis(); ax.axvline(0,color='0.5',lw=0.8); ax.axhline(9.5,color='0.85',lw=0.8); ax.margins(x=0.1)
ax.set_xlabel('Displaced minus non-displaced, 2024 (SD units, ±95% CI)'); ax.set_title('Internally displaced respondents differ little in values from others',loc='left')
savecheck(fig,'fig_displacement_en.png')

# ---------- Appendix Figure A2: what the shift is made of (reweighting decomposition) ----------
S=rd('sources_of_change').set_index(['transition','outcome','component'])
ROWS=[('total_observed','Observed change (all territory surveyed)','#1f2933'),('territory','Loss of Crimea and Donbas from the sample','#9aa1a9'),
      ('block_A','Age, sex, education, settlement type, region','#9aa1a9'),('block_B','Occupation, work, supervisory position, household','#9aa1a9'),
      ('block_C','Language at home, denomination, religiosity','#c8a27a'),('block_D','Vote in the last national election','#c8a27a'),
      ('displacement','Internally displaced (2024 only)','#9aa1a9'),('within_after_ABCD','Change within groups alike on all of the above','#b2182b')]
fig,axes=plt.subplots(2,2,figsize=(12,7.2),sharex=True,sharey=True)
PANELS=[('y','2013→2022','a  Self-transcendence minus self-enhancement, 2013 → Jan 2022'),('y','2022→2024','b  Self-transcendence minus self-enhancement, Jan 2022 → 2024'),
        ('x','2013→2022','c  Openness minus conservation, 2013 → Jan 2022'),('x','2022→2024','d  Openness minus conservation, Jan 2022 → 2024')]
for ax,(o,tr,ttl) in zip(axes.flat,PANELS):
    yy=np.arange(len(ROWS))
    for i,(c,lab,col) in enumerate(ROWS):
        r=S.loc[(tr,o,c)]; ax.barh(i,r.est,color=col,height=0.62,zorder=2)
        if np.isfinite(r.lo): ax.plot([r.lo,r.hi],[i,i],color='0.25',lw=1.1,zorder=3,solid_capstyle='butt'); ax.plot([r.lo,r.lo],[i-0.12,i+0.12],color='0.25',lw=1.1); ax.plot([r.hi,r.hi],[i-0.12,i+0.12],color='0.25',lw=1.1)
    ax.axvline(0,color='0.3',lw=0.8); ax.set_title(ttl,loc='left'); ax.set_yticks(yy); ax.set_yticklabels([l for _,l,_ in ROWS]); ax.invert_yaxis() if ax is axes.flat[0] else None
for ax in axes[1]: ax.set_xlabel('Contribution to the change (scale points)')
fig.suptitle('Same scale in all panels. Grey: who is in the sample; beige: language, religion and vote, which changed together with values; red: change within groups. Bars: 95% bootstrap intervals.',x=0.01,ha='left',fontsize=8,color='0.3')
fig.tight_layout(rect=(0,0,1,0.97))
savecheck(fig,'fig_sources_of_change_en.png')
print(sorted(os.listdir(OUT)))
