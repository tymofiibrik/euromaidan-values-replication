"""Figures 3 and 4 for v7 (5 Dec 2026), greyscale so that they print in black and white.
Figure 3: mean ratings of the ten values, 2013, Jan 2022, 2024 (23 oblasts; numbers of Table 3), vertical bars.
Figure 4: priorities (MRAT-centred scores: rating minus the respondent's mean of all 21 portraits) with 95% CIs,
country-level estimates for Ukraine from ../site/ess_values_centred_all_rounds.csv (all territory surveyed).
Run from working_v7/: ../.venv_fig/bin/python code/make_fig3_fig4_v7.py"""
import numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "hatch.linewidth": 0.6})
YEARS = ["2013", "Jan 2022", "2024"]
STYLE = [dict(facecolor="white", edgecolor="black", hatch="////"), dict(facecolor="#8c8c8c", edgecolor="black"),
         dict(facecolor="#1a1a1a", edgecolor="black")]
NAMES = ["Security", "Conformity", "Tradition", "Benevolence", "Universalism", "Self-direction", "Stimulation", "Hedonism", "Achievement", "Power"]

def bars(ax, order, data, err=None):
    x = np.arange(len(order)); w = 0.27
    for k, yr in enumerate(YEARS):
        vals = [data[v][k] for v in order]
        e = None if err is None else [1.96 * err[v][k] for v in order]
        ax.bar(x + (k - 1) * w, vals, w, yerr=e, capsize=2, error_kw=dict(lw=0.8), label=yr, lw=0.7, **STYLE[k])
    ax.set_xticks(x); ax.set_xticklabels(order, rotation=35, ha="right")
    ax.spines[["top", "right"]].set_visible(False)
    ax.legend(frameon=False, ncol=3, loc="upper right")

# Figure 3: ratings (Table 3)
R = {"Security": (4.71, 4.94, 4.91), "Conformity": (4.17, 4.12, 4.10), "Tradition": (4.09, 4.13, 4.09), "Benevolence": (4.52, 4.68, 4.62),
     "Universalism": (4.48, 4.72, 4.69), "Self-direction": (4.15, 4.39, 4.31), "Stimulation": (3.47, 3.59, 3.48), "Hedonism": (3.53, 3.79, 3.74),
     "Achievement": (3.93, 3.81, 3.71), "Power": (3.95, 3.52, 3.46)}
order = sorted(R, key=lambda v: -R[v][0])
fig, ax = plt.subplots(figsize=(8, 4))
bars(ax, order, R); ax.set_ylim(3, 5.2); ax.set_ylabel("Mean rating (scale 1–6)")
fig.tight_layout(); fig.savefig("paper/figures/fig_value_ratings_en.png", dpi=600); plt.close(fig)

# Figure 4: priorities with 95% CIs
v = pd.read_csv("../site/ess_values_centred_all_rounds.csv"); u = v[v.cntry == "UA"].set_index("round")
key = {n: "v_" + n.lower().replace("-", "") for n in NAMES}
P = {n: tuple(u.loc[r, key[n]] for r in (6, 10, 11)) for n in NAMES}
E = {n: tuple(u.loc[r, key[n] + "_se"] for r in (6, 10, 11)) for n in NAMES}
order = sorted(P, key=lambda n: -P[n][0])
fig, ax = plt.subplots(figsize=(8, 4.2))
bars(ax, order, P, E); ax.axhline(0, color="black", lw=0.8, ls="--")
ax.set_ylabel("Priority (rating minus the person's mean rating)")
ax.text(len(order) - 0.6, 0.03, "above 0: more important than the\nperson's average value", ha="right", va="bottom", fontsize=7.5, color="#333")
fig.tight_layout(); fig.savefig("paper/figures/fig_value_priorities_en.png", dpi=600); plt.close(fig)
print(pd.DataFrame(P, index=YEARS).T.round(2))
