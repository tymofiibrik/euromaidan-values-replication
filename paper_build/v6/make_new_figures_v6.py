"""New figures for working version 6 (4 Dec 2026): timeline, Schwartz circle,
Ukraine's moves on the value map compared with other ESS countries, and
changes in power and security, ESS Round 6 -> Round 10, by country.
Inputs: ../site/ess_schwartz_map_all_rounds.csv, ../site/ess_values_centred_all_rounds.csv
Run from working_v6/:  python code/make_new_figures_v6.py
"""
import numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Wedge, Circle
OUT = "paper/figures/"; SITE = "../site/"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9})

# ---------- Figure 1: timeline ----------
def d(y, m, day=15): return y + (m - 1) / 12 + (day - 1) / 365
ess = [("Round 2\nFeb–Mar 2005", d(2005, 2), d(2005, 3, 31)),
       ("Round 3\nDec 2006–Jan 2007", d(2006, 12), d(2007, 1, 31)),
       ("Round 4\nMar–Apr 2009", d(2009, 3), d(2009, 4, 30)),
       ("Round 5\nJun–Jul 2011", d(2011, 6), d(2011, 7, 31)),
       ("Round 6\n11 Jul–9 Aug 2013", d(2013, 7, 11), d(2013, 8, 9)),
       ("Round 10\n18 Jan–8 Feb 2022", d(2022, 1, 18), d(2022, 2, 8)),
       ("Round 11\n30 Apr–3 Jul 2024", d(2024, 4, 30), d(2024, 7, 3))]
events = [(d(2004, 11, 22), "Orange Revolution\n(Nov 2004–Jan 2005)"),
          (d(2013, 11, 21), "Euromaidan\n(21 Nov 2013–22 Feb 2014)"),
          (d(2014, 3, 18), "Annexation of Crimea\n(Feb–Mar 2014)"),
          (d(2014, 4, 15), "War in Donbas\n(from Apr 2014)"),
          (d(2014, 6, 27), "EU Association\nAgreement signed (Jun 2014)"),
          (d(2017, 6, 11), "Visa-free travel\nto the EU (Jun 2017)"),
          (d(2019, 4, 21), "Presidential and\nparliamentary elections (2019)"),
          (d(2022, 2, 24), "Full-scale invasion\n(24 Feb 2022)"),
          (d(2022, 6, 23), "EU candidate status\n(Jun 2022)")]
fig, ax = plt.subplots(figsize=(10, 3.6))
ax.axhline(0, color="black", lw=1.2)
for lab, a, b in ess:
    ax.add_patch(plt.Rectangle((a, -0.12), max(b - a, 0.12), 0.24, color="#1f5fa8"))
for k, (lab, a, b) in enumerate(ess):
    ax.text((a + b) / 2, -0.22 - (0.32 if k % 2 else 0), lab, ha="center", va="top", fontsize=6.8, color="#1f5fa8")
pos = [(2004.9, 0.35), (2011.2, 1.75), (2013.9, 1.15), (2014.2, 0.45), (2016.6, 1.75),
       (2017.5, 0.45), (2019.4, 1.15), (2021.0, 0.45), (2023.3, 1.15)]
for (x, lab), (xt, h) in zip(events, pos):
    ax.plot([x, xt], [0.12, h], color="#b33", lw=0.7)
    ax.plot(x, 0, "o", color="#b33", ms=4)
    ax.text(xt, h + 0.03, lab, ha="center", va="bottom", fontsize=6.8, color="#7a1f1f")
ax.axvspan(d(2013, 8, 9), d(2022, 1, 18), color="#eeeeee", zorder=0)
ax.text((d(2013, 8, 9) + d(2022, 1, 18)) / 2, -1.0, "No ESS fieldwork in Ukraine (Rounds 7–9)",
        ha="center", fontsize=7, style="italic", color="#555")
ax.set_xlim(2003, 2025.5); ax.set_ylim(-1.1, 2.4); ax.set_yticks([])
ax.set_xticks(range(2004, 2026, 2))
for s in ["left", "right", "top"]: ax.spines[s].set_visible(False)
ax.text(2003.0, -0.35, "ESS rounds\nin Ukraine", fontsize=7, color="#1f5fa8", weight="bold")
ax.text(2003.0, 1.9, "Events", fontsize=7, color="#7a1f1f", weight="bold")
fig.tight_layout(); fig.savefig(OUT + "fig_timeline_en.png", dpi=300); plt.close(fig)

# ---------- Figure 2: Schwartz circle ----------
vals = ["Self-direction", "Stimulation", "Hedonism", "Achievement", "Power",
        "Security", "Conformity", "Tradition", "Benevolence", "Universalism"]
grp = {"Openness to change": (["Self-direction", "Stimulation", "Hedonism"], "#f2c14e"),
       "Self-enhancement": (["Achievement", "Power"], "#e07a5f"),
       "Conservation": (["Security", "Conformity", "Tradition"], "#81b29a"),
       "Self-transcendence": (["Benevolence", "Universalism"], "#5b8ec9")}
fig, ax = plt.subplots(figsize=(7, 5))
step = 360 / len(vals); start = 90 + step / 2
for i, v in enumerate(vals):
    col = [c for g, (vs, c) in grp.items() if v in vs][0]
    t1 = start + i * step; t0 = t1 - step
    ax.add_patch(Wedge((0, 0), 1, t0, t1, width=0.5, facecolor=col, edgecolor="white", lw=2))
    mid = np.deg2rad((t0 + t1) / 2)
    ax.text(0.75 * np.cos(mid), 0.75 * np.sin(mid), v, ha="center", va="center", fontsize=7.5)
