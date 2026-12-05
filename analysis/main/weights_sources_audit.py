# -*- coding: utf-8 -*-
"""Audit of the data files and weights behind the three Ukrainian ESS rounds (Appendix D of the article).

For every file it records what the file says about itself (ESS variables name, edition, proddate), where it was downloaded from when
the operating system kept that record (macOS attribute kMDItemWhereFroms), which weights it carries and how they behave; it then checks
that the weights in the analysis file are the weights of those files, and compares editions of the same round.

Needs raw files. Usage (from article_A_values/analysis):
  python code/weights_sources_audit.py <ESS6UA.sav> <ESS10UAe3_0.sav> <ESS_R11_Ukraine_MainQuest_final.sav> <ESS_DIR with ess6e02_7.parquet, ess11e04_2.parquet> [<subset .sav holding ESS11 edition 4.0>] [<current ESS10UAe4.sav from the national team's repository>]
Reads : data/values_harmonized_2013_2022_2024.csv, data/ess_r11_ukraine_official_weights.csv
Writes: output/weights_sources.csv, weights_properties.csv, weights_crossfile.csv, weights_edition_sensitivity.csv, weights_audit_numbers.json
"""
import sys, os, json, subprocess, plistlib, numpy as np, pandas as pd, pyreadstat
R6, R10, R11, ESS = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4].rstrip('/'); E40 = sys.argv[5] if len(sys.argv) > 5 else None; R10NEW = sys.argv[6] if len(sys.argv) > 6 else None
OUT = 'output'; WV = ['dweight', 'pspwght', 'pweight', 'anweight', 'prob', 'stratum', 'psu']; KEEP = WV + ['idno', 'cntry', 'essround', 'edition', 'proddate', 'name', 'gndr', 'agea']

def wherefrom(p):
    try:
        o = subprocess.run(['xattr', '-px', 'com.apple.metadata:kMDItemWhereFroms', p], capture_output=True, text=True)
        return '; '.join(plistlib.loads(bytes.fromhex(''.join(o.stdout.split())))) if o.returncode == 0 else 'no download record kept'
    except Exception: return 'no download record kept'
def load(p):
    if p.endswith('.parquet'):
        import pyarrow.parquet as pq
        names = pq.read_schema(p).names; d = pd.read_parquet(p, columns=[c for c in KEEP if c in names])
    else:
        for enc in (None, 'cp1251', 'latin1'):
            try:
                _, m = pyreadstat.read_sav(p, metadataonly=True, encoding=enc); d, _ = pyreadstat.read_sav(p, usecols=[c for c in m.column_names if c.lower() in KEEP], encoding=enc); names = m.column_names; break
            except Exception as e: err = e
        else: raise err
        d.columns = [c.lower() for c in d.columns]
    if 'cntry' in d: d = d[d.cntry == 'UA']
    return d.reset_index(drop=True), names
one = lambda d, c: (str(d[c].dropna().astype(str).unique()[0]) if c in d and d[c].notna().any() else 'not in file')
kish = lambda w: float(w.sum() ** 2 / (w ** 2).sum())

F = {}
for k, p in [('r6', R6), ('r6int', f'{ESS}/ess6e02_7.parquet'), ('r10', R10), ('r11nat', R11), ('r11int', f'{ESS}/ess11e04_2.parquet')] + ([('e40', E40)] if E40 else []) + ([('r10new', R10NEW)] if R10NEW else []):
    F[k] = load(p) + (p,)
if E40: d40 = F['e40'][0]; F['r11e40'] = (d40[d40.essround == 11].reset_index(drop=True), F['e40'][1], E40)

