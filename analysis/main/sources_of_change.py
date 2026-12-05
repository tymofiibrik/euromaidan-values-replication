"""Sources of value change in Ukraine, ESS 2013 -> 2022 -> 2024, on the two Schwartz dimensions and selected values.

Question: is the change real, or produced by who is in the sample? Components examined:
  1. territory  : Crimea, Donetsk and Luhansk oblasts drop out after 2014 (2013 all territory vs 2013 on the 23 common oblasts)
  2. composition: age group, gender, education, settlement type, macro-region (DFL reweighting of the earlier wave to the later one),
                  each variable alone and jointly
  3. displacement (2024 only): internally displaced respondents excluded
  4. within-group change: what remains
  5. generations: change within the same birth cohorts vs cohort replacement (separate lens)
  6. emigration (not observed in ESS): bounds. (a) break-even share: how large a share of the earlier population would have had to leave,
     taking only the people at the most extreme end, for emigration alone to produce the observed change; (b) demographic scenarios.
Weights: the scheme of wscheme.py (official by default: R6 and R10 pspwght, R11 official design weight).
The four blocks enter in a fixed order (A demography and place, B occupation and work, C language and religion, D vote);
the sequential contributions depend on that order, and blocks C and D changed together with values in the same years,
so their contributions describe co-movement and are not estimates of causes.
Bootstrap: respondents resampled within wave, sample design ignored.
Usage (from article_A_values/analysis): python code/sources_of_change.py [n_boot=300]
Reads data/values_enriched_covariates.csv (from prep_covariates.py); writes <OUT>/sources_of_change.csv and <OUT>/sources_of_change_meta.json.
"""
import sys, os, json, numpy as np, pandas as pd
import statsmodels.api as sm
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import wscheme

NB = int(sys.argv[1]) if len(sys.argv) > 1 else 300
E = pd.read_csv('data/values_enriched_covariates.csv', low_memory=False)
E['w'] = E['w_' + wscheme.SCHEME]
E['x'] = E.ho_openness - E.ho_conservation          # openness to change minus conservation
E['y'] = E.ho_selftransc - E.ho_selfenh             # self-transcendence minus self-enhancement
OUT = {'y': 'Self-transcendence minus self-enhancement', 'x': 'Openness minus conservation', 'v_power': 'Power', 'v_universalism': 'Universalism',
       'v_hedonism': 'Hedonism', 'v_security': 'Security', 'v_selfdirection': 'Self-direction', 'v_achievement': 'Achievement'}
BLOCKS = {'A': ['agegrp', 'female', 'edu3', 'domicil3', 'macro'],                 # demography and place
          'B': ['class5', 'paidwork', 'selfemp', 'superv', 'hh3'],                 # occupation and work
          'C': ['lang2', 'den6', 'relig3'],                                        # language and religion
          'D': ['party3']}                                                         # politics (vote in last national election)
COV = sum(BLOCKS.values(), [])
COVN = {'agegrp': 'age group', 'female': 'gender', 'edu3': 'education', 'domicil3': 'settlement type', 'macro': 'macro-region', 'class5': 'occupational group (ISCO)',
        'paidwork': 'paid work', 'selfemp': 'self-employment', 'superv': 'supervisory position', 'hh3': 'household size',
        'lang2': 'language at home', 'den6': 'denomination', 'relig3': 'religiosity', 'party3': 'vote in the last national election'}
E = E[E.y.notna() & E.w.notna()].copy()
E['lang2'] = np.where(E.lang3.isin(['російська', 'обидві або інша']), 'російська вдома', 'лише українська')
for c in COV: E[c] = E[c].astype(str).replace({'nan': 'NA', 'None': 'NA', '1.0': '1', '0.0': '0'})
for c in COV: assert E[c].notna().all() and 'nan' not in set(E[c]), c   # missing codes must be the explicit category 'NA', never dropped
E['cov_ok'] = ~E[BLOCKS['A']].isin(['NA']).any(axis=1)   # demographic cells must be known; other blocks keep NA as a category
E['by'] = pd.to_numeric(E.yrbrn, errors='coerce')

def avg(vals, w):
    vals, w = np.asarray(vals, float), np.asarray(w, float); m = ~np.isnan(vals) & ~np.isnan(w)
    return float(np.average(vals[m], weights=w[m])) if m.any() and w[m].sum() > 0 else np.nan
