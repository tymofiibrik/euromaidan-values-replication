"""Adds harmonised socio-economic, identity and political covariates from the national ESS files to the analysis file.
Usage: python prep_covariates.py <values_harmonized_2013_2022_2024.csv> <ESS6UA.sav> <ESS10UAe3_0.sav> <ESS_R11_Ukraine_MainQuest_final.sav>
Output: data/values_enriched_covariates.csv (one row per respondent, linked by idno within round; 100% of rows link).
Run from article_A_values/analysis after code/00_attach_weights.py; the output is shipped, so later stages run without the raw files.

New variables (all categorical, 'NA' kept as its own category so no respondent is dropped):
  class5   ISCO-08 major group of current or last job: 1-2 managers & professionals; 0,3-4 associate professionals, clerks, armed forces;
           5 service & sales; 6-7 skilled agricultural & craft; 8-9 operators & elementary; NA never worked / not coded
  paidwork paid work in the last 7 days (pdwrk)           selfemp  self-employed or family business (emplrel 2-3)
  superv   supervises other employees (jbspv)              inc5     household income quintile from deciles (hinctnta), NA kept
  married  legally married                                 hh3      household size 1 / 2-3 / 4+
  lang3    language spoken at home: Ukrainian / Russian / both or other. R6, R11: first and second language mentioned (lnghom1-2);
           R10: multiple-choice marks (lnghomua, lnghomru)
  den6     denomination: UOC-MP / Kyiv patriarchate-OCU (incl. UAOC in 2013) / Orthodox other or unspecified / Greek Catholic /
           other religion / no religion
  relig3   religiosity 0-3 / 4-6 / 7-10 (rlgdgr)
  party3   vote in the last national election: parties oriented to Russia (2012: Party of Regions, Communist Party; 2019: Opposition
           Platform - For Life, Opposition Bloc, Party of Shariy) / other party / did not vote, not eligible or no answer
"""
import sys, numpy as np, pandas as pd, pyreadstat

F, P6, P10, P11 = sys.argv[1:5]
v = pd.read_csv(F, low_memory=False)

def rd(p, cols):
    try: d, m = pyreadstat.read_sav(p, usecols=cols)
    except Exception: d, m = pyreadstat.read_sav(p, usecols=cols, encoding='cp1251')
    return d
S = {'R6': rd(P6, ['idno', 'isco08', 'emplrel', 'jbspv', 'lnghom1', 'lnghom2', 'rlgdnua', 'prtvtcua']),
     'R10': rd(P10, ['idno', 'isco08', 'emplrel', 'jbspv', 'lnghomua', 'lnghomru', 'rlgdnua', 'prtvteua']),
     'R11': rd(P11, ['idno', 'isco08', 'emplrel', 'jbspv', 'lnghom1', 'lnghom2', 'rlgdnUA', 'prtvtUA'])}
out = []
for w, d in S.items():
    d = d.copy(); d['wave'] = w
    isco = pd.to_numeric(d.isco08, errors='coerce'); g = (isco // 1000).where(isco.between(0, 9999))
    d['class5'] = np.select([g.isin([1, 2]), g.isin([0, 3, 4]), g == 5, g.isin([6, 7]), g.isin([8, 9])],
                            ['1 керівники, професіонали', '2 фахівці, службовці', '3 сфера послуг, торгівля', '4 кваліфіковані робітники, аграрії', '5 оператори, некваліфіковані'], 'NA')
    d['selfemp'] = np.where(d.emplrel.isin([2, 3]), '1', np.where(d.emplrel == 1, '0', 'NA'))
    d['superv'] = np.where(d.jbspv == 1, '1', np.where(d.jbspv == 2, '0', 'NA'))
    if w == 'R10':
        ua, ru = d.lnghomua == 1, d.lnghomru == 1
    else:
        l1, l2 = d.lnghom1.astype(str).str.upper(), d.lnghom2.astype(str).str.upper()
        ua, ru = (l1 == 'UKR') | (l2 == 'UKR'), (l1 == 'RUS') | (l2 == 'RUS')
    d['lang3'] = np.select([ua & ~ru, ru & ~ua], ['українська', 'російська'], 'обидві або інша')
    den = d.rlgdnUA if w == 'R11' else d.rlgdnua
    if w == 'R6':   M = {1: 'УПЦ МП', 2: 'Київський патріархат / ПЦУ', 3: 'Київський патріархат / ПЦУ', 4: 'православні інші', 5: 'греко-католики'}
    elif w == 'R10': M = {30: 'УПЦ МП', 20: 'Київський патріархат / ПЦУ', 40: 'православні інші', 50: 'православні інші', 10: 'греко-католики'}
    else:           M = {2: 'УПЦ МП', 1: 'Київський патріархат / ПЦУ', 3: 'православні інші', 4: 'греко-католики'}
    d['den6'] = den.map(M)
    d['party_raw'] = d[[c for c in d.columns if c.startswith('prtv')][0]]
    RU = {'R6': [3, 5], 'R10': [2, 8, 12], 'R11': [2, 8]}[w]
    d['party3'] = np.where(d.party_raw.isin(RU), 'орієнтовані на Росію', np.where(d.party_raw.between(1, 50) & ~d.party_raw.isin(RU), 'інші партії', 'не голосував / НВ'))
    out.append(d[['idno', 'wave', 'class5', 'selfemp', 'superv', 'lang3', 'den6', 'party3']].assign(_den_raw=den))
X = pd.concat(out)
v = v.merge(X, on=['idno', 'wave'], how='left', validate='1:1')
assert v.class5.notna().all(), 'unlinked rows'
# denomination: no religion / other religion
v['den6'] = np.where(v.rlgblg == 2, 'без релігії', np.where(v.den6.isna() & (v.rlgblg == 1), 'інші релігії', v.den6))
v['den6'] = v.den6.fillna('NA')
v['paidwork'] = v.pdwrk.map({1: '1', 0: '0'}).fillna('NA')
dec = pd.to_numeric(v.hinctnta, errors='coerce'); v['inc5'] = ((dec + 1) // 2).astype('Int64').astype(str).replace({'<NA>': 'NA'})
v['married'] = v.married.map({1: '1', 0: '0'}).fillna('NA') if 'married' in v else 'NA'
hh = pd.to_numeric(v.hhmmb, errors='coerce'); v['hh3'] = np.select([hh == 1, hh.between(2, 3), hh >= 4], ['1', '2-3', '4+'], 'NA')
rg = pd.to_numeric(v.rlgdgr, errors='coerce'); v['relig3'] = np.select([rg <= 3, rg.between(4, 6), rg >= 7], ['0-3', '4-6', '7-10'], 'NA')
v.drop(columns=['_den_raw']).to_csv('data/values_enriched_covariates.csv', index=False)
print(v.groupby('wave')[['class5', 'lang3', 'den6', 'party3', 'inc5']].agg(lambda s: s.value_counts(normalize=True).round(2).to_dict()).T.to_string())
