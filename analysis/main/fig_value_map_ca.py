# -*- coding: utf-8 -*-
"""Figure 1 of the article: Ukraine's path on the value map obtained by correspondence analysis (method of the public interactive map).

Reads  output/value_map_ca_all_rounds.csv, value_map_ca_value_positions.csv, value_map_ca_ukraine.csv, value_map_ca_numbers.json
       (written by value_map_ca.py; no raw data needed here).
Writes ../paper_en/figures/fig_value_map_ca.png (English, 300 dpi), output/fig_value_map_ca_uk.png (Ukrainian), output/value_map_ca_plotted.csv.
Grey points: the other countries of ESS round 11. The ten values (column points of the analysis) are not drawn; their positions are in output/value_map_ca_value_positions.csv.
Ukraine: seven rounds with 95% bootstrap intervals; hollow = 2005-2011, filled = 2013, 2022, 2024. Axis limits and aspect are those of the public map.
Usage (from article_A_values/analysis): python code/fig_value_map_ca.py
"""
import json, numpy as np, pandas as pd
import matplotlib as mpl; mpl.use('Agg'); import matplotlib.pyplot as plt
try: apply_figure_style(sizes=(9, 8, 7))
except NameError: plt.rcParams.update({'font.size': 9, 'axes.titlesize': 9, 'axes.labelsize': 9, 'xtick.labelsize': 7, 'ytick.labelsize': 7, 'font.family': 'sans-serif', 'axes.spines.top': False, 'axes.spines.right': False})
OUT = 'output'
CA = pd.read_csv(f'{OUT}/value_map_ca_all_rounds.csv'); POS = pd.read_csv(f'{OUT}/value_map_ca_value_positions.csv', index_col=0)
UA = pd.read_csv(f'{OUT}/value_map_ca_ukraine.csv'); UA = UA[UA.plotted].sort_values('year').reset_index(drop=True); NUM = json.load(open(f'{OUT}/value_map_ca_numbers.json'))
EU = CA[(CA['round'] == 11) & (CA.cntry != 'UA')][['cntry', 'ca_x', 'ca_y', 'n']].reset_index(drop=True)
pd.concat([UA.assign(kind='Ukraine'), EU.assign(kind='other country, ESS round 11')], ignore_index=True).to_csv(f'{OUT}/value_map_ca_plotted.csv', index=False)

RED, BLUE, GREY = '#b2182b', '#2166ac', '#9aa1a9'
i1, i2 = [round(100 * v) for v in NUM['inertia_share'][:2]]
# Axis names follow the public interactive map: each dimension is named after the Schwartz opposition it is read as (Appendix C gives the correlations).
TXT = {'en': dict(x='Conservation  ←   →  Openness to change', y='Care for others  ←   →  Self-enhancement', title='Ukraine moved towards self-enhancement until 2013 and towards openness after it',
                  l1='Ukraine 2005–2011', l2='Ukraine 2013, 2022, 2024', l3='Other countries, 2023–24'),
       'uk': dict(x='Збереження  ←   →  Відкритість до змін', y='Турбота про інших  ←   →  Самоствердження', title='До 2013 року Україна рухалася до самоствердження, після 2013 року до відкритості',
                  l1='Україна 2005–2011', l2='Україна 2013, 2022, 2024', l3='Інші країни, 2023–24')}
assert NUM['steps_y_before_2013_all_up'] and NUM['dx_2013_2022'] - 1.96 * NUM['dx_2013_2022_se'] > 0        # the title's claim, tested on the numbers
YOFF = {2005: (-9, -9, 'right'), 2006: (-9, 0, 'right'), 2009: (-9, 0, 'right'), 2011: (-9, 3, 'right'), 2013: (-6, 11, 'right'), 2022: (0, 13, 'center'), 2024: (4, -13, 'left')}
CAND = [(4, 3, 'left', 'bottom'), (-4, 3, 'right', 'bottom'), (4, -3, 'left', 'top'), (-4, -3, 'right', 'top'), (0, 5, 'center', 'bottom'), (0, -5, 'center', 'top'), (6, 0, 'left', 'center'), (-6, 0, 'right', 'center')]

