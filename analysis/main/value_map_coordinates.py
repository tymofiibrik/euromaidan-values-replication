# -*- coding: utf-8 -*-
"""Coordinates of every ESS country-round, and of Ukraine on the common territory, on the two Schwartz axes.

x = openness to change minus conservation;  y = self-transcendence minus self-enhancement.
Harmonisation is the package's own: the 21 portrait items are reversed (7 - x, higher = more important), the ten
values are item means centred on the respondent's mean over all valid items, the four higher-order scores are
means of their values (hedonism assigned to openness). For the map a respondent needs at least 16 valid items
(the paper's tables require 17; MIN_ITEMS below). Country-round means are weighted with pspwght.

Sources
  rounds 1-9 and 11, all countries : integrated ESS files <essdir>/ess<round>e*.parquet (round 11 items carry the suffix 'a')
  Ukraine round 10, whole territory: national file ESS10UAe3_0.sav (Ukraine is not in the integrated round-10 file)
  other countries, round 10        : integrated ess10e03_3.parquet (interviewer-administered countries)
  Ukraine 2013, 2022, 2024, common territory (23 oblasts): data/values_harmonized_2013_2022_2024.csv with the
      weight scheme of wscheme.py (official by default); design-based SEs for 2022 and 2024, weight-only SE for 2013
      (round 6 has no design identifiers on file).

Writes <OUT>/value_map_all_rounds.csv, <OUT>/value_map_ukraine_common.csv, data/ua_pvq_items_r2_r5.csv (derived
extract used by the R replication) and, if the two supplied reference CSVs are given, <OUT>/value_map_check.csv.
Usage (from article_A_values/analysis):
  python code/value_map_coordinates.py <essdir> <ESS10UAe3_0.sav> [ref_all_rounds.csv ref_ukraine_common.csv]
"""
import sys, os, glob, re, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import wscheme
from design_se import design_mean

MIN_ITEMS = 16
ITEMS = ['ipcrtiv', 'imprich', 'ipeqopt', 'ipshabt', 'impsafe', 'impdiff', 'ipfrule', 'ipudrst', 'ipmodst', 'ipgdtim', 'impfree',
         'iphlppl', 'ipsuces', 'ipstrgv', 'ipadvnt', 'ipbhprp', 'iprspot', 'iplylfr', 'impenv', 'imptrad', 'impfun']
VAL = {'security': ['impsafe', 'ipstrgv'], 'conformity': ['ipfrule', 'ipbhprp'], 'tradition': ['ipmodst', 'imptrad'],
       'benevolence': ['iphlppl', 'iplylfr'], 'universalism': ['ipeqopt', 'ipudrst', 'impenv'],
       'selfdirection': ['ipcrtiv', 'impfree'], 'stimulation': ['impdiff', 'ipadvnt'], 'hedonism': ['ipgdtim', 'impfun'],
       'achievement': ['ipshabt', 'ipsuces'], 'power': ['imprich', 'iprspot']}
HO = {'cons': ['security', 'conformity', 'tradition'], 'open': ['selfdirection', 'stimulation', 'hedonism'],
      'stra': ['benevolence', 'universalism'], 'senh': ['achievement', 'power']}

def axes(items):
    """items: DataFrame with the 21 raw items (1 = very much like me ... 6 = not like me at all). Returns open, cons, stra, senh, x, y, nvalid."""
    R = 7 - items[ITEMS].apply(pd.to_numeric, errors='coerce').where(lambda d: d.isin([1, 2, 3, 4, 5, 6]))
    nv = R.notna().sum(axis=1); mr = R.mean(axis=1)
    v = pd.DataFrame({k: R[c].mean(axis=1) - mr for k, c in VAL.items()})
    o = pd.DataFrame({k: v[c].mean(axis=1) for k, c in HO.items()})
    o['x'] = o.open - o.cons; o['y'] = o.stra - o.senh; o['nvalid'] = nv
    return o.where(nv >= MIN_ITEMS, np.nan).assign(nvalid=nv)

def wstat(y, w):
    """Weighted mean and the weight-only SE: weighted SD / sqrt(Kish effective n)."""
    m = y.notna() & w.notna() & (w > 0); y, w = y[m].values.astype(float), w[m].values.astype(float); n = len(y)
    if n < 30: return np.nan, np.nan, n
    mu = np.average(y, weights=w); sd = np.sqrt(np.average((y - mu) ** 2, weights=w) * n / (n - 1))
    return mu, sd / np.sqrt(w.sum() ** 2 / (w ** 2).sum()), n

def summarise(o, w):
    r = {}
    for c in ['x', 'y', 'open', 'cons', 'stra', 'senh']:
        r[c], r[c + '_se'], r['n'] = wstat(o[c], w)
    return r

