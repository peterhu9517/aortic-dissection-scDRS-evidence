# Portable path config (no machine-specific literals)
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
from config import ROOT, DATA_DIR, SUBMISSION_DIR, RESULTS
PROJ, DATA, SUB, RES = str(ROOT), str(DATA_DIR), str(SUBMISSION_DIR), str(RESULTS)
# -*- coding: utf-8 -*-
"""Generate Fig1 (convergence bar chart) and Fig3 (concept schematic) for the AD manuscript."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
import numpy as np

IMG = PROJ + "/output" + "/aortic_dissection_manuscript/stage2/images"

# ----------------------------------------------------------------------------
# Fig 1: Layer 1 (known aortic-disease genes) vs Option 2 (GWAS genes) scDRS
#         z-scores per aortic cell type — wall cells positive, immune negative.
# ----------------------------------------------------------------------------
ct = ["Smooth Muscle", "Fibroblast", "Microvasculature", "Uncharacterized",
      "Lymphocyte", "Macrophage", "Endothelial2", "Endothelial1"]
z_known = [1.0839, 0.5860, -0.1715, -0.2896, -0.8950, -1.1000, -1.1594, -1.7148]
z_gwas  = [0.3925, 0.3223, -0.3474,  0.3327, -0.5133, -0.0806, -0.1104, -0.7138]

order = np.argsort(z_known)[::-1]
ct = [ct[i] for i in order]
z_known = [z_known[i] for i in order]
z_gwas  = [z_gwas[i] for i in order]

x = np.arange(len(ct))
w = 0.38
fig, ax = plt.subplots(figsize=(8.2, 4.6), dpi=300)
b1 = ax.bar(x - w/2, z_known, w, label="Layer 1 · known disease genes", color="#1f4e79", edgecolor="white")
b2 = ax.bar(x + w/2, z_gwas,  w, label="Option 2 · GWAS-derived genes", color="#c55a11", edgecolor="white")
ax.axhline(0, color="#444", lw=0.8)
ax.set_ylabel("scDRS z-score (per-cell-type)", fontsize=11)
ax.set_title("Genetic susceptibility to aortic dissection converges on vascular wall cells",
             fontsize=11.5, fontweight="bold", pad=10)
ax.set_xticks(x)
ax.set_xticklabels(ct, rotation=28, ha="right", fontsize=9)
ax.legend(fontsize=8.5, frameon=False, loc="lower left")
ax.spines[["top", "right"]].set_visible(False)
# annotate the wall-cell enrichment vs depletion
ax.text(0.5, 1.24, "Wall-cell enrichment\n(SMC, Fibroblast)", ha="center", fontsize=8.5, color="#1f4e79", fontweight="bold")
ax.text(6.0, -0.66, "Depleted in immune\n& endothelial cells", ha="center", fontsize=8.5, color="#c0392b", fontweight="bold")
plt.tight_layout()
fig.savefig(f"{IMG}/Fig1_wall_cell_convergence.png", dpi=300, bbox_inches="tight")
plt.close(fig)
print("Fig1 written")

# ----------------------------------------------------------------------------
# Fig 3: Concept schematic — genetic substrate (wall) vs inflammatory effector (macrophage)
# ----------------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(8.4, 3.6), dpi=300)
ax.set_xlim(0, 10); ax.set_ylim(0, 5); ax.axis("off")

def wall_ax(ax, x0, title, highlight):
    # aorta tube
    ax.add_patch(plt.Rectangle((x0, 1.4), 3.4, 2.2, fill=False, color="#888", lw=2.2, ec="#666"))
    # lumen
    ax.add_patch(plt.Rectangle((x0+0.5, 1.7), 2.4, 1.6, color="#eef3f8", ec="none"))
    # cell layer dots
    ypos = [1.65, 2.05, 2.45, 2.85, 3.25]
    labels = ["SMC", "Fibro", "Endo", "Macro", "Lymph"]
    for i, (y, lab) in enumerate(zip(ypos, labels)):
        col = "#c0392b" if (lab in highlight) else "#9bb8d3"
        ax.scatter(x0 + 1.7, y, s=260, color=col, zorder=3, edgecolor="white", lw=1.2)
        ax.text(x0 + 2.55, y, lab, fontsize=8, va="center")
    ax.text(x0 + 1.7, 3.9, title, ha="center", fontsize=10, fontweight="bold")

wall_ax(ax, 0.3, "Healthy aorta", highlight=["SMC", "Fibro"])
wall_ax(ax, 6.3, "Established dissection", highlight=["Macro"])

# arrow + dissociation label
ax.annotate("", xy=(5.9, 2.5), xytext=(4.0, 2.5),
            arrowprops=dict(arrowstyle="->", color="#444", lw=2.2))
ax.text(4.95, 3.38, "Dissociation", ha="center", fontsize=9.5, fontweight="bold", color="#444")
ax.text(4.95, 2.55, "risk is encoded\nin the wall, but\ndisease manifests\nas inflammation",
        ha="center", fontsize=7.6, color="#555")

ax.text(1.7, 0.55, "Polygenic risk encoded\nin SMC / fibroblasts",
        ha="center", fontsize=8, color="#c0392b", fontweight="bold")
ax.text(7.7, 0.55, "Macrophage-centred\ninflammation in disease",
        ha="center", fontsize=8, color="#c0392b", fontweight="bold")

plt.tight_layout()
fig.savefig(f"{IMG}/Fig3_concept_schematic.png", dpi=300, bbox_inches="tight")
plt.close(fig)
print("Fig3 written")
