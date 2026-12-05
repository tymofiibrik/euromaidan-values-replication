# -*- coding: utf-8 -*-
"""
Direction "Composition": Kitagawa–Oaxaca–Blinder decomposition, DFL reweighting,
cohort decomposition. Article "Change of values after the Euromaidan, 2013–2024".
All results — only on the common territory of the three waves (common23 == True).
"""
import numpy as np, pandas as pd

VALS = ['v_conformity','v_tradition','v_security','v_benevolence','v_universalism',
        'v_selfdirection','v_stimulation','v_hedonism','v_achievement','v_power',
        'ho_conservation','ho_openness','ho_selftransc','ho_selfenh']
ATTS = ['euftf','trstep','trstun','trstprl','trstplc','stfdem','ppltrst','rlgdgr']
OUTCOMES = VALS + ATTS
LABELS = {'v_conformity':'Конформність','v_tradition':'Традиція','v_security':'Безпека',
          'v_benevolence':'Доброзичливість','v_universalism':'Універсалізм',
          'v_selfdirection':'Самостійність','v_stimulation':'Стимуляція','v_hedonism':'Гедонізм',
          'v_achievement':'Досягнення','v_power':'Влада',
          'ho_conservation':'Збереження','ho_openness':'Відкритість змінам',
          'ho_selftransc':'Самотрансцендентність','ho_selfenh':'Самозвеличення',
          'euftf':'Євроінтеграція (euftf)','trstep':'Довіра до Європарламенту','trstun':'Довіра до ООН',
          'trstprl':'Довіра до ВР','trstplc':'Довіра до поліції','stfdem':'Задоволеність демократією',
          'ppltrst':'Міжособистісна довіра','rlgdgr':'Релігійність'}
TRANSITIONS = [('R6','R10','2013→2022'), ('R10','R11','2022→2024'), ('R6','R11','2013→2024')]
COVGROUPS = {'age':'Вік','female':'Стать','edu3':'Освіта','inc':'Дохід (децилі)',
             'domicil3':'Тип поселення','macro':'Макрорегіон','employed':'Зайнятість','mar':'Шлюбний стан'}

def prep(df):
    """Preparation of the analytic array: common territory, covariates as categories."""
    d = df[df['common23'] == True].copy()
    d['agecat'] = pd.cut(d['age'], [14, 24, 34, 44, 54, 64, 120],
                         labels=['15–24','25–34','35–44','45–54','55–64','65+']).astype(str)
    inc = d['inc_dec'].copy()
    d['inccat'] = np.select([inc.isna(), inc <= 1, inc == 2, inc == 3, inc == 4, inc <= 6, inc >= 7],
                            ['н/д','1','2','3','4','5–6','7–10'], default='н/д')
    # marsts is assigned only to those who do not live with a partner: NA ≈ lives with a partner (ESS routing)
    d['marcat'] = np.select([d['marsts'] == 1, d['marsts'].isin([4, 5, 6])],
                            ['одружений/а','неодружений/а'], default='н/д (партнер у дом-ві)')
    d['emp'] = d['employed'].fillna(0).astype(int)
    d['fem'] = d['female'].astype(float)
    d = d.dropna(subset=['age','fem','edu3','domicil3','macro','w_any'])
    d['w_unw'] = 1.0
    return d

def design(d):
    """Design matrix with explicit covariate groups (full sets of dummies without the baseline)."""
    X = pd.DataFrame(index=d.index)
    X['const'] = 1.0
    groups = {'const':['const']}
    def dummies(col, name, base):
        cats = [c for c in sorted(d[col].unique()) if c != base]
        cols = []
        for c in cats:
            cn = f'{name}[{c}]'; X[cn] = (d[col] == c).astype(float); cols.append(cn)
        groups[name] = cols
    dummies('agecat','age','35–44')
    X['female'] = d['fem']; groups['female'] = ['female']
    dummies('edu3','edu3','середня і нижче')
    dummies('inccat','inc','3')
    dummies('domicil3','domicil3','мале місто')
    dummies('macro','macro','Центр')
    X['employed'] = d['emp'].astype(float); groups['employed'] = ['employed']
    dummies('marcat','mar','неодружений/а')
    return X, groups