# ---- 1. sources
ROLE = {'r6': ('6', '2013', 'ESS country file (download not recorded on this computer)', 'used: post-stratification weight'),
        'r6int': ('6', '2013', 'ESS integrated file (download not recorded)', 'comparison only'),
        'r10': ('10', '2022', "national team's repository on GitHub (browser download record kept)", 'used: post-stratification weight'),
        'r10new': ('10', '2022', "national team's repository on GitHub, current version", 'comparison only'),
        'r11nat': ('11', '2024', 'national team; not a public release', 'used: answers'),
        'r11int': ('11', '2024', 'ESS integrated file (download not recorded)', 'used: design weight'),
        'r11e40': ('11', '2024', 'ESS integrated file, custom subset (download not recorded)', 'comparison only')}
S = []
for k, (rnd, yr, origin, use) in ROLE.items():
    if k not in F: continue
    d, names, p = F[k]
    S.append(dict(round=rnd, year=yr, origin=origin, file=os.path.basename(p), name_in_file=one(d, 'name'), edition_in_file=one(d, 'edition'), production_date_in_file=one(d, 'proddate'), download_record=wherefrom(p),
                  n=len(d), weights_in_file=', '.join(c for c in ['dweight', 'pspwght', 'pweight', 'anweight'] if c in d) or 'none', design_identifiers='stratum, psu' if 'stratum' in d else 'none', used_in_article=use))
S = pd.DataFrame(S); S.to_csv(f'{OUT}/weights_sources.csv', index=False)

# ---- 2. properties of the weights
def props(d, w, rnd):
    x = d[w]; g = pd.to_numeric(d.gndr, errors='coerce'); a = pd.to_numeric(d.agea, errors='coerce').where(lambda s: s < 120); ok = g.isin([1, 2])
    return dict(round=rnd, weight=w, n=len(d), min=x.min(), max=x.max(), kish_n=kish(x), deff=len(x) / kish(x), corr_with_dweight=float(np.corrcoef(x, d.dweight)[0, 1]),
                women_unweighted=100 * (g == 2)[ok].mean(), women_weighted=100 * ((g == 2) * x)[ok].sum() / x[ok].sum(), age_unweighted=a.mean(), age_weighted=(a * x)[a.notna()].sum() / x[a.notna()].sum())
P = pd.DataFrame([props(F[k][0], w, r) for k, r in [('r6', '6 (2013)'), ('r10', '10 (2022)'), ('r11int', '11 (2024)')] for w in ['dweight', 'pspwght']]); P.to_csv(f'{OUT}/weights_properties.csv', index=False)

# ---- 3. cross-file checks
vh = pd.read_csv('data/values_harmonized_2013_2022_2024.csv', low_memory=False); vh['idno'] = pd.to_numeric(vh.idno, errors='coerce')
def cmp(a, ca, b, cb, what, on='idno', rescale=False):      # rescale: the analysis file stores weights normalised to mean 1 within wave
    m = a[[on, ca]].dropna().merge(b[[on, cb]], on=on, suffixes=('_a', '_b')); x, y = m.iloc[:, 1], m.iloc[:, 2]
    if rescale: x = x * y.mean() / x.mean()
    dd = (x - y).abs()
    return dict(check=what, n_a=int(a[ca].notna().sum()), n_b=len(b), matched=len(m), differ=int((dd > 1e-6).sum()), max_abs_diff=float(dd.max()), corr=float(np.corrcoef(x, y)[0, 1]))
C = [cmp(vh[vh.wave == 'R6'], 'pspwght', F['r6'][0], 'pspwght', 'Round 6: weight in the analysis file vs national file (edition in file: ' + one(F['r6'][0], 'edition') + ')', rescale=True),
     cmp(F['r6'][0], 'pspwght', F['r6int'][0], 'pspwght', 'Round 6: post-stratification weight, national file vs integrated file edition 2.7'),
     cmp(F['r6'][0], 'dweight', F['r6int'][0], 'dweight', 'Round 6: design weight, national file vs integrated file edition 2.7'),
     cmp(vh[vh.wave == 'R10'], 'pspwght', F['r10'][0], 'pspwght', 'Round 10: weight in the analysis file vs national file', rescale=True)]