wm = lambda d, o: avg(d[o], d.w)

def dfl_weights(a, b, cols):
    """Weights that make sample a look like sample b on cols (logit of membership in b; main effects + age x gender if both present)."""
    d = pd.concat([a.assign(_b=0), b.assign(_b=1)])
    X = pd.get_dummies(d[cols], drop_first=True).astype(float)
    if 'agegrp' in cols and 'female' in cols:
        for c in [c for c in X.columns if c.startswith('agegrp_')]: X[c + ':f'] = X[c] * X[[k for k in X.columns if k.startswith('female_')][0]]
    X = sm.add_constant(X, has_constant='add')
    # normalise weights within sample so both samples count equally
    fw = np.where(d._b == 1, d.w / d.w[d._b == 1].sum(), d.w / d.w[d._b == 0].sum()) * len(d) / 2
    m = sm.GLM(d._b.values, X.values, family=sm.families.Binomial(), freq_weights=fw).fit()
    p = m.predict(X.values[d._b.values == 0]); p = np.clip(p, 1e-4, 1 - 1e-4)
    return a.w.values * p / (1 - p)

def cell_weights(a, b, col):
    """Reweight a to b's distribution of a single categorical variable."""
    pa = a.groupby(col).w.sum() / a.w.sum(); pb = b.groupby(col).w.sum() / b.w.sum()
    return a.w.values * a[col].map(pb / pa).fillna(0).values

def trim_bottom(a, o, s, top=False):
    """Mean of o after removing share s of the weighted population from the bottom (or top) of o."""
    d = a[a[o].notna()].sort_values(o, ascending=not top); cw = d.w.cumsum() / d.w.sum()
    keep = d[cw > s]; return wm(keep, o)

def breakeven(a, o, target, top=False):
    """Smallest share s (in 0.5-point steps) such that removing s from one end of a moves its mean by target."""
    base = wm(a, o)
    for s in np.arange(0.005, 0.805, 0.005):
        if abs(trim_bottom(a, o, s, top) - base) >= abs(target): return float(s)
    return np.nan