def wls(X, y, w):
    Xw = X * w[:, None]
    return np.linalg.solve(X.T @ Xw, Xw.T @ y)

def wmean(a, w):
    return np.sum(a * w) / np.sum(w)

def kob_once(XA, yA, wA, XB, yB, wB, groups):
    """Decomposition of the change ȳB − ȳA (B — the later wave). Threefold from the perspective of A (2013 is the reference):
    E = (X̄B−X̄A)'βA; C = X̄A'(βB−βA); I = (X̄B−X̄A)'(βB−βA).
    Twofold with pooled β (regression on the pooled sample with a wave dummy, Jann 2008):
    explained = (X̄B−X̄A)'βP; unexplained = the remainder."""
    bA = wls(XA, yA, wA); bB = wls(XB, yB, wB)
    xA = np.average(XA, axis=0, weights=wA); xB = np.average(XB, axis=0, weights=wB)
    Xp = np.vstack([XA, XB]); Xp = np.column_stack([Xp, np.r_[np.zeros(len(yA)), np.ones(len(yB))]])
    bP = wls(Xp, np.r_[yA, yB], np.r_[wA, wB])[:-1]
    dx = xB - xA; db = bB - bA
    total = wmean(yB, wB) - wmean(yA, wA)
    out = {'total': total, 'E3': dx @ bA, 'C3': xA @ db, 'I3': dx @ db,
           'E2': dx @ bP, 'U2': total - dx @ bP}
    allcols = [c for cols in groups.values() for c in cols]
    for g, cols in groups.items():
        if g == 'const': continue
        idx = [allcols.index(c) for c in cols]
        out[f'E2_{g}'] = dx[idx] @ bP[idx]
    return out

def kob(d, outcome, wA_name, wB_name, waveA, waveB, nboot=1000, seed=1):
    dd = d.dropna(subset=[outcome])
    A = dd[dd.wave == waveA]; B = dd[dd.wave == waveB]
    X, groups = design(pd.concat([A, B]))
    XA = X.loc[A.index].values; XB = X.loc[B.index].values
    yA = A[outcome].values.astype(float); yB = B[outcome].values.astype(float)
    wA = A[wA_name].values.astype(float); wB = B[wB_name].values.astype(float)
    est = kob_once(XA, yA, wA, XB, yB, wB, groups)
    rng = np.random.default_rng(seed)
    boots = []
    for _ in range(nboot):
        ia = rng.integers(0, len(yA), len(yA)); ib = rng.integers(0, len(yB), len(yB))
        boots.append(kob_once(XA[ia], yA[ia], wA[ia], XB[ib], yB[ib], wB[ib], groups))
    bo = pd.DataFrame(boots)
    res = {'outcome': outcome, 'nA': len(yA), 'nB': len(yB)}
    for k, v in est.items():
        res[k] = v; res[k+'_se'] = bo[k].std(ddof=1)
        res[k+'_lo'] = bo[k].quantile(0.025); res[k+'_hi'] = bo[k].quantile(0.975)
    return res

def dfl_weights(d, waveA, waveB, w_name):
    """DFL: logit of membership in the later wave B on covariates; weight ψ for B that gives B the composition of A.
    ψ(x) = [P(A|x)/P(B|x)] · [P(B)/P(A)]. Returns an array of weights for the rows of B (multiplied by w)."""
    import statsmodels.api as sm
    AB = d[d.wave.isin([waveA, waveB])]
    X, _ = design(AB)
    yB = (AB.wave == waveB).astype(float).values
    w = AB[w_name].values.astype(float)
    m = sm.GLM(yB, X.values, family=sm.families.Binomial(), freq_weights=w).fit()
    p = m.predict(X.values)
    pB = wmean(yB, w)
    psi = (1 - p) / p * pB / (1 - pB)
    isB = yB == 1
    return AB.index[isB], psi[isB] * w[isB], m

