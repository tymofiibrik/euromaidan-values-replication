# -*- coding: utf-8 -*-
"""Figure: Ukraine's path on the two Schwartz axes, 2005-2024, against the other countries of ESS round 11.

Reads  <OUT>/value_map_all_rounds.csv and <OUT>/value_map_ukraine_common.csv (written by value_map_coordinates.py).
Writes ../paper_en/figures/fig_ukraine_value_map.png (300 dpi), <OUT>/value_map_plotted.csv, <OUT>/value_map_numbers.json.
Hollow points (2005-2011): integrated ESS files, whole surveyed territory, weight-only SEs (not drawn).
Filled points (2013, 2022, 2024): the paper's estimates on the 23 oblasts surveyed in all three rounds; 95% intervals
from design-based SEs for 2022 and 2024 and from the weight-only SE for 2013 (round 6 has no design identifiers on file).
Usage (from article_A_values/analysis): python code/fig_value_map.py
"""
import sys, os, json, numpy as np, pandas as pd
import matplotlib as mpl; mpl.use('Agg'); import matplotlib.pyplot as plt
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))) if '__file__' in globals() else None
import wscheme
try: apply_figure_style(sizes=(9, 8, 7))
except NameError: plt.rcParams.update({'font.size': 9, 'axes.titlesize': 9, 'axes.labelsize': 9, 'xtick.labelsize': 7, 'ytick.labelsize': 7,
                                       'font.family': 'sans-serif', 'axes.spines.top': False, 'axes.spines.right': False})
OUT = wscheme.OUT
A = pd.read_csv(OUT + '/value_map_all_rounds.csv'); U = pd.read_csv(OUT + '/value_map_ukraine_common.csv').set_index('wave')
ua = A[A.cntry == 'UA'].sort_values('round')
YEAR = {2: 2005, 3: 2006, 4: 2009, 5: 2011}            # first fieldwork year of each Ukrainian round
pre = ua[ua['round'] <= 5][['round', 'x', 'y', 'x_se', 'y_se', 'n']].copy()
pre['year'] = pre['round'].map(YEAR); pre['territory'] = 'whole surveyed territory'; pre['se_type'] = 'weight-only'
pap = pd.DataFrame({'round': [6, 10, 11], 'year': [2013, 2022, 2024], 'x': U.x.values, 'y': U.y.values,
                    'x_se': [U.loc['R6', 'x_se'], U.loc['R10', 'x_se_design'], U.loc['R11', 'x_se_design']],
                    'y_se': [U.loc['R6', 'y_se'], U.loc['R10', 'y_se_design'], U.loc['R11', 'y_se_design']], 'n': U.n.values,
                    'territory': '23 oblasts surveyed in all three rounds', 'se_type': ['weight-only', 'design-based', 'design-based']})
P = pd.concat([pre, pap], ignore_index=True)
EU = A[(A['round'] == 11) & (A.cntry != 'UA')][['cntry', 'x', 'y', 'n']].copy()
pd.concat([P.assign(cntry='UA'), EU.assign(round=11, territory='ESS round 11, other countries')], ignore_index=True).to_csv(OUT + '/value_map_plotted.csv', index=False)

d = lambda a, b, c: float(P.loc[P.year == b, c].iloc[0] - P.loc[P.year == a, c].iloc[0])
se = lambda a, b, c: float(np.hypot(P.loc[P.year == b, c + '_se'].iloc[0], P.loc[P.year == a, c + '_se'].iloc[0]))
NUM = {}
for a, b in [(2005, 2013), (2013, 2022), (2022, 2024)]:
    for c in 'xy':
        NUM[f'd{c}_{a}_{b}'] = d(a, b, c); NUM[f'd{c}_{a}_{b}_se'] = se(a, b, c)
r6w = ua[ua['round'] == 6].iloc[0]; r10w = ua[ua['round'] == 10].iloc[0]
NUM.update(n_other=int(len(EU)), median_other_x=float(EU.x.median()), median_other_y=float(EU.y.median()),
           r6_whole_minus_common_x=float(r6w.x - U.loc['R6', 'x']), r6_whole_minus_common_y=float(r6w.y - U.loc['R6', 'y']),
           r10_whole_minus_common_x=float(r10w.x - U.loc['R10', 'x']), r10_whole_minus_common_y=float(r10w.y - U.loc['R10', 'y']),
           n_below_ua_y_2024=int((EU.y < U.loc['R11', 'y']).sum()), n_below_ua_x_2024=int((EU.x < U.loc['R11', 'x']).sum()),
           n_below_ua_y_2013=int((EU.y < U.loc['R6', 'y']).sum()),
           below_ua_y_2024=sorted(EU.cntry[EU.y < U.loc['R11', 'y']]), below_ua_x_2024=sorted(EU.cntry[EU.x < U.loc['R11', 'x']]),
           x_2024=float(U.loc['R11', 'x']), y_2024=float(U.loc['R11', 'y']), x_2013=float(U.loc['R6', 'x']), y_2013=float(U.loc['R6', 'y']),
           x_2005=float(P.x[0]), y_2005=float(P.y[0]), x_2022=float(U.loc['R10', 'x']), y_2022=float(U.loc['R10', 'y']),
           years=[int(v) for v in P.year], n_ua=[int(v) for v in P.n])