def within_cohort(a, b, o):
    """Change within birth cohorts present as adults in both waves (born 1930-1994, 5-year bins), b reweighted to a's cohort mix."""
    aa, bb = a[a.by.between(1930, 1994)].copy(), b[b.by.between(1930, 1994)].copy()
    for d in (aa, bb): d['cb'] = (d.by // 5 * 5).astype(int)
    pa = aa.groupby('cb').w.sum() / aa.w.sum(); pb = bb.groupby('cb').w.sum() / bb.w.sum()
    bw = bb.w * bb.cb.map(pa / pb).fillna(0)
    return avg(bb[o], bw) - wm(aa, o)

def weights_for(d, A, B):
    """All reweighting vectors for one transition (independent of outcome)."""
    a_all, a = d[d.wave == A], d[(d.wave == A) & (d.common23 == True)]
    b = d[(d.wave == B) & (d.common23 == True)]
    ac, bc = a[a.cov_ok], b[b.cov_ok]
    W = {'base': ac.w.values}; cum = []
    for k in ['A', 'B', 'C', 'D']:
        cum = cum + BLOCKS[k]; W['cum_' + k] = dfl_weights(ac, bc, cum)
    for c in COV: W['one_' + c] = cell_weights(ac, bc, c)
    return a_all, a, b, ac, W

def decompose_all(d, A, B, outs):
    a_all, a, b, ac, W = weights_for(d, A, B); res = {}
    for o in outs:
        r = {'mean_A_all': wm(a_all, o), 'mean_A_common': wm(a, o), 'mean_B': wm(b, o)}
        r['total_observed'] = r['mean_B'] - r['mean_A_all']; r['territory'] = r['mean_A_common'] - r['mean_A_all']
        r['change_common'] = r['mean_B'] - r['mean_A_common']
        m = {k: avg(ac[o], v) for k, v in W.items()}
        prev = m['base']
        for k in ['A', 'B', 'C', 'D']: r['block_' + k] = m['cum_' + k] - prev; prev = m['cum_' + k]
        for c in COV: r['one_' + c] = m['one_' + c] - m['base']
        r['sample_shift'] = wm(a, o) - m['base']        # respondents dropped for missing demographics (should be ~0)
        r['displacement'] = (wm(b, o) - wm(b[b.displaced != 1], o)) if B == 'R11' else 0.0
        r['within_after_AB'] = r['change_common'] - r['block_A'] - r['block_B'] - r['displacement']
        r['within_after_ABCD'] = r['within_after_AB'] - r['block_C'] - r['block_D']
        r['within_cohort'] = within_cohort(a, b, o); r['replacement'] = r['change_common'] - r['within_cohort']
        r['men'] = wm(b[b.female == '0'], o) - wm(a[a.female == '0'], o); r['women'] = wm(b[b.female == '1'], o) - wm(a[a.female == '1'], o)
        res[o] = r
    return res

def emigration(d, A, B, o, obs):
    """Bounds for emigration from the earlier population (not observed in ESS)."""
    a = d[(d.wave == A) & (d.common23 == True)]
    r = {}
    # (a) break-even: share of the earlier population that would have to leave, all from the end of the distribution that moves
    #     the remaining mean in the direction of the observed change
    r['breakeven_share'] = breakeven(a, o, obs, top=(obs < 0))
    # (b) demographic scenarios: share s of the whole population leaves, drawn from a group (group's weight reduced accordingly)
    young = a.agegrp.isin(['15–29', '30–44']); yw = (a.female == '1') & a.agegrp.isin(['15–29', '30–44'])
    for nm, g in [('young', young), ('young_women', yw)]:
        for s in (0.05, 0.10, 0.15):
            gs = a.w[g].sum() / a.w.sum()
            if s >= gs: r[f'{nm}_{int(s*100)}'] = np.nan; continue
            w2 = np.where(g, a.w * (1 - s / gs), a.w)
            r[f'{nm}_{int(s*100)}'] = avg(a[o], w2) - wm(a, o)
    # (c) extreme: share s leaves from the end that would produce the observed change
    for s in (0.05, 0.10, 0.15):
        r[f'extreme_{int(s*100)}'] = trim_bottom(a, o, s, top=(obs < 0)) - wm(a, o)
    return r

E[['wave', 'idno', 'w', 'common23', 'cov_ok', 'displaced', 'by'] + COV + list(OUT)].to_csv(wscheme.HAND + '/sources_frame.csv', index=False)   # input of code/sources_of_change.R
TR = [('R6', 'R10', '2013→2022'), ('R10', 'R11', '2022→2024')]
rng = np.random.default_rng(20261123)
rows = []
for A, B, lab in TR:
    PT = decompose_all(E, A, B, list(OUT))
    BS = {o: [] for o in OUT}
    sub = E[E.wave.isin([A, B])]
    for k in range(NB):
        d = pd.concat([g.sample(len(g), replace=True, random_state=int(rng.integers(1e9))) for _, g in sub.groupby('wave')])
        for o, r in decompose_all(d, A, B, list(OUT)).items(): BS[o].append(r)
        if (k + 1) % 50 == 0: print(lab, 'boot', k + 1, flush=True)
    for o in OUT:
        pt = PT[o]; pt.update(emigration(E, A, B, o, pt['change_common'])); bs = pd.DataFrame(BS[o])
        for k, v in pt.items():
            row = {'transition': lab, 'outcome': o, 'label': OUT[o], 'component': k, 'est': v}
            if k in bs: row['lo'], row['hi'], row['se'] = bs[k].quantile(.025), bs[k].quantile(.975), bs[k].std()
            rows.append(row)
R = pd.DataFrame(rows)
sd = {o: float(np.sqrt(np.cov(E[(E.wave == 'R6') & E[o].notna()][o], aweights=E[(E.wave == 'R6') & E[o].notna()].w))) for o in OUT}
R['sd_2013'] = R.outcome.map(sd); R['est_sd'] = R.est / R.sd_2013
R.to_csv(wscheme.OUT + '/sources_of_change.csv', index=False)
json.dump({'blocks': BLOCKS, 'labels': COVN, 'n_boot': NB, 'sd_2013': sd, 'n': E.groupby('wave').size().to_dict(), 'n_common': E[E.common23 == True].groupby('wave').size().to_dict(),
           'n_displaced_2024': int((E[E.wave == 'R11'].displaced == 1).sum())}, open(wscheme.OUT + '/sources_of_change_meta.json', 'w'), indent=1)
print('ok')