def dfl(d, outcomes, waveA, waveB, w_name, nboot=500, seed=2):
    idxB, wB_cf, m = dfl_weights(d, waveA, waveB, w_name)
    def stats(dd, idxB, wB_cf):
        A = dd[dd.wave == waveA]; B = dd[dd.wave == waveB]
        cf = pd.Series(wB_cf, index=idxB)
        rows = {}
        for o in outcomes:
            a = A[o].notna(); b = B[o].notna()
            mA = wmean(A.loc[a, o].values, A.loc[a, w_name].values)
            mB = wmean(B.loc[b, o].values, B.loc[b, w_name].values)
            mCF = wmean(B.loc[b, o].values, cf.loc[B.index[b]].values)
            rows[o] = (mA, mB, mCF)
        return rows
    est = stats(d, idxB, wB_cf)
    rng = np.random.default_rng(seed)
    boots = {o: [] for o in outcomes}
    dAB = d[d.wave.isin([waveA, waveB])]
    for _ in range(nboot):
        parts = []
        for wv in [waveA, waveB]:
            g = dAB[dAB.wave == wv]
            parts.append(g.iloc[rng.integers(0, len(g), len(g))])
        bs = pd.concat(parts); bs.index = range(len(bs))
        try:
            i2, w2, _ = dfl_weights(bs, waveA, waveB, w_name)
            st = stats(bs, i2, w2)
            for o in outcomes: boots[o].append(st[o])
        except Exception:
            continue
    out = []
    for o in outcomes:
        mA, mB, mCF = est[o]; total = mB - mA; comp = mB - mCF
        bo = np.array(boots[o]); bt = bo[:, 1] - bo[:, 0]; bc = bo[:, 1] - bo[:, 2]
        out.append({'outcome': o, 'mean_A': mA, 'mean_B': mB, 'mean_B_cf': mCF,
                    'total': total, 'total_lo': np.quantile(bt, .025), 'total_hi': np.quantile(bt, .975),
                    'composition': comp, 'comp_lo': np.quantile(bc, .025), 'comp_hi': np.quantile(bc, .975),
                    'behaviour': total - comp,
                    'share_comp': comp / total if abs(total) > 1e-9 else np.nan})
    ess = (wB_cf.sum()**2) / (wB_cf**2).sum()
    return pd.DataFrame(out), ess, m

def cohort_decomp(d, outcome, waveA, waveB, w_name, cohort_col='cohort', minn=20):
    """Linear decomposition after Firebaugh (1989): Δ = Σ_c p_c^B (ȳ_c^B − ȳ_c^A)  [within-cohort]
    + Σ_c (ȳ_c^A − ȳ^A)(p_c^B − p_c^A)  [cohort replacement: exit of old cohorts, entry of younger ones].
    For cohorts absent from A (entrants), ȳ_c^A := ȳ_c^B, so their contribution falls entirely under "replacement"."""
    dd = d.dropna(subset=[outcome, cohort_col])
    A = dd[dd.wave == waveA]; B = dd[dd.wave == waveB]
    mA = wmean(A[outcome].values, A[w_name].values); mB = wmean(B[outcome].values, B[w_name].values)
    cohorts = sorted(set(A[cohort_col]) | set(B[cohort_col]))
    def share(G, c): return G.loc[G[cohort_col]==c, w_name].sum()/G[w_name].sum()
    def cm(G, c):
        g = G[G[cohort_col]==c]
        return wmean(g[outcome].values, g[w_name].values) if len(g) >= minn else np.nan
    intra = repl = 0.0; rows = []
    for c in cohorts:
        pA, pB, yA, yB = share(A, c), share(B, c), cm(A, c), cm(B, c)
        yA_t = yA if not np.isnan(yA) else yB
        yB_t = yB if not np.isnan(yB) else yA_t
        i_c = pB * (yB_t - yA_t); r_c = (yA_t - mA) * (pB - pA)
        intra += i_c; repl += r_c
        rows.append({'cohort': c, 'pA': pA, 'pB': pB, 'yA': yA, 'yB': yB, 'intra_c': i_c, 'repl_c': r_c})
    return {'outcome': outcome, 'mean_A': mA, 'mean_B': mB, 'total': mB - mA, 'intra': intra,
            'replacement': repl, 'check': (mB - mA) - (intra + repl)}, pd.DataFrame(rows)


def kob_job(args):
    """Wrapper for parallel execution."""
    d, outcome, wA, wB, waveA, waveB, nboot, seed, label, weighting = args
    r = kob(d, outcome, wA, wB, waveA, waveB, nboot=nboot, seed=seed)
    r['transition'] = label; r['weighting'] = weighting
    return r