for g, (vs, c) in grp.items():
    angs = [start + (vals.index(v) + 0.5) * step - step for v in vs]
    a = np.deg2rad(np.mean(angs)); ax.text(1.12 * np.cos(a), 1.12 * np.sin(a), g, ha=("left" if np.cos(a) > 0.2 else "right" if np.cos(a) < -0.2 else "center"), va="center",
                                         fontsize=9, weight="bold", color=c)
ax.text(0, 0, "Ten basic values\nand four groups", ha="center", va="center", fontsize=8, color="#444")
ax.set_xlim(-2.3, 2.3); ax.set_ylim(-1.35, 1.35); ax.set_aspect("equal"); ax.axis("off")
fig.tight_layout(); fig.savefig(OUT + "fig_schwartz_circle_en.png", dpi=300); plt.close(fig)

# ---------- Figure 6: moves on the value map ----------
m = pd.read_csv(SITE + "ess_schwartz_map_all_rounds.csv"); m["t"] = (m.year_min + m.year_max) / 2
rows = []
for c, g in m.groupby("cntry"):
    g = g.sort_values("round").reset_index(drop=True)
    for i in range(len(g)):
        for j in range(i + 1, len(g)):
            a, b = g.loc[i], g.loc[j]
            rows.append(dict(cntry=c, r0=a["round"], r1=b["round"], gap=b.t - a.t,
                             dist=np.hypot(b.x - a.x, b.y - a.y)))
p = pd.DataFrame(rows)
dec = p[(p.gap >= 7.5) & (p.gap <= 10.5) & (p.cntry != "UA")]
sh = p[(p.gap <= 3) & (p.r1 - p.r0 == 1) & (p.cntry != "UA")]
ua = p[p.cntry == "UA"].set_index(["r0", "r1"]).dist
fig, axs = plt.subplots(1, 2, figsize=(10, 3.6))
axs[0].hist(dec.dist, bins=np.arange(0, 1.0, 0.05), color="#bbbbbb", edgecolor="white")
for (r, lab, col) in [((6, 10), "Ukraine 2013→2022", "#c0392b"), ((2, 6), "Ukraine 2005→2013", "#1f5fa8")]:
    axs[0].axvline(ua[r], color=col, lw=2); axs[0].text(ua[r] + 0.01, axs[0].get_ylim()[1] * (0.9 if r == (6, 10) else 0.75), lab, color=col, fontsize=8)
axs[0].set_title(f"(a) Moves over 7.5–10.5 years, other countries (n = {len(dec)})", fontsize=9)
axs[0].set_xlabel("Distance moved on the value map"); axs[0].set_ylabel("Number of country intervals")
axs[1].hist(sh.dist, bins=np.arange(0, 0.6, 0.025), color="#bbbbbb", edgecolor="white")
axs[1].axvline(ua[(10, 11)], color="#c0392b", lw=2)
axs[1].text(ua[(10, 11)] + 0.01, axs[1].get_ylim()[1] * 0.9, "Ukraine 2022→2024", color="#c0392b", fontsize=8)
axs[1].set_title(f"(b) Moves between consecutive rounds, ≤3 years (n = {len(sh)})", fontsize=9)
axs[1].set_xlabel("Distance moved on the value map")
for a in axs: a.spines[["top", "right"]].set_visible(False)
fig.tight_layout(); fig.savefig(OUT + "fig_moves_compared_en.png", dpi=300); plt.close(fig)

# ---------- Figure 7: power and security R6 -> R10 ----------
v = pd.read_csv(SITE + "ess_values_centred_all_rounds.csv").set_index(["cntry", "round"])
fig, axs = plt.subplots(1, 2, figsize=(10, 4.2))
for ax, col, title in [(axs[0], "v_power", "(a) Power"), (axs[1], "v_security", "(b) Security")]:
    ch = (v.xs(10, level="round")[col] - v.xs(6, level="round")[col]).dropna().sort_values()
    colors = ["#c0392b" if c == "UA" else "#999999" for c in ch.index]
    ax.barh(range(len(ch)), ch.values, color=colors)
    ax.set_yticks(range(len(ch))); ax.set_yticklabels(ch.index, fontsize=7)
    ax.axvline(0, color="black", lw=0.6); ax.set_title(title, fontsize=9)
    ax.set_xlabel("Change in priority, Round 6 (2012–13) → Round 10 (2020–22)")
    ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout(); fig.savefig(OUT + "fig_power_security_countries_en.png", dpi=300); plt.close(fig)

# numbers for the text
pd.Series({"dec_n": len(dec), "dec_countries": dec.cntry.nunique(), "dec_mean": dec.dist.mean(),
           "dec_median": dec.dist.median(), "ua_13_22": ua[(6, 10)], "ua_05_13": ua[(2, 6)],
           "ua_13_22_share_larger_than": (dec.dist < ua[(6, 10)]).mean(),
           "sh_n": len(sh), "sh_mean": sh.dist.mean(), "sh_median": sh.dist.median(),
           "ua_22_24": ua[(10, 11)], "ua_22_24_share_smaller_than": (sh.dist > ua[(10, 11)]).mean()}
          ).to_csv("code/numbers_v6_comparison.csv")
print(open("code/numbers_v6_comparison.csv").read())
