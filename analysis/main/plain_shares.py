# -*- coding: utf-8 -*-
"""Plain-language shares of people that accompany the standardised coefficients in the text (common territory, weighted).
(a) share of respondents who say a portrait is 'like me' or 'very much like me' (answers 1-2 of 6), by round;
(b) share of respondents in each round whose score lies below the 2013 weighted median of the same indicator;
(c) share of respondents who rank self-transcendence above self-enhancement (y > 0) and openness above conservation (x > 0).
Writes <OUT>/plain_shares.csv. Usage (from article_A_values/analysis): python code/plain_shares.py"""
import sys, os, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import wscheme
h = wscheme.apply(pd.read_csv('data/values_harmonized_2013_2022_2024.csv', low_memory=False)); h = h[h.common23 == True]
ITEMS = {'imprich': 'important to be rich, have money and expensive things', 'iprspot': 'important to get respect from others',
         'ipsuces': 'important to be successful and that people recognise achievements', 'ipshabt': 'important to show abilities and be admired',
         'ipeqopt': 'important that people are treated equally and have equal opportunities', 'ipudrst': 'important to understand different people',
         'impenv': 'important to care for nature and environment', 'impfree': 'important to make own decisions and be free',
         'ipcrtiv': 'important to think new ideas and be creative', 'impsafe': 'important to live in secure and safe surroundings',
         'ipstrgv': 'important that government is strong and ensures safety', 'ipfrule': 'important to do what is told and follow rules'}
SCORES = ['v_power', 'v_achievement', 'v_universalism', 'v_selfdirection', 'v_security', 'ho_selfenh', 'ho_selftransc', 'ho_openness', 'ho_conservation']
def wshare(flag, w):
    m = flag.notna() & w.notna(); return float(np.average(flag[m].astype(float), weights=w[m])), int(m.sum())
def wmedian(x, w):
    m = x.notna() & w.notna(); x, w = x[m].values, w[m].values; o = np.argsort(x); cw = np.cumsum(w[o]) / w.sum(); return float(x[o][np.searchsorted(cw, 0.5)])
rows = []
for wv, yr in [('R6', 2013), ('R10', 2022), ('R11', 2024)]:
    g = h[h.wave == wv]
    for it, lab in ITEMS.items():
        v = g[it].where(g[it].isin([1, 2, 3, 4, 5, 6])); s, n = wshare((v <= 2).where(v.notna()), g.w_any)
        rows.append(dict(kind='like me (answers 1-2)', var=it, label=lab, year=yr, share=s, n=n))
    for sc in SCORES:
        med = wmedian(h[h.wave == 'R6'][sc], h[h.wave == 'R6'].w_any); s, n = wshare((g[sc] < med).where(g[sc].notna()), g.w_any)
        rows.append(dict(kind='below the 2013 median', var=sc, label=sc, year=yr, share=s, n=n))
    y = g.ho_selftransc - g.ho_selfenh; x = g.ho_openness - g.ho_conservation
    for nm, z in [('self-transcendence above self-enhancement', y), ('openness above conservation', x)]:
        s, n = wshare((z > 0).where(z.notna()), g.w_any); rows.append(dict(kind='ranking', var=nm, label=nm, year=yr, share=s, n=n))
pd.DataFrame(rows).to_csv(wscheme.OUT + '/plain_shares.csv', index=False)
print(pd.DataFrame(rows).pivot_table(index=['kind', 'var'], columns='year', values='share').round(3).to_string())
