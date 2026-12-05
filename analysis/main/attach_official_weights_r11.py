# -*- coding: utf-8 -*-
"""Attach OFFICIAL ESS Round 11 Ukraine weights to the national file used in article A.
Why: ESS_R11_Ukraine_MainQuest_final.sav has no sampling weight (its `weighta` is respondent body weight in kg).
The integrated release ess11e04_2 (edition 4.2, produced 2026-07-02) contains Ukraine (n=2661) with dweight, pspwght, pweight, anweight, prob, stratum, psu.
The two files use different idno values, so respondents are linked by interview start time + gender + five substantive answers (unique in both files; 2661/2661 matched 1:1).
Usage: python attach_official_weights_r11.py <national.sav> <ess11e04_2.parquet> <out.csv>"""
import sys, pandas as pd, pyreadstat
nat_path, int_path, out = sys.argv[1:4]
KEY = ['gndr','atchctr','euftf','trstep','stflife']
nat,_ = pyreadstat.read_sav(nat_path)
cols = ['cntry','idno','inwds','dweight','pspwght','pweight','anweight','prob','stratum','psu'] + KEY
ua = pd.read_parquet(int_path, columns=cols); ua = ua[ua.cntry == 'UA']
def key(d):
    t = pd.to_datetime(d.inwds).dt.strftime('%Y-%m-%d %H:%M:%S')
    return t + '|' + d[KEY].apply(pd.to_numeric, errors='coerce').fillna(-1).astype(int).astype(str).agg('|'.join, axis=1)
nat['k'] = key(nat); ua['k'] = key(ua)
assert nat.k.is_unique and ua.k.is_unique
m = nat[['idno','k']].merge(ua.drop(columns=['cntry','inwds']).rename(columns={'idno':'idno_integrated_ess11e04_2'}), on='k', how='left', validate='1:1')
assert m.pspwght.notna().all(), 'unmatched respondents'
m.rename(columns={'idno':'idno_national_file'}).drop(columns=['k']).drop(columns=KEY).to_csv(out, index=False)
print('matched', len(m))
