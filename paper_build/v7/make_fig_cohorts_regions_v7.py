"""Figures 10 (cohorts) and 11 (macro-regions) for v7, redrawn in greyscale, with the values of each higher-order group named.
Inputs: the v5 result tables (working_v5/R_one_file/results/figure_5_cohort_means.csv, figure_6_regions.csv).
Run from working_v7/: ../.venv_fig/bin/python code/make_fig_cohorts_regions_v7.py"""
import numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 8.5})
RES = "../working_v5/R_one_file/results/"
GROUPS = {"Self-enhancement": "power, achievement", "Self-transcendence": "universalism, benevolence",
          "Openness to change": "self-direction, stimulation, hedonism", "Conservation": "security, conformity, tradition"}
# ---- cohorts
c = pd.read_csv(RES + "figure_5_cohort_means.csv")
coh = ["before 1950", "1950-64", "1965-79", "1980-94", "1995 and later"]
lab = ["before\n1950", "1950–64", "1965–79", "1980–94", "1995\nand later"]
ST = {2013: dict(color="#9a9a9a", ls="-", marker="o", mfc="white", label="July–August 2013"),
      2022: dict(color="black", ls="-", marker="s", mfc="black", label="January–February 2022"),
      2024: dict(color="black", ls="--", marker="^", mfc="white", label="May–July 2024")}
fig, axs = plt.subplots(2, 2, figsize=(9, 6.6), sharey=True)
for ax, (g, vals), letter in zip(axs.flat, GROUPS.items(), "abcd"):
    for yr, st in ST.items():
        d = c[(c.indicator == g) & (c.year == yr)].set_index("cohort").reindex(coh)
        ax.plot(range(5), d.average, lw=1.4, ms=5, **st)
        small = d.n < 100
        if small.any():
            for i in np.where(small)[0]:
                ax.annotate(f"n={int(d.n.iloc[i])}", (i, d.average.iloc[i]), textcoords="offset points", xytext=(7, -2), ha="left", va="center", fontsize=6.5, color="#555")
    ax.set_title(f"({letter}) {g}\n({vals})", loc="left", fontsize=9)
    ax.set_xticks(range(5)); ax.set_xticklabels(lab, fontsize=7.5); ax.set_xlim(-0.3, 4.65)
    ax.spines[["top", "right"]].set_visible(False); ax.grid(axis="y", color="#e5e5e5", lw=0.6)
for ax in axs[:, 0]: ax.set_ylabel("Mean rating (scale 1–6)")
for ax in axs[1]: ax.set_xlabel("Year of birth")
h, l = axs[0, 0].get_legend_handles_labels()
fig.legend(h, l, loc="lower center", ncol=3, frameon=False)
fig.tight_layout(rect=(0, 0.05, 1, 1)); fig.savefig("paper/figures/fig_cohorts_en.png", dpi=600); plt.close(fig)
# ---- regions
r = pd.read_csv(RES + "figure_6_regions.csv"); r = r[r.kind == "group"]
REG = [("West", "o", "black"), ("Centre", "s", "white"), ("South", "^", "black"), ("East", "D", "white")]
fig, ax = plt.subplots(figsize=(8.5, 5.2))
order = list(GROUPS)
for k, (reg, mk, fc) in enumerate(REG):
    d = r[r.macro_region == reg].set_index("indicator").reindex(order)
    y = np.arange(len(order))[::-1] + (1.5 - k) * 0.18
    ax.errorbar(d.change, y, xerr=[d.change - d.lower_95, d.upper_95 - d.change], fmt=mk, mfc=fc, mec="black", ecolor="black",
                ms=6, capsize=2.5, lw=1, label=reg)
ax.axvline(0, color="#555", lw=0.8)
ax.set_yticks(np.arange(len(order))[::-1]); ax.set_yticklabels([f"{g}\n({v})" for g, v in GROUPS.items()], fontsize=8)
ax.set_xlabel("Change in priority, July 2013 → January 2022 (points)")
ax.spines[["top", "right"]].set_visible(False); ax.grid(axis="x", color="#e5e5e5", lw=0.6)
ax.legend(loc="lower center", bbox_to_anchor=(0.5, -0.28), ncol=4, frameon=False)
fig.tight_layout(); fig.savefig("paper/figures/fig_regions_en.png", dpi=600); plt.close(fig)
print("saved")
