# Portable path config (no machine-specific literals)
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
from config import ROOT, DATA_DIR, SUBMISSION_DIR, RESULTS
PROJ, DATA, SUB, RES = str(ROOT), str(DATA_DIR), str(SUBMISSION_DIR), str(RESULTS)
# -*- coding: utf-8 -*-
"""Graphical abstract — tri-level single-cell evidence chain in aortic dissection."""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

OUT = (PROJ + "/output" + "/"
       r"aortic_dissection_manuscript/stage2/images/Fig4_graphical_abstract.png")
os.makedirs(os.path.dirname(OUT), exist_ok=True)

BLUE, ORANGE = "#1f4e79", "#c55a11"
GREY, PALE_BLUE, PALE_ORANGE = "#4a4a4a", "#eaf1f8", "#fdf0e6"
LINE = "#c9d6e4"

fig, ax = plt.subplots(figsize=(15, 8.6), dpi=200)
fig.patch.set_facecolor("white")
ax.set_xlim(0, 15)
ax.set_ylim(0, 8.6)
ax.axis("off")

ax.text(7.5, 8.28, "TRI-LEVEL SINGLE-CELL EVIDENCE CHAIN",
        ha="center", va="center", fontsize=15.5, fontweight="bold", color=BLUE)
ax.text(7.5, 7.92,
        "Aortic dissection: genetic susceptibility resides in the vessel wall, "
        "while manifest disease is marked by macrophage inflammation",
        ha="center", va="center", fontsize=9.2, color=GREY)


def box(x, y, w, h, fc, ec, lw=1.6, r=0.16, zorder=1):
    ax.add_patch(FancyBboxPatch(
        (x, y), w, h,
        boxstyle="round,pad=0.02,rounding_size={}".format(r),
        linewidth=lw, edgecolor=ec, facecolor=fc, zorder=zorder))


def bar_label(cx, y, w, h, text, color, fs=8.6):
    box(cx - w / 2, y - h / 2, w, h, color, color, lw=0, r=0.07, zorder=3)
    ax.text(cx, y, text, ha="center", va="center", fontsize=fs,
            fontweight="bold", color="white", zorder=4)


CW, CH, CY = 4.25, 3.72, 3.78
X1, X2, X3 = 0.45, 5.375, 10.30
C1, C2, C3 = X1 + CW / 2, X2 + CW / 2, X3 + CW / 2

box(X1, CY, CW, CH, PALE_BLUE, BLUE)
box(X2, CY, CW, CH, PALE_BLUE, BLUE)
box(X3, CY, CW, CH, PALE_ORANGE, ORANGE)

# --- Layer 1 ---
ax.text(C1, 7.24, "LAYER 1", ha="center", fontsize=11.5, fontweight="bold", color=BLUE)
ax.text(C1, 6.93, "Healthy human aorta", ha="center", fontsize=10, color=GREY)
ax.plot([X1 + 0.28, X1 + CW - 0.28], [6.74, 6.74], color=LINE, lw=1.0)
ax.text(C1, 6.44, "57,999 cells  ·  8 annotated cell types", ha="center", fontsize=8.8, color=GREY)
ax.text(C1, 6.10, "scDRS  ·  16 known aortic-disease genes", ha="center", fontsize=8.8, color=GREY)
ax.text(C1, 5.62, "SMC          z = +1.08", ha="center", fontsize=9.4, fontweight="bold", color=BLUE)
ax.text(C1, 5.27, "Fibroblast   z = +0.59", ha="center", fontsize=9.4, fontweight="bold", color=BLUE)
ax.text(C1, 4.92, "Macrophage   z = \u22121.10", ha="center", fontsize=9.4, fontweight="bold", color=ORANGE)
bar_label(C1, 4.28, CW - 0.5, 0.42, "GENETIC RISK  \u2192  WALL CELLS", BLUE)

# --- Option 2 ---
ax.text(C2, 7.24, "OPTION 2", ha="center", fontsize=11.5, fontweight="bold", color=BLUE)
ax.text(C2, 6.93, "GWAS \u2192 gene \u2192 scDRS", ha="center", fontsize=10, color=GREY)
ax.plot([X2 + 0.28, X2 + CW - 0.28], [6.74, 6.74], color=LINE, lw=1.0)
ax.text(C2, 6.44, "Same 57,999 healthy-aorta cells", ha="center", fontsize=8.8, color=GREY)
ax.text(C2, 6.10, "Hypothesis-free gene-set reconstruction", ha="center", fontsize=8.8, color=GREY)
ax.text(C2, 5.66, "SMC z = +0.39  ·  Fibroblast z = +0.32", ha="center", fontsize=9.0, color=BLUE)
ax.text(C2, 5.18, "r = 0.78", ha="center", fontsize=17, fontweight="bold", color=BLUE)
ax.text(C2, 4.85, "independent convergence on the wall", ha="center", fontsize=8.5, color=GREY)
bar_label(C2, 4.28, CW - 0.5, 0.42, "WALL-CELL MAP REPLICATED", BLUE)

