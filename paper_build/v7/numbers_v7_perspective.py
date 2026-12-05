"""Numbers for the v7 cross-country framing (5 Dec 2026). Country-level means only.
Run from working_v7/ or working_v6/: python code/numbers_v7_perspective.py"""
import numpy as np, pandas as pd
SITE = "../site/"
m = pd.read_csv(SITE + "ess_schwartz_map_all_rounds.csv"); m["t"] = (m.year_min + m.year_max) / 2
rows = []
for c, g in m.groupby("cntry"):
    g = g.sort_values("round").reset_index(drop=True)
    for i in range(len(g)):
        for j in range(i + 1, len(g)):
            a, b = g.loc[i], g.loc[j]
            rows.append(dict(cntry=c, r0=a["round"], r1=b["round"], gap=round(b.t - a.t, 1),
                             dx=b.x - a.x, dy=b.y - a.y, dist=np.hypot(b.x - a.x, b.y - a.y)))
p = pd.DataFrame(rows)
ua = p[(p.cntry == "UA") & (p.r0 == 6) & (p.r1 == 10)].iloc[0]
dec = p[(p.gap >= 7.5) & (p.gap <= 10.5) & (p.cntry != "UA")]
big = dec[dec.dist > ua.dist].sort_values("dist", ascending=False)
print("UA 6->10", round(ua.dist, 3), "dx", round(ua.dx, 3), "dy", round(ua.dy, 3))
print("\n7.5-10.5y intervals larger than UA:", len(big), "of", len(dec), "; countries:", big.cntry.nunique(), "of", dec.cntry.nunique())
print(big[["cntry", "r0", "r1", "gap", "dist"]].round(3).to_string(index=False))
print("\ncountries with max interval move > UA:", sorted(big.cntry.unique()))
mx = dec.groupby("cntry").dist.max().sort_values(ascending=False)
print("countries whose largest 7.5-10.5y move < UA:", (mx < ua.dist).sum(), "of", len(mx))
r = p[(p.r0 == 6) & (p.r1 == 10)].copy()
cos = (r.dx * ua.dx + r.dy * ua.dy) / (r.dist * ua.dist)
r["cos_with_UA"] = cos
print("\nR6->R10 moves, all countries:")
print(r[["cntry", "gap", "dist", "cos_with_UA"]].sort_values("dist", ascending=False).round(2).to_string(index=False))
for thr in (0.2, 0.3, 0.4):
    print("others moving >", thr, ":", int(((r.cntry != "UA") & (r.dist > thr)).sum()))
v = pd.read_csv(SITE + "ess_values_centred_all_rounds.csv").set_index(["cntry", "round"])
for col in ["v_power", "v_security", "v_universalism", "v_selfdirection", "v_achievement"]:
    if col not in v.columns: continue
    ch = (v.xs(10, level="round")[col] - v.xs(6, level="round")[col]).dropna().sort_values()
    print(f"\n{col} R6->R10 (n={len(ch)}):", ch.round(2).to_dict())