def draw(lang, path):
    t = TXT[lang]; k = 0 if lang == 'en' else 1
    fig, ax = plt.subplots(figsize=(7.4, 5.5))
    ax.axhline(0, color='#d0d4d8', lw=0.8, zorder=1); ax.axvline(0, color='#d0d4d8', lw=0.8, zorder=1)
    ax.scatter(EU.ca_x, EU.ca_y, s=14, color=GREY, zorder=2, label=t['l3'], linewidths=0)
    xs, ys = UA.ca_x.values, UA.ca_y.values
    for i in range(len(UA) - 1):
        ax.annotate('', xy=(xs[i + 1], ys[i + 1]), xytext=(xs[i], ys[i]), arrowprops=dict(arrowstyle='-|>', color=BLUE if UA.year[i + 1] <= 2013 else RED, lw=1.7, shrinkA=4, shrinkB=4, mutation_scale=10), zorder=5)
    a, b = UA[UA.year <= 2011], UA[UA.year >= 2013]
    ax.errorbar(UA.ca_x, UA.ca_y, xerr=1.96 * UA.se_x, yerr=1.96 * UA.se_y, fmt='none', ecolor=[BLUE if y <= 2011 else RED for y in UA.year], elinewidth=0.9, zorder=5)
    ax.scatter(a.ca_x, a.ca_y, s=40, facecolors='white', edgecolors=BLUE, linewidths=1.5, zorder=6, label=t['l1'])
    ax.scatter(b.ca_x, b.ca_y, s=46, color=RED, zorder=7, label=t['l2'], linewidths=0)
    ax.set_xlim(-0.10, 0.10); ax.set_ylim(-0.07, 0.07); ax.set_aspect('equal'); ax.set_xlabel(t['x']); ax.set_ylabel(t['y']); ax.set_title(t['title'], loc='left')
    placed = []
    for r in UA.itertuples():
        dx, dy, ha = YOFF[r.year]
        placed.append(ax.annotate(str(r.year), (r.ca_x, r.ca_y), xytext=(dx, dy), textcoords='offset points', ha=ha, va='center', fontsize=8, fontweight='bold', color=BLUE if r.year <= 2011 else RED, zorder=8))
    leg = ax.legend(loc='upper left', frameon=False, fontsize=8, handletextpad=0.3, borderaxespad=0.2, labelspacing=0.3)
    fig.tight_layout(); fig.canvas.draw(); rr = fig.canvas.get_renderer()
    boxes = [p.get_window_extent(rr) for p in placed] + [leg.get_window_extent(rr)]
    tt = np.linspace(0, 1, 9); seg = [np.column_stack([xs[i] + tt * (xs[i + 1] - xs[i]), ys[i] + tt * (ys[i + 1] - ys[i])]) for i in range(len(UA) - 1)]          # arrows
    for r in UA.itertuples(): seg += [np.column_stack([r.ca_x + (2 * tt - 1) * 1.96 * r.se_x, np.repeat(r.ca_y, 9)]), np.column_stack([np.repeat(r.ca_x, 9), r.ca_y + (2 * tt - 1) * 1.96 * r.se_y])]   # interval bars
    pts = np.vstack([ax.transData.transform(z) for z in [np.column_stack([EU.ca_x, EU.ca_y])] + seg])
    def place(x, y, s, **kw):
        best = None
        for dx, dy, ha, va in CAND:
            an = ax.annotate(s, (x, y), xytext=(dx, dy), textcoords='offset points', ha=ha, va=va, zorder=4, **kw); bb = an.get_window_extent(rr)
            cost = sum(bb.overlaps(o) for o in boxes) * 10 + int(((pts[:, 0] > bb.x0 - 1) & (pts[:, 0] < bb.x1 + 1) & (pts[:, 1] > bb.y0 - 1) & (pts[:, 1] < bb.y1 + 1)).sum()) * 3 + (0 if ax.bbox.contains(bb.x0, bb.y0) and ax.bbox.contains(bb.x1, bb.y1) else 50)
            if best is None or cost < best[0]:
                if best: best[1].remove()
                best = (cost, an, bb)
            else: an.remove()
            if cost == 0: break
        boxes.append(best[2]); return best[0]
    cost = sum(place(r.ca_x, r.ca_y, r.cntry, fontsize=7, color='#7b838c') for r in EU.sort_values('ca_y').itertuples())
    try: set_frame(ax)
    except NameError: pass
    fig.savefig(path, dpi=300, bbox_inches='tight'); return fig, cost

FIGS = {'en': draw('en', '../paper_en/figures/fig_value_map_ca.png'), 'uk': draw('uk', f'{OUT}/fig_value_map_ca_uk.png')}
print({k: v[1] for k, v in FIGS.items()})
