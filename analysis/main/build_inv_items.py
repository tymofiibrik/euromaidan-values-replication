# -*- coding: utf-8 -*-
"""Builds the inputs of the measurement-invariance scripts from the harmonised file (the original builder was not
saved with the first version of the package; this script replaces it and reproduces the shipped fit statistics).
Sample: respondents on the common territory (23 oblasts). Items are kept in the original ESS direction
(1 = very much like me ... 6 = not like me at all); invariance_scores.R reverses them.
Writes handoff/analytic.csv (rid, wave, 21 items, weights) and inv_items.csv (wave + 21 items, for invariance.R).
Usage (from article_A_values/analysis): python code/build_inv_items.py"""
import os, pandas as pd
ITEMS = ['ipcrtiv','imprich','ipeqopt','ipshabt','impsafe','impdiff','ipfrule','ipudrst','ipmodst','ipgdtim','impfree',
         'iphlppl','ipsuces','ipstrgv','ipadvnt','ipbhprp','iprspot','iplylfr','impenv','imptrad','impfun']
h = pd.read_csv('data/values_harmonized_2013_2022_2024.csv', low_memory=False)
h['rid'] = h.index
d = h[(h.common23 == True) & (h[ITEMS].notna().sum(axis=1) > 0)]
os.makedirs('handoff', exist_ok=True)
d[['rid', 'idno', 'wave'] + ITEMS + ['w_official', 'w_raking']].to_csv('handoff/analytic.csv', index=False)
d[['wave'] + ITEMS].to_csv('inv_items.csv', index=False)
print(d.groupby('wave').size().to_dict())
