"""Figure 2 for v7 (5 Dec 2026): Schwartz's circle of ten values inside four quadrants, one per higher-order
group, in greyscale with hatching so that it prints in black and white. After Schwartz (1992; 2012).
Run from working_v7/: ../.venv_fig/bin/python code/make_fig2_v7.py"""
import numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Wedge, Rectangle, Circle
plt.rcParams.update({"font.family": "DejaVu Sans", "hatch.linewidth": 0.6})
# quadrant: (name, angle0, values counter-clockwise, fill grey, hatch, label position, alignment)
Q = [("OPENNESS\nTO CHANGE", 0, ["Self-\ndirection", "Stimulation", "Hedonism"], "white", "////", (1.28, 1.28), ("right", "top")),
     ("SELF-\nENHANCEMENT", 90, ["Achieve-\nment", "Power"], "#d9d9d9", "", (-1.28, 1.28), ("left", "top")),
     ("CONSERVATION", 180, ["Security", "Conformity", "Tradition"], "white", "....", (-1.28, -1.28), ("left", "bottom")),
     ("SELF-\nTRANSCENDENCE", 270, ["Benevo-\nlence", "Universalism"], "#f0f0f0", "\\\\\\\\", (1.28, -1.28), ("right", "bottom"))]
fig, ax = plt.subplots(figsize=(6.2, 6.2))
for name, a0, vals, fill, hatch, (lx, ly), (ha, va) in Q:
    x0 = 0 if a0 in (0, 270) else -1.32; y0 = 0 if a0 in (0, 90) else -1.32
    ax.add_patch(Rectangle((x0, y0), 1.32, 1.32, facecolor=fill, hatch=hatch, edgecolor="#9a9a9a", lw=0))
    ax.text(lx, ly, name, ha=ha, va=va, fontsize=10, weight="bold", linespacing=1.05,
            bbox=dict(facecolor="white", edgecolor="black", lw=0.6, pad=3))
    w = 90 / len(vals)
    for i, v in enumerate(vals):
        t0 = a0 + i * w; t1 = t0 + w
        ax.add_patch(Wedge((0, 0), 1.0, t0, t1, width=0.55, facecolor="white", edgecolor="black", lw=1.0))
        mid = np.deg2rad((t0 + t1) / 2)
        ax.text(0.725 * np.cos(mid), 0.725 * np.sin(mid), v, ha="center", va="center", fontsize=8, linespacing=1.0)
ax.plot([-1.32, 1.32], [0, 0], color="black", lw=1.6); ax.plot([0, 0], [-1.32, 1.32], color="black", lw=1.6)
ax.add_patch(Rectangle((-1.32, -1.32), 2.64, 2.64, fill=False, edgecolor="black", lw=1.2))
ax.add_patch(Circle((0, 0), 0.45, facecolor="white", edgecolor="black", lw=1.0, zorder=3))
ax.text(0, 0, "Opposite\nquadrants\nconflict", ha="center", va="center", fontsize=7.5, color="#333", zorder=4, linespacing=1.1)
ax.set_xlim(-1.36, 1.36); ax.set_ylim(-1.36, 1.36); ax.set_aspect("equal"); ax.axis("off")
fig.tight_layout(); fig.savefig("paper/figures/fig_schwartz_circle_en.png", dpi=600); plt.close(fig)
print("saved")
