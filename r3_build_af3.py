"""Regenerate Additional file 3 (22 vector supplementary figures + figure legends).

Outputs true vector PDF pages (no 150-dpi rasterisation, no small in-figure caveats),
with continuous supplementary figure numbering S1-S22 (Additional file 6 uses S23-S28).

Run:
    python pipeline/r3_build_af3.py

Inputs:
    AAD_L2_DIR / <dataset>_processed.h5ad  (or RESULTS/layer2_multidataset_out/)
    AAD_L2_DIR / <dataset>_celltype_stats.csv
The processed h5ad objects are produced by run_layer2_multidataset.py from the
public GEO matrices listed in the manuscript.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import RESULTS, SUBMISSION_DIR

import h5py
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages

L2 = os.environ.get("AAD_L2_DIR", str(RESULTS / "layer2_multidataset_out"))
OUT = SUBMISSION_DIR / "Additional_file_3.pdf"
DATASETS = ["GSE213740", "GSE155468", "GSE224559", "GSE226492", "GSE254132", "GSE222318"]
PLOT_KINDS = ["composition", "UMAP: cell type", "UMAP: condition", "UMAP: module score"]
BLUE, RED = "#4C78A8", "#E45756"
plt.rcParams.update({"font.size": 10, "axes.titlesize": 13, "axes.labelsize": 10.5,
                     "xtick.labelsize": 9, "ytick.labelsize": 9, "figure.dpi": 300})


def h5_read(h, grp, key):
    o = h[grp][key]
    if isinstance(o, h5py.Group):
        if "categories" in o:
            cats = [x.decode() if isinstance(x, bytes) else str(x) for x in o["categories"][:]]
            return np.array([cats[c] if 0 <= c < len(cats) else None for c in o["codes"][:]], dtype=object)
        vals = [x.decode() if isinstance(x, bytes) else str(x) for x in o["values"][:]]
        mask = np.asarray(o["mask"][:]) if "mask" in o else np.zeros(len(vals), bool)
        return np.array([v if not m else None for v, m in zip(vals, mask)], dtype=object)
    return np.array([x.decode() if isinstance(x, bytes) else str(x) for x in o[:]], dtype=object)


def header(fig, num, ds, kind):
    fig.text(0.02, 0.965, "Figure S%02d  |  %s  |  %s" % (num, ds, kind),
             ha="left", va="top", fontsize=11, fontweight="bold", color="#222222")


def main():
    legends = []
    with PdfPages(OUT) as pdf:
        fig_num = 0
        for ds in DATASETS:
            csvp = os.path.join(L2, ds + "_celltype_stats.csv")
            stats = pd.read_csv(csvp)
            h5p = os.path.join(L2, ds + "_processed.h5ad")
            obs, umap = None, None
            if os.path.exists(h5p):
                with h5py.File(h5p, "r") as h:
                    obs = pd.DataFrame({k: h5_read(h, "obs", k)
                                        for k in ("cell_type", "condition", "disease_module")})
                    umap = np.asarray(h["obsm"]["X_umap"][:])
            # 1. composition — always use the archived per-cell-type counts;
            # a module-score delta must never be substituted for composition.
            fig_num += 1
            comp = pd.DataFrame({
                "Control": pd.to_numeric(stats["n_Control"], errors="coerce").fillna(0).values,
                "Disease": pd.to_numeric(stats["n_Disease"], errors="coerce").fillna(0).values,
            }, index=stats["cell_type"].values)
            comp = comp.loc[comp.sum(axis=1) > 0]
            comp = comp.div(comp.sum(axis=0).replace(0, np.nan), axis=1).fillna(0) * 100
            ax = comp[["Control", "Disease"]].plot(
                kind="bar", stacked=False, figsize=(8.0, 5.2),
                color=[BLUE, RED], rot=45)
            ax.set_ylabel("% of cells per condition")
            ax.set_xlabel("cell type")
            ax.legend(title="condition")
            ax.set_title("%s: composition" % ds, pad=18)
            fig = ax.get_figure()
            header(fig, fig_num, ds, "composition")
            fig.tight_layout(rect=[0, 0, 1, 0.94])
            pdf.savefig(fig); plt.close(fig)
            legend = ("Figure S%02d. %s: cell-type composition by condition (%% of cells per condition), "
                      "calculated from the archived per-cell-type Disease/Control counts; cell types were "
                      "assigned by canonical vascular markers." % (fig_num, ds))
            if ds == "GSE222318":
                legend += (" GSE222318 labels follow the source study's Group1 annotation and are a "
                           "cell-level summary, not per-sample replication.")
            legends.append(legend)
            if obs is None:
                continue
            # 2. UMAP cell type
            fig_num += 1
            fig, ax = plt.subplots(figsize=(8.0, 5.2))
            cats = sorted(set(obs["cell_type"]))
            cmap = plt.get_cmap("tab20", len(cats))
            for i, ct in enumerate(cats):
                m = (obs["cell_type"] == ct)
                ax.scatter(umap[m, 0], umap[m, 1], s=2.5, c=[cmap(i)], label=ct, linewidths=0)
            ax.legend(loc="center left", bbox_to_anchor=(1.01, 0.5), fontsize=8, frameon=False)
            ax.set_xlabel("UMAP 1"); ax.set_ylabel("UMAP 2")
            ax.set_title("%s: cell types" % ds, pad=18)
            ax.set_xticks([]); ax.set_yticks([])
            header(fig, fig_num, ds, "UMAP: cell type")
            fig.tight_layout(rect=[0, 0, 0.86, 0.94])
            pdf.savefig(fig); plt.close(fig)
            legends.append("Figure S%02d. %s: UMAP coloured by canonical-marker cell-type annotation."
                           % (fig_num, ds))
            # 3. UMAP condition
            fig_num += 1
            fig, ax = plt.subplots(figsize=(8.0, 5.2))
            for cond, col in [("Control", BLUE), ("Disease", RED)]:
                m = (obs["condition"] == cond)
                if m.any():
                    ax.scatter(umap[m, 0], umap[m, 1], s=2.5, c=col, label=cond, linewidths=0)
            ax.legend(loc="best", fontsize=9, frameon=True)
            ax.set_xlabel("UMAP 1"); ax.set_ylabel("UMAP 2")
            ax.set_title("%s: condition" % ds, pad=18)
            ax.set_xticks([]); ax.set_yticks([])
            header(fig, fig_num, ds, "UMAP: condition")
            fig.tight_layout(rect=[0, 0, 1, 0.94])
            pdf.savefig(fig); plt.close(fig)
            legends.append("Figure S%02d. %s: UMAP coloured by disease/control condition." % (fig_num, ds))
            # 4. UMAP module score
            fig_num += 1
            fig, ax = plt.subplots(figsize=(8.0, 5.2))
            v = obs["disease_module"].astype(float).values
            sc = ax.scatter(umap[:, 0], umap[:, 1], s=2.5, c=v, cmap="RdBu_r",
                            vmin=-0.4, vmax=0.4, linewidths=0)
            cb = fig.colorbar(sc, ax=ax, shrink=0.8)
            cb.set_label("16-gene disease-module score")
            ax.set_xlabel("UMAP 1"); ax.set_ylabel("UMAP 2")
            ax.set_title("%s: disease module" % ds, pad=18)
            ax.set_xticks([]); ax.set_yticks([])
            header(fig, fig_num, ds, "UMAP: module score")
            fig.tight_layout(rect=[0, 0, 1, 0.94])
            pdf.savefig(fig); plt.close(fig)
            legends.append("Figure S%02d. %s: UMAP coloured by the 16-gene aortic-disease module score "
                           "(fixed colour scale -0.4 to +0.4 across cohorts)." % (fig_num, ds))
        # 21. GSE222318 composition ; 22. GSE222318 module-score delta
        st = pd.read_csv(os.path.join(L2, "GSE222318_celltype_stats.csv"))
        fig_num += 1
        d = st.dropna(subset=["delta"]).sort_values("delta")
        fig, ax = plt.subplots(figsize=(8.0, 5.2))
        ax.barh(d["cell_type"], d["delta"], color=[RED if x > 0 else BLUE for x in d["delta"]])
        ax.axvline(0, color="k", lw=0.8)
        ax.set_xlabel("delta (Disease - Control) disease-module score")
        ax.set_title("GSE222318: cell-type disease-module delta", pad=18)
        header(fig, fig_num, "GSE222318", "module-score delta")
        fig.tight_layout(rect=[0, 0, 1, 0.94])
        pdf.savefig(fig); plt.close(fig)
        legends.append("Figure S%02d. GSE222318: cell-type disease-minus-control delta of the curated "
                       "49-gene sparse panel; delta magnitudes are NOT comparable to the other cohorts. "
                       "Interpreted by direction only; cell-level P values are exploratory and are not used "
                       "for inference (this caveat is given here as the formal figure legend rather than as "
                       "small in-figure text)." % fig_num)
        # formal legend page
        fig = plt.figure(figsize=(8.27, 11.69))
        fig.text(0.06, 0.95, "Additional file 3 — Figure legends (Figures S1–S%02d)" % fig_num,
                 fontsize=14, fontweight="bold")
        fig.text(0.06, 0.922, "Supplementary figures are numbered continuously across Additional file 3 "
                 "(S1–S%02d) and Additional file 6 (S23–S28).\n" % fig_num +
                 "All panels are vector graphics generated deterministically with Matplotlib from the "
                 "processed cohort objects.",
                 fontsize=8.6, color="#444444", va="top", linespacing=1.3)
        y = 0.870
        for entry in legends:
            words, line = entry.split(), ""
            out_lines = []
            for w in words:
                if len(line) + len(w) + 1 > 100:
                    out_lines.append(line); line = w
                else:
                    line = (line + " " + w).strip()
            out_lines.append(line)
            fig.text(0.06, y, "\n".join(out_lines), fontsize=7.6, va="top", linespacing=1.18)
            y -= 0.013 + 0.0105 * len(out_lines)
        pdf.savefig(fig); plt.close(fig)
    print("WROTE", OUT, "pages", fig_num + 1, "size", os.path.getsize(OUT))


if __name__ == "__main__":
    main()
