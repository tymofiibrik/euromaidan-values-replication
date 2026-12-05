"""H4: did Ukraine move towards the value profile of EU member states? Country-level means only.
Map: ess_schwartz_map_all_rounds.csv, x = openness minus conservation, y = self-transcendence minus self-enhancement.
Run from working_v7/: python code/numbers_v7_h4.py"""
import numpy as np, pandas as pd
m = pd.read_csv("../site/ess_schwartz_map_all_rounds.csv")
EU = {"AT","BE","BG","HR","CY","CZ","DK","EE","FI","FR","DE","GR","HU","IE","IT","LV","LT","LU","MT","NL","PL","PT","RO","SK","SI","ES","SE"}
out = []
for r in (2, 6, 10, 11):
    g = m[m["round"] == r]
    ua = g[g.cntry == "UA"].iloc[0]
    eu = g[g.cntry.isin(EU)]
    cx, cy = eu.x.mean(), eu.y.mean()
    d = np.hypot(ua.x - cx, ua.y - cy)
    rank_x = (g.x > ua.x).sum() + 1
    nearer = (np.hypot(eu.x - cx, eu.y - cy) > d).mean()
    out.append(dict(round=r, n_eu=len(eu), ua_x=ua.x, ua_y=ua.y, eu_x=cx, eu_y=cy, gap_x=ua.x - cx, gap_y=ua.y - cy, dist_to_eu=d,
                    ua_rank_openness=f"{rank_x}/{len(g)}", share_eu_farther_from_centroid=nearer))
o = pd.DataFrame(out).round(3); print(o.to_string(index=False))
# same EU set in R6 and R10 (countries surveyed in both)
both = set(m[m["round"] == 6].cntry) & set(m[m["round"] == 10].cntry) & EU
print("\nEU countries in both R6 and R10:", sorted(both))
for r in (6, 10, 11):
    g = m[m["round"] == r]; ua = g[g.cntry == "UA"].iloc[0]; eu = g[g.cntry.isin(both)]
    print(r, "dist to same-set EU centroid", round(np.hypot(ua.x - eu.x.mean(), ua.y - eu.y.mean()), 3), "gap_x", round(ua.x - eu.x.mean(), 3), "gap_y", round(ua.y - eu.y.mean(), 3))
# direction of Ukraine's move relative to the direction towards the EU centroid in R6
g6 = m[m["round"] == 6]; ua6 = g6[g6.cntry == "UA"].iloc[0]; ua10 = m[(m["round"] == 10) & (m.cntry == "UA")].iloc[0]
eu6 = g6[g6.cntry.isin(EU)]
v = np.array([ua10.x - ua6.x, ua10.y - ua6.y]); w = np.array([eu6.x.mean() - ua6.x, eu6.y.mean() - ua6.y])
print("\ncos(UA move 2013->2022, direction to EU centroid 2012-13):", round(v @ w / np.linalg.norm(v) / np.linalg.norm(w), 3))
