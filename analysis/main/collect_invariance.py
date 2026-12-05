# -*- coding: utf-8 -*-
"""Collects the lavaan results into <output>/: invariance_fit.csv (configural, metric, scalar; scaled chi-square, robust
CFI/RMSEA, SRMR and the change in robust CFI), invariance_partial_fit.csv and latent_means_partial.csv (from invariance_scores.R).
Usage (from article_A_values/analysis): python code/collect_invariance.py"""
import shutil, pandas as pd
a = pd.read_csv('handoff/invariance_fit_all.csv').set_index('model')
o = pd.DataFrame({'model': a.index, 'chisq': a['chisq.scaled'].values, 'df': a['df'].astype(int).values, 'cfi': a['cfi.robust'].values,
                  'rmsea': a['rmsea.robust'].values, 'srmr': a['srmr'].values})   # robust CFI and RMSEA, as in the partial-scalar file
o['dCFI'] = o.cfi.diff().round(4)
o.to_csv('output/invariance_fit.csv', index=False)
a.reset_index().to_csv('output/invariance_fit_all_measures.csv', index=False)
for f in ('invariance_partial_fit.csv', 'latent_means_partial.csv'): shutil.copy('handoff/' + f, 'output/' + f)
for f in ('invariance_weighted_fit.csv', 'latent_means_partial_weighted.csv'):
    try: shutil.copy('handoff/' + f, 'output/' + f)
    except FileNotFoundError: pass
print(o.to_string())
