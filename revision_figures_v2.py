# Portable path config (no machine-specific literals)
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
from config import ROOT, DATA_DIR, SUBMISSION_DIR, RESULTS
PROJ, DATA, SUB, RES = str(ROOT), str(DATA_DIR), str(SUBMISSION_DIR), str(RESULTS)
# -*- coding: utf-8 -*-
"""Final revision figure set (v2): legible, clearly labelled, no in-figure fine print.

Response to Editor comment 5 / Reviewer 2 point 1 and final audit:
  - Defensive fine print previously embedded in the graphics is REMOVED; its
    content (directionality, non-independence, exploratory status, association
    not causation) now lives in the figure legends and the main text.
  - Larger fonts, explicit panel labels (A/B), wider layout, unbroken/rotated Fig. 1 labels.
  - Fig. 2 displays three decimals so the GSE226492 macrophage delta (-0.004) is visible.
  - Fig. 3 and the graphical abstract state the calibrated statistics: the negative
    control exposed Welch-test miscalibration (not support for wall-cell enrichment),
    MC assoc_mcp = 0.0030 for SMC (not donor-aware), and no cohort shows robust
    support across sample-level tests.
  - Pure Matplotlib; no AI image-generation tool. Deterministic and archived.
Data and underlying numbers are unchanged from revision_figures.py (v1).
This file is identical to revision_figures.py, the script cited in the manuscript.
"""
import os
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

ROOT = RES
OUT = os.path.join(ROOT, "revision_out", "figures")
os.makedirs(OUT, exist_ok=True)

NAVY = "#1f4e79"
BLUE = "#3b6ea5"
ORANGE = "#d95f02"
INK = "#12263a"
GREY = "#5b6b7c"
PALE = "#eef3f8"

def clean_spines(ax):
    for s in ["top", "right"]:
        ax.spines[s].set_visible(False)

# ---------------------------------------------------------------- Fig. 1
l1 = pd.read_csv(os.path.join(ROOT, "layer1_out", "celltype_summary.csv"))
o2 = pd.read_csv(os.path.join(ROOT, "option2_out", "celltype_summary.csv"))
order = ["Smooth Muscle", "Fibroblast", "Microvasculature", "Uncharacterized",
         "Lymphocyte", "Macrophage", "Endothelial2", "Endothelial1"]
lab = ["Vascular SMC", "Fibroblast", "Microvasculature", "Uncharacterised",
       "Lymphocyte", "Macrophage", "Endothelial 2", "Endothelial 1"]
z1 = [float(l1.loc[l1.cell_type == c, "mean_z"].iloc[0]) for c in order]
z2 = [float(o2.loc[o2.cell_type == c, "mean_z"].iloc[0]) for c in order]

fig, ax = plt.subplots(figsize=(12, 6.2))
x = np.arange(len(order)); w = 0.38
ax.bar(x - w/2, z1, w, color=NAVY, label="Layer 1: 16 curated aortic-disease genes")
ax.bar(x + w/2, z2, w, color=ORANGE, label="Option 2: GWAS-weighted gene set")
ax.axhline(0, color=GREY, lw=1.1)
ax.set_xticks(x); ax.set_xticklabels(lab, rotation=28, ha="right", rotation_mode="anchor", fontsize=11)
ax.set_ylabel("Mean scDRS z-score (descriptive effect size)", fontsize=13)
ax.set_title("A  Genetic susceptibility is enriched in vascular wall cells",
             fontsize=15, weight="bold", color=INK, loc="left", pad=16)
ax.legend(frameon=False, fontsize=11.5, loc="lower left")
ax.set_ylim(-1.95, 1.45)
ax.tick_params(axis="y", labelsize=11)
clean_spines(ax)
plt.tight_layout(); plt.savefig(os.path.join(OUT, "fig1.png"), dpi=180); plt.close()