ow = pd.read_csv('data/ess_r11_ukraine_official_weights.csv'); idc = [c for c in ow.columns if c.startswith('idno_integrated')][0]
C.append(cmp(ow.rename(columns={idc: 'idno'}), 'dweight', F['r11int'][0], 'dweight', 'Round 11: linked weight file vs integrated file edition 4.2'))
C.append(cmp(vh[vh.wave == 'R11'], 'w_official', ow.rename(columns={'idno_national_file': 'idno'}), 'dweight', 'Round 11: weight in the analysis file vs linked weight file', rescale=True))
if E40: C.append(cmp(F['r11e40'][0], 'dweight', F['r11int'][0], 'dweight', 'Round 11: design weight, integrated file edition 4.0 vs edition 4.2'))
# Round 11: are the 21 value items of the national file the answers of the integrated file? (the integrated file names them with the suffix 'a')
PVQ = ['impsafe', 'ipstrgv', 'ipfrule', 'ipbhprp', 'ipmodst', 'imptrad', 'iphlppl', 'iplylfr', 'ipeqopt', 'ipudrst', 'impenv', 'ipcrtiv', 'impfree', 'impdiff', 'ipadvnt', 'ipgdtim', 'impfun', 'ipshabt', 'ipsuces', 'imprich', 'iprspot']
import pyarrow.parquet as pq
nat, _ = pyreadstat.read_sav(R11); nat.columns = [c.lower() for c in nat.columns]; names = pq.read_schema(f'{ESS}/ess11e04_2.parquet').names
mp = {v: (v if v in names else v + 'a') for v in PVQ}; integ = pd.read_parquet(f'{ESS}/ess11e04_2.parquet', columns=['cntry', 'idno'] + list(mp.values())); integ = integ[integ.cntry == 'UA'].rename(columns={b: a for a, b in mp.items()})
natc = {v: (v if v in nat.columns else v + 'a') for v in PVQ}; lk = ow[['idno_national_file', idc]].merge(nat[['idno'] + list(natc.values())].rename(columns={b: a for a, b in natc.items()}), left_on='idno_national_file', right_on='idno').merge(integ, left_on=idc, right_on='idno', suffixes=('_n', '_i'))
val = lambda x: pd.to_numeric(x, errors='coerce').where(lambda z: z.between(1, 6))
ndiff = sum(int((~((val(lk[v + '_n']) == val(lk[v + '_i'])) | (val(lk[v + '_n']).isna() & val(lk[v + '_i']).isna()))).sum()) for v in PVQ)
C.append(dict(check='Round 11: answers to the 21 value items, national file vs integrated file edition 4.2 (cells compared: respondents x 21)', n_a=len(nat), n_b=len(integ), matched=len(lk), differ=ndiff, max_abs_diff=np.nan, corr=np.nan))
if R10NEW:
    C.append(cmp(F['r10'][0], 'pspwght', F['r10new'][0], 'pspwght', 'Round 10: post-stratification weight, file used vs current version in the repository (' + os.path.basename(R10NEW) + ')'))
C = pd.DataFrame(C); C.to_csv(f'{OUT}/weights_crossfile.csv', index=False)

# ---- 4. does the edition of the Round 6 post-stratification weight matter? (14 indicators, 23 common oblasts)
VAL = [c for c in vh.columns if c.startswith(('v_', 'ho_'))]; r6 = vh[(vh.wave == 'R6') & (vh.common23 == True)].merge(F['r6int'][0][['idno', 'pspwght']].rename(columns={'pspwght': 'ps27'}), on='idno')
wm = lambda x, w: (x * w)[x.notna()].sum() / w[x.notna()].sum()
E = pd.DataFrame([dict(indicator=v, mean_2013_weight_in_article=wm(r6[v], r6.pspwght), mean_2013_weight_edition_2_7=wm(r6[v], r6.ps27),
                       diff_in_sd=(wm(r6[v], r6.ps27) - wm(r6[v], r6.pspwght)) / np.sqrt(wm((r6[v] - wm(r6[v], r6.pspwght)) ** 2, r6.pspwght))) for v in VAL]); E.to_csv(f'{OUT}/weights_edition_sensitivity.csv', index=False)

