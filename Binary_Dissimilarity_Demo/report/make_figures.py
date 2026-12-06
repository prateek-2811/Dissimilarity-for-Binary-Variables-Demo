"""Generates the matplotlib figures used in the report (run from /report)."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from dissimilarity import (PATIENTS, dissimilarity_matrix)

plt.rcParams.update({"font.size": 10, "font.family": "serif",
                     "mathtext.fontset": "cm", "axes.spines.top": False,
                     "axes.spines.right": False})
os.makedirs("figures", exist_ok=True)

# ---------------------------------------------------------------- Figure A
# Effect of adding attributes on which both objects are 0 (q=2, r=1, s=1)
q, r, s = 2, 1, 1
t = np.unique(np.round(np.logspace(0, 3, 200)).astype(int))   # joint absences
d_sym = (r + s) / (q + r + s + t)
d_asym = np.full_like(d_sym, (r + s) / (q + r + s), dtype=float)

fig, ax = plt.subplots(figsize=(5.6, 3.3))
ax.plot(t, d_asym, lw=2.2, color="#c0392b", label=r"asymmetric / Jaccard  $d=\frac{r+s}{q+r+s}$")
ax.plot(t, d_sym, lw=2.2, color="#1f5fa8", label=r"symmetric  $d=\frac{r+s}{q+r+s+t}$")
for tv in (6, 96):
    v = (r + s) / (q + r + s + tv)
    ax.plot([tv], [v], "o", color="#1f5fa8")
    ax.annotate(f"t={tv}: {v:.2f}", (tv, v), textcoords="offset points",
                xytext=(8, 8), fontsize=8.5, color="#1f5fa8")
ax.set_xscale("log")
ax.set_ylim(0, 0.62)
ax.set_xlabel(r"number of attributes where both objects are 0 ($t$, log scale)")
ax.set_ylabel("dissimilarity")
ax.set_title(r"Fixed $q=2,\ r=1,\ s=1$: only $t$ changes", fontsize=10)
ax.legend(frameon=False, fontsize=8.5, loc="center right")
ax.grid(alpha=.25)
fig.tight_layout()
fig.savefig("figures/fig_t_effect.pdf"); fig.savefig("figures/fig_t_effect.png", dpi=200)
plt.close(fig)

# ---------------------------------------------------------------- Figure B
names = list(PATIENTS); rows = list(PATIENTS.values())
fig, axes = plt.subplots(1, 2, figsize=(7.2, 3.1), layout="constrained")
for ax, meas, title in zip(axes, ["symmetric", "asymmetric"],
                           ["Symmetric  (denominator $p=6$)",
                            "Asymmetric / Jaccard  ($q+r+s$)"]):
    D = np.array(dissimilarity_matrix(rows, meas))
    im = ax.imshow(D, cmap="YlOrRd", vmin=0, vmax=1)
    ax.set_xticks(range(3)); ax.set_yticks(range(3))
    ax.set_xticklabels(names); ax.set_yticklabels(names)
    ax.set_title(title, fontsize=9)
    for i in range(3):
        for j in range(3):
            ax.text(j, i, f"{D[i, j]:.2f}", ha="center", va="center",
                    color="white" if D[i, j] > .6 else "black", fontsize=10)
    for sp in ax.spines.values(): sp.set_visible(False)
fig.colorbar(im, ax=axes, shrink=.85, label="dissimilarity")
fig.savefig("figures/fig_patient_matrices.pdf", bbox_inches="tight")
fig.savefig("figures/fig_patient_matrices.png", dpi=200, bbox_inches="tight")
plt.close(fig)
print("figures written")
