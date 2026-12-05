"""Ukraine's moves on the value map compared in two ways (v7, 5 Dec 2026). Country means only.
(A) moves of other countries over intervals of similar length (any pair of rounds, gap within 1.5 years of Ukraine's);
(B) moves of other countries between the same ESS rounds (R2->R6, R6->R10, R10->R11).
Run from working_v7/: python3 code/numbers_v7_moves.py   (writes code/numbers_v7_moves.csv)"""
import numpy as np, pandas as pd
m = pd.read_csv("../site/ess_schwartz_map_all_rounds.csv"); m["t"] = (m.year_min + m.year_max) / 2
rows = []
for c, g in m.groupby("cntry"):
    g = g.sort_values("round").reset_index(drop=True)
    for i in range(len(g)):
        for j in range(i + 1, len(g)):
            a, b = g.loc[i], g.loc[j]
            rows.append(dict(cntry=c, r0=int(a["round"]), r1=int(b["round"]), gap=b.t - a.t, dist=np.hypot(b.x - a.x, b.y - a.y)))
p = pd.DataFrame(rows); o = p[p.cntry != "UA"]
res = []
for r0, r1, lab in [(2, 6, "2005-2013"), (6, 10, "2013-2022"), (10, 11, "2022-2024")]:
    u = p[(p.cntry == "UA") & (p.r0 == r0) & (p.r1 == r1)].iloc[0]
    A = o[(o.gap - u.gap).abs() <= 1.5]; B = o[(o.r0 == r0) & (o.r1 == r1)]
    for kind, d in [("similar length", A), ("same rounds", B)]:
        res.append(dict(period=lab, comparison=kind, ua_gap=round(u.gap, 1), ua_dist=u.dist, n=len(d), countries=d.cntry.nunique(),
                        mean=d.dist.mean(), median=d.dist.median(), share_smaller_than_ua=(d.dist < u.dist).mean(),
                        larger=", ".join(f"{r.cntry} {r.dist:.2f}" for r in d[d.dist > u.dist].sort_values("dist", ascending=False).itertuples()) if (d.dist > u.dist).sum() <= 8 else f"{(d.dist > u.dist).sum()} intervals"))
r = pd.DataFrame(res); r.to_csv("code/numbers_v7_moves.csv", index=False)
pd.set_option("display.width", 250); print(r.round(3).to_string(index=False))