# --- Layer 2 ---
ax.text(C3, 7.24, "LAYER 2", ha="center", fontsize=11.5, fontweight="bold", color=ORANGE)
ax.text(C3, 6.93, "Established disease tissue", ha="center", fontsize=10, color=GREY)
ax.plot([X3 + 0.28, X3 + CW - 0.28], [6.74, 6.74], color=LINE, lw=1.0)
ax.text(C3, 6.44, "6 GEO cohorts  ·  ~293,000 cells", ha="center", fontsize=8.8, color=GREY)
ax.text(C3, 6.10, "16-gene module: Disease vs Control", ha="center", fontsize=8.8, color=GREY)
ax.text(C3, 5.62, "Macrophage \u2191 in 4 / 5 cohorts", ha="center", fontsize=9.4, fontweight="bold", color=ORANGE)
ax.text(C3, 5.27, "Wall cells: inconsistent direction", ha="center", fontsize=9.0, color=GREY)
ax.text(C3, 4.92, "4 cohorts P < 1\u00d710\u207b\u00b9\u2076", ha="center", fontsize=8.5, color=GREY)
bar_label(C3, 4.28, CW - 0.5, 0.42, "DISEASE EFFECTOR  \u2192  MACROPHAGE", ORANGE, 8.4)

# --- arrows ---
ax.add_patch(FancyArrowPatch((X1 + CW + 0.06, 5.55), (X2 - 0.06, 5.55),
                             arrowstyle="-|>", mutation_scale=15, lw=1.8,
                             color=BLUE, zorder=5))
ax.add_patch(FancyArrowPatch((X2 + CW + 0.06, 5.55), (X3 - 0.06, 5.55),
                             arrowstyle="-|>", mutation_scale=15, lw=1.8,
                             color=ORANGE, zorder=5))
ax.text((X1 + CW + X2) / 2, 5.86, "converge", ha="center", fontsize=7.0, color=BLUE)
ax.text((X2 + CW + X3) / 2, 5.86, "validate", ha="center", fontsize=7.0, color=ORANGE)

# --- dissociation band ---
ax.text(7.5, 3.35, "DISSOCIATION OF GENETIC SUBSTRATE AND DISEASE EFFECTOR",
        ha="center", va="center", fontsize=9.6, fontweight="bold", color=GREY)
box(0.45, 1.35, 6.70, 1.72, BLUE, BLUE, lw=0, r=0.10)
box(7.85, 1.35, 6.70, 1.72, ORANGE, ORANGE, lw=0, r=0.10)
ax.text(3.80, 2.63, "GENETIC SUBSTRATE", ha="center", fontsize=11.5,
        fontweight="bold", color="white")
ax.text(3.80, 2.18, "Healthy wall \u2014 smooth muscle + fibroblast", ha="center",
        fontsize=9.0, color="white")
ax.text(3.80, 1.79, "Polygenic risk present before any dissection", ha="center",
        fontsize=8.4, color="white")
ax.text(11.20, 2.63, "DISEASE EFFECTOR", ha="center", fontsize=11.5,
        fontweight="bold", color="white")
ax.text(11.20, 2.18, "Macrophage-centred inflammation", ha="center",
        fontsize=9.0, color="white")
ax.text(11.20, 1.79, "Reproducible across independent cohorts", ha="center",
        fontsize=8.4, color="white")
ax.text(7.5, 2.20, "\u2260", ha="center", va="center", fontsize=21,
        fontweight="bold", color=GREY)

ax.text(7.5, 0.78,
        "Curated aortic-disease genes  ·  GWAS summary statistics  ·  6 independent GEO cohorts "
        "(39 samples + one 124,901-cell cohort)  ·  16-gene disease module",
        ha="center", fontsize=7.6, color=GREY)
ax.text(7.5, 0.42,
        "scDRS = single-cell disease-relevance scoring; SMC = smooth muscle cell; "
        "AD = aortic dissection; GEO = Gene Expression Omnibus",
        ha="center", fontsize=7.0, color="#777777")

plt.savefig(OUT, dpi=200, facecolor="white", bbox_inches="tight")
print("saved:", OUT)
