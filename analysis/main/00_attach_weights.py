# -*- coding: utf-8 -*-
"""Step 00. Attach the OFFICIAL ESS weights and design identifiers to the harmonised file.

Round 11 (2024): the national file ESS_R11_Ukraine_MainQuest_final.sav carries no sampling weight
(its `weighta` is body weight in kg). The integrated release ESS11 edition 4.2 does: for Ukraine
pspwght == dweight (design weight, no post-stratification), with 41 strata and 233 PSUs.
data/ess_r11_ukraine_official_weights.csv holds that weight linked 1:1 to the national file
(2,661 of 2,661; produced by code/attach_official_weights_r11.py from the raw files).
Round 10 (2022): Ukraine is not part of the integrated ESS10 file; stratum and PSU come from the
national release ESS10UAe3_0.sav (linked by idno). data/ess_r10_ukraine_design.csv is shipped so
that this step runs without the raw file.

Weight schemes written to the harmonised file (each sums to n within wave):
  w_official : R6 pspwght, R10 pspwght, R11 official dweight      <- MAIN specification (= w_any)
  w_raking   : R6 pspwght, R10 pspwght, R11 w_rake11 (home-made)  <- sensitivity
  w_design10 : R6 pspwght, R10 dweight, R11 official dweight      <- asymmetry check
  w_designall: R6 dweight, R10 dweight, R11 official dweight      <- asymmetry check (all design)
Usage (from article_A_values/analysis):  python code/00_attach_weights.py [path/to/ESS10UAe3_0.sav]
"""
import sys, os, numpy as np, pandas as pd
D = 'data/'
F = D + 'values_harmonized_2013_2022_2024.csv'
h = pd.read_csv(F, low_memory=False)
ow = pd.read_csv(D + 'ess_r11_ukraine_official_weights.csv')
assert ow.idno_national_file.is_unique and len(ow) == 2661
assert np.allclose(ow.pspwght, ow.dweight), 'R11 UA: pspwght should equal dweight'

# Round 10 design identifiers (optional refresh from the raw integrated file)
f10 = D + 'ess_r10_ukraine_design.csv'
if len(sys.argv) > 1 and os.path.exists(sys.argv[1]):
    import pyreadstat
    e10, _ = pyreadstat.read_sav(sys.argv[1], usecols=['idno', 'dweight', 'pspwght', 'prob', 'stratum', 'psu'])
    e10.to_csv(f10, index=False)
d10 = pd.read_csv(f10)

for c in ['stratum', 'psu', 'prob', 'w_official', 'w_raking', 'w_design10', 'w_designall']:
    if c in h.columns: h = h.drop(columns=c)
is6, is10, is11 = h.wave.eq('R6'), h.wave.eq('R10'), h.wave.eq('R11')

# R11: official weight + design
m11 = h.loc[is11, ['idno']].merge(ow, left_on='idno', right_on='idno_national_file', how='left', validate='1:1')
assert m11.dweight.notna().all()
h.loc[is11, 'dweight'] = m11.dweight.values
h.loc[is11, 'pspwght'] = m11.pspwght.values
h.loc[is11, 'stratum'] = m11.stratum.values
h.loc[is11, 'psu'] = m11.psu.values
h.loc[is11, 'prob'] = m11['prob'].values
# R10: design identifiers by idno; check that the weights agree with the national file
m10 = h.loc[is10, ['idno', 'dweight', 'pspwght']].merge(d10, on='idno', how='left', validate='1:1', suffixes=('', '_int'))
assert m10.stratum.notna().all(), 'R10 respondents without design identifiers'
print('R10 max |dweight national - integrated|:', float((m10.dweight - m10.dweight_int).abs().max()),
      '| pspwght:', float((m10.pspwght - m10.pspwght_int).abs().max()))
h.loc[is10, 'stratum'] = m10.stratum.values
h.loc[is10, 'psu'] = m10.psu.values
h.loc[is10, 'prob'] = m10['prob'].values

def norm(w):  # rescale to mean 1 among non-missing
    return w / w.mean()
h['w_official'] = np.nan; h['w_raking'] = np.nan; h['w_design10'] = np.nan; h['w_designall'] = np.nan
for msk in (is6, is10):
    h.loc[msk, 'w_official'] = norm(h.loc[msk, 'pspwght']); h.loc[msk, 'w_raking'] = norm(h.loc[msk, 'pspwght'])
h.loc[is11, 'w_official'] = norm(h.loc[is11, 'dweight'])
h.loc[is11, 'w_raking'] = h.loc[is11, 'w_rake11']
h.loc[is6, 'w_design10'] = norm(h.loc[is6, 'pspwght'])
h.loc[is10, 'w_design10'] = norm(h.loc[is10, 'dweight'])
h.loc[is11, 'w_design10'] = norm(h.loc[is11, 'dweight'])
for msk in (is6, is10, is11):
    h.loc[msk, 'w_designall'] = norm(h.loc[msk, 'dweight'])
h['w_any'] = h['w_official']          # main specification
h['w'] = h['w_official']

def kish(w): w = w.dropna(); return w.sum() ** 2 / (w ** 2).sum()
r11 = h[is11]; ok = r11.w_rake11.notna()
meta = dict(n_r11=int(is11.sum()), kish_official_r11=float(kish(r11.w_official)), kish_raking_r11=float(kish(r11.w_raking)),
            deff_official_r11=float(len(r11) / kish(r11.w_official)), n_rake_missing=int((~ok).sum()),
            corr_official_raking=float(np.corrcoef(r11.w_official[ok], r11.w_raking[ok])[0, 1]),
            strata_r11=int(r11.stratum.nunique()), psu_r11=int(r11.psu.nunique()),
            strata_r10=int(h[is10].stratum.nunique()), psu_r10=int(h[is10].psu.nunique()),
            kish_psp_r10=float(kish(h.loc[is10, 'pspwght'])), kish_dw_r10=float(kish(h.loc[is10, 'dweight'])),
            kish_psp_r6=float(kish(h.loc[is6, 'pspwght'])),
            corr_psp_dw_r10=float(np.corrcoef(h.loc[is10, 'pspwght'], h.loc[is10, 'dweight'])[0, 1]),
            w_official_min=float(r11.w_official.min()), w_official_max=float(r11.w_official.max()),
            w_raking_min=float(r11.w_raking.min()), w_raking_max=float(r11.w_raking.max()))
import json; os.makedirs('output', exist_ok=True)
json.dump(meta, open('output/weights_meta.json', 'w'), indent=1)
h.to_csv(F, index=False)
print(json.dumps(meta, indent=1))