# ---------------------------------------------------------------- Fig. 2
big = pd.read_csv(os.path.join(ROOT, "layer2_multidataset_out", "all_celltype_stats.csv"))
MAIN = ["GSE213740", "GSE155468", "GSE226492", "GSE254132"]
SPECIAL = "GSE222318"
rename = {"Vascular_SMC": "Vascular SMC", "B_cell": "B cell", "T_cell": "T cell",
          "NK": "NK", "Macrophage": "Macrophage", "Fibroblast": "Fibroblast",
          "Endothelial": "Endothelial", "Pericyte": "Pericyte",
          "Proliferating": "Proliferating"}
ct_order = ["Macrophage", "Vascular SMC", "Fibroblast", "Endothelial", "Pericyte",
            "T cell", "B cell", "NK", "Proliferating"]

def pivot_for(datasets):
    sub = big[big.dataset.isin(datasets)].copy()
    sub["cell_type"] = sub["cell_type"].map(lambda c: rename.get(c, c))
    return sub.pivot(index="cell_type", columns="dataset", values="delta").reindex(
        index=[c for c in ct_order if c in set(sub.cell_type)],
        columns=[d for d in datasets if d in set(sub.dataset)])

pm = pivot_for(MAIN)
ps = pivot_for([SPECIAL])
lim = float(np.nanmax(np.abs(pm.values))) * 1.05
lim2 = float(np.nanmax(np.abs(ps.values))) * 1.05

fig = plt.figure(figsize=(13.5, 8.5))
gs = fig.add_gridspec(1, 2, width_ratios=[4.4, 1.7], wspace=0.40)
ax = fig.add_subplot(gs[0, 0]); ax2 = fig.add_subplot(gs[0, 1])
im = ax.imshow(pm.values, aspect="auto", cmap="RdBu_r", vmin=-lim, vmax=lim)
ax.set_yticks(range(len(pm.index))); ax.set_yticklabels(pm.index, fontsize=11.5)
ax.set_xticks(range(len(pm.columns)))
ax.set_xticklabels(pm.columns, rotation=0, ha="center", fontsize=10.5)
ax.set_title("A  Four fully comparable case–control cohorts\n(16-gene module; shared colour scale)",
             fontsize=12.5, weight="bold", color=INK, loc="left")
for i in range(pm.shape[0]):
    for j in range(pm.shape[1]):
        v = pm.values[i, j]
        if np.isfinite(v):
            ax.text(j, i, "%+.3f" % v, ha="center", va="center", fontsize=9.0,
                    color="white" if abs(v) > lim*0.62 else INK)
cb = plt.colorbar(im, ax=ax, shrink=0.86)
cb.ax.tick_params(labelsize=10)
cb.set_label(label="Mean Δ module score (disease − control)", size=11)
im2 = ax2.imshow(ps.values, aspect="auto", cmap="RdBu_r", vmin=-lim2, vmax=lim2)
ax2.set_yticks(range(len(ps.index))); ax2.set_yticklabels(ps.index, fontsize=10)
ax2.yaxis.tick_right()
ax2.set_xticks([0]); ax2.set_xticklabels(["GSE222318"], rotation=0, ha="center", fontsize=10.5)
ax2.set_title("B  Direction only\n49-gene sparse panel\n(separate scale)",
              fontsize=11.5, weight="bold", color=ORANGE, loc="left")
for i in range(ps.shape[0]):
    v = ps.values[i, 0]
    if np.isfinite(v):
        ax2.text(0, i, "%+.3f" % v, ha="center", va="center", fontsize=9.0,
                 color="white" if abs(v) > lim2*0.62 else INK)
fig.suptitle("Cell-level disease-module differences across aortic cohorts (exploratory)",
             fontsize=15.5, weight="bold", color=INK, x=0.5, y=0.97)
gs.update(left=0.09, right=0.95, top=0.86, bottom=0.10)
plt.savefig(os.path.join(OUT, "fig2.png"), dpi=180, bbox_inches="tight"); plt.close()

