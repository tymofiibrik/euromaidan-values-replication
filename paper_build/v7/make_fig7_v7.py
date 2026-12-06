"""Figure 7 for v7: Ukraine's three moves on the value map against (top) other countries' moves over intervals of
similar length and (bottom) other countries' moves between the same ESS rounds. Greyscale.
Run from working_v7/: ../.venv_fig/bin/python code/make_fig7_v7.py"""
import numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt, matplotlib.ticker
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 8.5})
m = pd.read_csv("../site/ess_schwartz_map_all_rounds.csv"); m["t"] = (m.year_min + m.year_max) / 2
rows = []
for c, g in m.groupby("cntry"):
    g = g.sort_values("round").reset_index(drop=True)
    for i in range(len(g)):
        for j in range(i + 1, len(g)):
            a, b = g.loc[i], g.loc[j]
            rows.append(dict(cntry=c, r0=int(a["round"]), r1=int(b["round"]), gap=b.t - a.t, dist=np.hypot(b.x - a.x, b.y - a.y)))
p = pd.DataFrame(rows); o = p[p.cntry != "UA"]
P = [(2, 6, "2005 → 2013"), (6, 10, "2013 → Jan 2022"), (10, 11, "Jan 2022 → 2024")]
fig, axs = plt.subplots(2, 3, figsize=(10, 5.6), sharex="col")
for k, (r0, r1, lab) in enumerate(P):
    u = p[(p.cntry == "UA") & (p.r0 == r0) & (p.r1 == r1)].iloc[0]
    for row, (d, title) in enumerate([(o[(o.gap - u.gap).abs() <= 1.5], "similar length"), (o[(o.r0 == r0) & (o.r1 == r1)], f"Rounds {r0} → {r1}")]):
        ax = axs[row, k]; top = 1.0 if k < 2 else 0.6
        ax.hist(d.dist, bins=np.arange(0, top + 0.001, 0.05 if k < 2 else 0.025), color="#bfbfbf", edgecolor="white")
        ax.axvline(u.dist, color="black", lw=2)
        share = (d.dist < u.dist).mean() * 100
        ax.text(0.97, 0.95, f"Ukraine {u.dist:.2f}\nlarger than {share:.0f}%\nof {len(d)} moves", transform=ax.transAxes, ha="right", va="top", fontsize=7.5,
                bbox=dict(facecolor="white", edgecolor="none", pad=1))
        letter = "abcdef"[row * 3 + k]
        sub = f"other countries, intervals of\n{u.gap - 1.5:.1f}–{u.gap + 1.5:.1f} years" if row == 0 else f"other countries surveyed in\n{title}"
        ax.set_title(f"({letter}) {lab}: {sub}", fontsize=8, loc="left")
        ax.yaxis.set_major_locator(matplotlib.ticker.MaxNLocator(integer=True))
        ax.spines[["top", "right"]].set_visible(False)
        if k == 0: ax.set_ylabel("Number of country intervals")
        if row == 1: ax.set_xlabel("Distance moved on the two value axes")
fig.tight_layout(); fig.savefig("paper/figures/fig_moves_compared_en.png", dpi=600); plt.close(fig)
print("saved")