json.dump(NUM, open(OUT + '/value_map_numbers.json', 'w'), indent=1)

RED, BLUE, GREY = '#b2182b', '#2166ac', '#9aa1a9'
CO = {'LT': (3.5, -8, 'left'), 'SI': (-3.5, 2.5, 'right'), 'BG': (-3.5, 2.5, 'right')}   # label offsets for countries that sit close together
OFF = {2005: (-8, 8, 'right'), 2006: (9, 6, 'left'), 2009: (-9, -3, 'right'), 2011: (0, -12, 'center'), 2013: (9, -11, 'left'), 2022: (13, -6, 'left'), 2024: (-13, 7, 'right')}
fig, ax = plt.subplots(figsize=(7.2, 6.0))
ax.scatter(EU.x, EU.y, s=16, color=GREY, zorder=2, label='Other countries, ESS round 11 (2023–24)', linewidths=0)
for r in EU.itertuples():
    dx, dy, ha = CO.get(r.cntry, (3.5, 2.5, 'left'))
    ax.annotate(r.cntry, (r.x, r.y), xytext=(dx, dy), textcoords='offset points', ha=ha, fontsize=7, color='#7b838c', zorder=2)
xs, ys = P.x.values, P.y.values
for i in range(len(P) - 1):
    col = BLUE if P.year.iloc[i + 1] <= 2013 else RED
    ax.annotate('', xy=(xs[i + 1], ys[i + 1]), xytext=(xs[i], ys[i]), arrowprops=dict(arrowstyle='-|>', color=col, lw=1.8, shrinkA=5, shrinkB=5, mutation_scale=11), zorder=4)
a = P[P.year <= 2011]; b = P[P.year >= 2013]
ax.scatter(a.x, a.y, s=52, facecolors='white', edgecolors=BLUE, linewidths=1.6, zorder=5, label='Ukraine 2005–2011, whole surveyed territory')
ax.errorbar(b.x, b.y, xerr=1.96 * b.x_se, yerr=1.96 * b.y_se, fmt='none', ecolor=RED, elinewidth=1.1, zorder=5)
ax.scatter(b.x, b.y, s=58, color=RED, zorder=6, label='Ukraine 2013, 2022, 2024, 23 common oblasts (95% intervals)', linewidths=0)
for r in P.itertuples():
    dx, dy, ha = OFF[r.year]
    ax.annotate(str(r.year), (r.x, r.y), xytext=(dx, dy), textcoords='offset points', ha=ha, va='center', fontsize=8, fontweight='bold', color=BLUE if r.year <= 2011 else RED, zorder=7)
ax.set_xlabel('Openness to change minus conservation'); ax.set_ylabel('Self-transcendence minus self-enhancement')
ax.set_title('Between 2013 and 2022 Ukraine reversed its earlier direction on the vertical axis', loc='left')
ax.margins(0.07); x0, x1 = ax.get_xlim(); y0, y1 = ax.get_ylim()
ax.text(x0 + 0.015 * (x1 - x0), y1, 'care for others ↑', ha='left', va='top', fontsize=7, color='#555')
ax.text(x0 + 0.015 * (x1 - x0), y0 + 0.01 * (y1 - y0), 'status and success ↓', ha='left', va='bottom', fontsize=7, color='#555')
ax.text(x1, y0 + 0.01 * (y1 - y0), 'new experience and autonomy →', ha='right', va='bottom', fontsize=7, color='#555')
ax.legend(loc='upper left', frameon=False, fontsize=8, bbox_to_anchor=(0.0, 0.93), handletextpad=0.3)
try: set_frame(ax)
except NameError: pass
fig.tight_layout()
os.makedirs('../paper_en/figures', exist_ok=True)
fig.savefig('../paper_en/figures/fig_ukraine_value_map.png', dpi=300, bbox_inches='tight')
print(json.dumps({k: (round(v, 3) if isinstance(v, float) else v) for k, v in NUM.items()}))