# ---------------------------------------------------------------- Fig. 3
fig, ax = plt.subplots(figsize=(12, 5.2))
ax.set_xlim(0, 10); ax.set_ylim(0, 4.6); ax.axis("off")
ax.add_patch(FancyBboxPatch((0.2, 0.8), 3.9, 3.2, boxstyle="round,pad=0.12",
                            fc=PALE, ec=NAVY, lw=1.8))
ax.add_patch(FancyBboxPatch((5.9, 0.8), 3.9, 3.2, boxstyle="round,pad=0.12",
                            fc="#fdf1e7", ec=ORANGE, lw=1.8))
ax.text(2.15, 3.62, "A  HEALTHY AORTA", ha="center", fontsize=13.5, weight="bold", color=NAVY)
ax.text(7.85, 3.62, "B  ESTABLISHED AORTIC DISEASE", ha="center", fontsize=13.5, weight="bold", color=ORANGE)
ax.text(2.15, 2.90, "Genetic susceptibility enriched\nin SMC and fibroblasts", ha="center", fontsize=11.5, color=INK)
ax.text(2.15, 2.00, "6/6 donors; SMC MC P = 0.0030\n(MC uses controls, not donor structure)", ha="center", fontsize=9.5, color=GREY)
ax.text(2.15, 1.15, "WALL-CELL ENRICHMENT", ha="center", fontsize=11, weight="bold", color=NAVY)
ax.text(7.85, 2.90, "Directional macrophage module\nsignal at the cell level (3/4 cohorts)", ha="center", fontsize=11.5, color=INK)
ax.text(7.85, 2.00, "Not robust across sample-level\ntests in any cohort", ha="center", fontsize=10, color=GREY)
ax.text(7.85, 1.15, "MACROPHAGE-ASSOCIATED SIGNAL", ha="center", fontsize=11, weight="bold", color=ORANGE)
ax.annotate("", xy=(5.75, 2.35), xytext=(4.25, 2.35),
            arrowprops=dict(arrowstyle="->", lw=2.2, color=GREY))
ax.text(5.0, 2.70, "association", ha="center", fontsize=11, color=GREY)
ax.text(5.0, 1.95, "not causation", ha="center", fontsize=11, color=GREY)
ax.text(5.0, 0.28, "Two-compartment working hypothesis (testable; hypothesis-generating)",
        ha="center", fontsize=11, style="italic", color=GREY)
plt.tight_layout(); plt.savefig(os.path.join(OUT, "fig3.png"), dpi=180); plt.close()

# ---------------------------------------------------------------- Graphical abstract
fig = plt.figure(figsize=(14, 6.6))
ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, 100); ax.set_ylim(0, 100); ax.axis("off")
ax.text(50, 96, "REPRODUCIBLE WALL-CELL SUSCEPTIBILITY; DONOR-FRAGILE MACROPHAGE SIGNAL",
        ha="center", fontsize=15.5, weight="bold", color=NAVY)
ax.text(50, 91.5, "Inherited wall-cell susceptibility replicates; the macrophage signal is exploratory",
        ha="center", va="center", fontsize=11, color=GREY)

boxes = [(3, 45, 30, 40, NAVY, PALE), (35, 45, 30, 40, BLUE, "#f0f5fb"),
         (67, 45, 30, 40, ORANGE, "#fdf1e7")]
for bx, by, bw, bh, ec, fc in boxes:
    ax.add_patch(FancyBboxPatch((bx, by), bw, bh, boxstyle="round,pad=0.6",
                                fc=fc, ec=ec, lw=2.0))

def line(x, y, t, size=9.5, color=INK, weight="normal"):
    ax.text(x, y, t, ha="center", va="center", fontsize=size, color=color, weight=weight)

def button(x, y, t, fc, size=10):
    ax.text(x, y, t, ha="center", va="center", fontsize=size, weight="bold", color="white",
            linespacing=1.35, bbox=dict(boxstyle="round,pad=0.45", fc=fc, ec=fc))