def main():
    essdir, f10 = sys.argv[1], sys.argv[2]
    rows = []; ua_items = []
    for f in sorted(glob.glob(os.path.join(essdir, 'ess*e0*.parquet'))):
        b = os.path.basename(f)
        if 'sc' in b.split('e0')[0]: continue                    # self-completion supplement of round 10: no portrait items
        import pyarrow.parquet as pq
        names = pq.read_schema(f).names
        src = {i: (i if i in names else i + 'a') for i in ITEMS}
        if not all(c in names for c in src.values()): continue
        ycols = [c for c in ('inwyr', 'inwyys', 'inwyye') if c in names]
        d = pd.read_parquet(f, columns=['cntry', 'essround', 'pspwght'] + list(src.values()) + ycols).rename(columns={v: k for k, v in src.items()})
        yr = pd.to_numeric(d[ycols[0]], errors='coerce') if ycols else pd.Series(np.nan, index=d.index)
        d['yr'] = yr.where(yr.between(2001, 2026))
        o = axes(d)
        for (c, r), idx in d.groupby(['cntry', 'essround']).groups.items():
            s = summarise(o.loc[idx], d.loc[idx, 'pspwght'])
            if not np.isfinite(s['x']): continue
            yy = d.loc[idx, 'yr'].dropna()
            rows.append(dict(cntry=c, round=int(r), year_min=yy.min() if len(yy) else np.nan, year_max=yy.max() if len(yy) else np.nan, source=b, **s))
        u = d[(d.cntry == 'UA') & d.essround.isin([2, 3, 4, 5])]
        if len(u): ua_items.append(u[['essround', 'pspwght'] + ITEMS])
    # Ukraine round 10, whole surveyed territory, from the national file
    import pyreadstat
    n10, _ = pyreadstat.read_sav(f10, usecols=['idno', 'pspwght'] + ITEMS)
    s = summarise(axes(n10), n10.pspwght)
    rows.append(dict(cntry='UA', round=10, year_min=2022, year_max=2022, source=os.path.basename(f10), **s))
    ALL = pd.DataFrame(rows).sort_values(['cntry', 'round']).reset_index(drop=True)
    ALL.to_csv(wscheme.OUT + '/value_map_all_rounds.csv', index=False)
    pd.concat(ua_items).to_csv('data/ua_pvq_items_r2_r5.csv', index=False)

    # Ukraine on the common territory: the paper's file and weights
    h = wscheme.apply(pd.read_csv('data/values_harmonized_2013_2022_2024.csv', low_memory=False))
    o = axes(h); urows = []
    for wv, yr in [('R6', 2013), ('R10', 2022), ('R11', 2024)]:
        m = (h.wave == wv) & (h.common23 == True)
        r = dict(wave=wv, year=yr, **summarise(o[m], h.loc[m, 'w_any']))
        if wv != 'R6':   # design-based SE (strata + PSU, Taylor linearisation); domain = common territory and item response
            f = h.wave == wv
            for c in ['x', 'y']:
                mu, se, n, lonely = design_mean(o.loc[f, c], h.loc[f, 'w_any'], h.loc[f, 'stratum'], h.loc[f, 'psu'], domain=(h.loc[f, 'common23'] == True))
                assert abs(mu - r[c]) < 1e-10; r[c + '_se_design'] = se
        urows.append(r)
    U = pd.DataFrame(urows); U.to_csv(wscheme.OUT + '/value_map_ukraine_common.csv', index=False)
    print(ALL[ALL.cntry == 'UA'][['round', 'year_min', 'year_max', 'n', 'x', 'y', 'x_se', 'y_se']].round(4).to_string())
    print(U.round(4).to_string())

    if len(sys.argv) > 4:   # comparison with the coordinates supplied to this revision
        RA, RU = pd.read_csv(sys.argv[3]), pd.read_csv(sys.argv[4])
        m = ALL.merge(RA[['cntry', 'round', 'x', 'y', 'n']], on=['cntry', 'round'], how='outer', suffixes=('', '_ref'), indicator=True)
        m['set'] = 'all country-rounds'; m['key'] = m.cntry + ' R' + m['round'].astype(int).astype(str)
        mu = U.merge(RU[['wave', 'x', 'y', 'n']], on='wave', suffixes=('', '_ref')); mu['set'] = 'Ukraine, common territory'; mu['key'] = 'UA ' + mu.wave; mu['_merge'] = 'both'
        chk = pd.concat([m, mu])[['set', 'key', 'x', 'x_ref', 'y', 'y_ref', 'n', 'n_ref', '_merge']]
        chk['abs_dx'] = (chk.x - chk.x_ref).abs(); chk['abs_dy'] = (chk.y - chk.y_ref).abs()
        chk.to_csv(wscheme.OUT + '/value_map_check.csv', index=False)
        both = chk[chk._merge == 'both']; ua = both[both.key.str.startswith('UA')]
        print('matched', len(both), 'of', len(chk), '| only here:', int((chk._merge == 'left_only').sum()), '| only in reference:', int((chk._merge == 'right_only').sum()))
        print('max |diff| all country-rounds: x %.6f y %.6f' % (both.abs_dx.max(), both.abs_dy.max()))
        print('max |diff| Ukrainian points  : x %.6f y %.6f' % (ua.abs_dx.max(), ua.abs_dy.max()))

if __name__ == '__main__':
    main()