g = lambda k, c: F[k][0][c]
NUM = dict(r6_edition=one(F['r6'][0], 'edition'), r6_proddate=one(F['r6'][0], 'proddate'), r10_name=one(F['r10'][0], 'name'), r10_edition=one(F['r10'][0], 'edition'), r10_proddate=one(F['r10'][0], 'proddate'), r10_download=wherefrom(R10),
           r11_psp_equals_design=bool(np.allclose(g('r11int', 'pspwght'), g('r11int', 'dweight'))), r6_psp_equals_design=bool(np.allclose(g('r6', 'pspwght'), g('r6', 'dweight'))), r10_psp_equals_design=bool(np.allclose(g('r10', 'pspwght'), g('r10', 'dweight'))),
           r6_weight_edition_max_abs_diff=float(C.max_abs_diff[1]), r6_weight_edition_differ=int(C.differ[1]), r6_edition_max_effect_sd=float(E.diff_in_sd.abs().max()), n_indicators=len(VAL),
           r11_national_has_weight=bool(set(['dweight', 'pspwght']) & set(c.lower() for c in F['r11nat'][1])), r11_e40_checked=bool(E40))
if E40:
    e_ = C[C.check.str.contains('edition 4.0 vs edition 4.2')].iloc[0]
    NUM.update(r11_e40_matched=int(e_.matched), r11_e40_differ=int(e_.differ), r11_e40_max_abs_diff=float(e_.max_abs_diff), r11_e40_psp_equals_design=bool(np.allclose(F['r11e40'][0].pspwght, F['r11e40'][0].dweight)))
if R10NEW:     # the national team's repository now holds a later version of the Round 10 file: are the weights and the answers we use the same?
    a, _ = pyreadstat.read_sav(R10); b, _ = pyreadstat.read_sav(R10NEW); a.columns = [c.lower() for c in a.columns]; b.columns = [c.lower() for c in b.columns]
    mm = a.merge(b, on='idno', suffixes=('_a', '_b')); common = [c for c in a.columns if c != 'idno' and c in b.columns]
    def differs(c):
        x, y = mm[c + '_a'], mm[c + '_b']
        return bool((~((x == y) | (x.isna() & y.isna()))).any())
    dif = [c for c in common if differs(c)]
    NUM.update(r10_current_file=os.path.basename(R10NEW), r10_current_matched=len(mm), r10_current_columns_compared=len(common), r10_current_columns_differ=dif,
               r10_current_weights_identical=not any(c in dif for c in ['dweight', 'pspwght', 'pweight', 'anweight', 'prob', 'stratum', 'psu']),
               r10_current_pvq_identical=not any(c in dif for c in sum([['impsafe', 'ipstrgv', 'ipfrule', 'ipbhprp', 'ipmodst', 'imptrad', 'iphlppl', 'iplylfr', 'ipeqopt', 'ipudrst', 'impenv', 'ipcrtiv', 'impfree', 'impdiff', 'ipadvnt', 'ipgdtim', 'impfun', 'ipshabt', 'ipsuces', 'imprich', 'iprspot']], [])))
NUM['r11_pvq_cells_differ'] = int(ndiff); NUM['r11_pvq_matched'] = int(len(lk))
NUM['r10_psp_max'] = float(g('r10', 'pspwght').max()); NUM['r6_psp_max'] = float(g('r6', 'pspwght').max())
json.dump(NUM, open(f'{OUT}/weights_audit_numbers.json', 'w'), indent=1)
print(S.to_string(index=False)); print(P.round(3).to_string(index=False)); print(C.round(5).to_string(index=False)); print(json.dumps(NUM))