line(18, 81, "LAYER 1", 13, NAVY, "bold")
line(18, 77, "Healthy human aorta", 10.5)
line(18, 73.4, "57,999 cells · 6 donors", 9.5, GREY)
line(18, 70.2, "16 curated aortic-disease genes", 9.5, GREY)
line(18, 66.4, "SMC z = +1.08 · Fibroblast z = +0.59")
line(18, 63.2, "Macrophage z = −1.10")
button(18, 52, "GENETIC RISK ENRICHED\nIN WALL CELLS", NAVY, 10)

line(50, 81, "OPTION 2", 13, BLUE, "bold")
line(50, 77, "GWAS → gene → scDRS", 10.5)
line(50, 73.4, "Same 57,999 healthy-aorta cells", 9.5, GREY)
line(50, 70.2, "GWAS-weighted gene set", 9.5, GREY)
line(50, 66.4, "SMC +0.39 · Fibroblast +0.32")
line(50, 63.2, "r = 0.78 (95% CI 0.29–0.96)")
button(50, 52, "DIRECTIONAL, NON-INDEPENDENT\nSUPPORT", BLUE, 9.5)

line(82, 81, "LAYER 2", 13, ORANGE, "bold")
line(82, 77, "Established aortic disease", 10.5)
line(82, 73.4, "6 GEO cohorts · ~293,000 cells", 9.5, GREY)
line(82, 70.2, "39 samples + one 124,901-cell cohort", 9.5, GREY)
line(82, 66.4, "Cell level: macrophage ↑ in 3/4 cohorts")
line(82, 63.2, "Mixed model nominal in 1/4;", 9.0, GREY)
line(82, 60.2, "Welch/CI/permutation NS in all 4", 9.0, GREY)
button(82, 52, "EXPLORATORY\nMACROPHAGE SIGNAL", ORANGE, 10)

ax.add_patch(FancyBboxPatch((3, 12), 45, 25, boxstyle="round,pad=0.5", fc=NAVY, ec=NAVY))
ax.add_patch(FancyBboxPatch((52, 12), 45, 25, boxstyle="round,pad=0.5", fc=ORANGE, ec=ORANGE))
ax.text(25.5, 30.5, "WALL-CELL ENRICHMENT", ha="center", va="center", fontsize=12, weight="bold", color="white")
ax.text(25.5, 25.2, "Healthy aortic wall: SMC + fibroblasts", ha="center", va="center", fontsize=10, color="white")
ax.text(25.5, 22.0, "6/6 donors; SMC MC P = 0.0030 (not donor-aware)", ha="center", va="center", fontsize=9.5, color="white")
ax.text(25.5, 17.0, "negative control showed Welch miscalibration · correlative", ha="center", va="center", fontsize=9.0, color="#dce9f6", style="italic")
ax.text(74.5, 30.5, "MACROPHAGE-ASSOCIATED SIGNAL", ha="center", va="center", fontsize=12, weight="bold", color="white")
ax.text(74.5, 25.2, "Established disease: cell-level direction in 3/4", ha="center", va="center", fontsize=10, color="white")
ax.text(74.5, 22.0, "Not robust across sample-level tests in any cohort", ha="center", va="center", fontsize=9.5, color="white")
ax.text(74.5, 17.0, "hypothesis-generating", ha="center", va="center", fontsize=9.5, color="#fde3cf", style="italic")
ax.text(50, 6.5, "Curated genes · GWAS summary statistics · public GEO cohorts · 8 pre-specified robustness / sensitivity analyses",
        ha="center", va="center", fontsize=9, color=GREY)
ax.text(50, 2.8, "scDRS = single-cell disease-relevance scoring; SMC = smooth muscle cell; GEO = Gene Expression Omnibus",
        ha="center", fontsize=8.5, color=GREY)
plt.savefig(os.path.join(OUT, "graphical_abstract.png"), dpi=180, bbox_inches="tight"); plt.close()

print("figures written to", OUT)
for f in ["fig1.png", "fig2.png", "fig3.png", "graphical_abstract.png"]:
    print(" ", f, os.path.getsize(os.path.join(OUT, f)), "bytes")
