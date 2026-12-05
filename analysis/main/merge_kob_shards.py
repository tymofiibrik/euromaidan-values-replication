# -*- coding: utf-8 -*-
"""Merge <handoff>/kob_shard_*.csv -> <OUT>/decomp_kob.csv (and *_noinc -> <OUT>/decomp_kob_noincome.csv) and add the
standardising columns: sd_2013 (weighted SD of the outcome in 2013 on the analytic sample, used for both the weighted
and the unweighted rows), total_d, E2_d, share_E2 and an English label. If no shards are present, the existing output
file is (re)annotated in place.
Usage: python code/merge_kob_shards.py [kob|noinc]   (WEIGHT_SCHEME selects the folders, see wscheme.py)"""
import sys, os, glob, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import wscheme, composition as cp
kind = sys.argv[1] if len(sys.argv) > 1 else 'kob'
pat, out = ((wscheme.HAND + '/kobnoinc_shard_*.csv', wscheme.OUT + '/decomp_kob_noincome.csv') if kind == 'noinc'
            else (wscheme.HAND + '/kob_shard_*.csv', wscheme.OUT + '/decomp_kob.csv'))
files = sorted(glob.glob(pat))
d = pd.concat([pd.read_csv(f) for f in files], ignore_index=True) if files else pd.read_csv(out)
h = cp.prep(wscheme.apply(pd.read_csv('data/values_harmonized_2013_2022_2024.csv', low_memory=False)))
def sd13(o):
    g = h[(h.wave == 'R6') & h[o].notna()]; mu = cp.wmean(g[o].values, g.w_any.values)
    return float(np.sqrt(cp.wmean((g[o].values - mu) ** 2, g.w_any.values)))
EN = {'v_conformity': 'Conformity', 'v_tradition': 'Tradition', 'v_security': 'Security', 'v_benevolence': 'Benevolence', 'v_universalism': 'Universalism',
      'v_selfdirection': 'Self-direction', 'v_stimulation': 'Stimulation', 'v_hedonism': 'Hedonism', 'v_achievement': 'Achievement', 'v_power': 'Power',
      'ho_conservation': 'Conservation', 'ho_openness': 'Openness to change', 'ho_selftransc': 'Self-transcendence', 'ho_selfenh': 'Self-enhancement',
      'euftf': 'Support for further EU unification', 'trstep': 'Trust: European Parliament', 'trstun': 'Trust: United Nations', 'trstprl': 'Trust: parliament',
      'trstplc': 'Trust: police', 'stfdem': 'Satisfaction: democracy', 'ppltrst': 'Interpersonal trust', 'rlgdgr': 'Religiosity'}
sd = {o: sd13(o) for o in d.outcome.unique()}
d['label'] = d.outcome.map(EN); d['sd_2013'] = d.outcome.map(sd); d['total_d'] = d.total / d.sd_2013; d['E2_d'] = d.E2 / d.sd_2013
d['share_E2'] = np.where(d.total.abs() > 1e-9, d.E2 / d.total, np.nan)
d.to_csv(out, index=False); print(out, len(files), 'shards', len(d), 'rows')
