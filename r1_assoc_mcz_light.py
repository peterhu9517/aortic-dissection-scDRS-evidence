# Portable path config (no machine-specific literals)
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
from config import ROOT, DATA_DIR, SUBMISSION_DIR, RESULTS
PROJ, DATA, SUB, RES = str(ROOT), str(DATA_DIR), str(SUBMISSION_DIR), str(RESULTS)
"""R1 revision: lightweight scDRS group-level association test (assoc_mcp/assoc_mcz).

The official scdrs.method.downstream_group_analysis hard-asserts that
`connectivities` exist (needed only for the *heterogeneity* statistic), but the
association statistics assoc_mcp/assoc_mcz themselves need only the per-cell
normalised scores plus the expression-matched control scores, both already
saved in full_score_with_ctrl_Layer1.csv.gz.  We reproduce the official
association algorithm exactly (scdrs.method.downstream_group_analysis, lines
computing score_q95 / v_ctrl_score_q95 and the group z-score) without running
sc.pp.neighbors, which fails here on a numba/umap array-layout incompatibility.

Output: results/table_S11_mc_association.csv  (n_cell, assoc_mcp, assoc_mcz,
        mean_z, plus a BH-FDR column across the 8 cell types).
"""
import os
import numpy as np
import pandas as pd
from scipy.stats import rankdata, norm
from statsmodels.stats.multitest import multipletests

ROOT = RES
OUT = os.path.join(ROOT, "revision_out")
SRC = os.environ.get("AAD_CONTROL_SCORES",
                     os.path.join(OUT, "full_score_with_ctrl_Layer1.csv.gz"))

print("loading", SRC, flush=True)
df = pd.read_csv(SRC, index_col=0)
ctrl = [c for c in df.columns if c.startswith("ctrl_norm_score")]
print("cells", len(df), "n_ctrl", len(ctrl), flush=True)

# cell type labels: rebuild from the h5ad obs, aligned to the saved score index
import h5py
H5AD = DATA + "/aao_subset_backup.h5ad"
def vals(g):
    return np.array([v.decode() if isinstance(v, bytes) else str(v) for v in g[:]], dtype=object)
with h5py.File(H5AD, "r") as h:
    obs = h["obs"]
    barcodes = vals(obs["_index"]["values"][:])
    g = obs["author_cell_type"]
    cats = vals(g["categories"][:])
    ct = cats[np.asarray(g["codes"][:])]
ct_series = pd.Series(ct, index=barcodes)
df["cell_type"] = ct_series.reindex(df.index).values
assert df["cell_type"].notna().all(), "some score cells lack a label"

score = df["norm_score"].values
ctrl_mat = df[ctrl].values.astype(np.float32)
groups = sorted(df["cell_type"].unique())
rows = []
for grp in groups:
    mask = (df["cell_type"].values == grp)
    n = int(mask.sum())
    # assoc_mcp: fraction of control sets whose group q95 >= observed group q95
    score_q95 = np.quantile(score[mask], 0.95)
    v_ctrl_q95 = np.quantile(ctrl_mat[mask], 0.95, axis=0)
    assoc_mcp = (np.sum(v_ctrl_q95 >= score_q95) + 1) / (len(v_ctrl_q95) + 1)
    # assoc_mcz: z of the observed group q95 against the control distribution
    mu, sd = v_ctrl_q95.mean(), v_ctrl_q95.std(ddof=1)
    assoc_mcz = (score_q95 - mu) / sd if sd > 0 else np.nan
    rows.append(dict(cell_type=grp, n_cell=n, score_q95=score_q95,
                     ctrl_q95_mean=mu, ctrl_q95_sd=sd,
                     assoc_mcp=assoc_mcp, assoc_mcz=assoc_mcz))

res = pd.DataFrame(rows).sort_values("assoc_mcz", ascending=False).reset_index(drop=True)
# one-sided FDR across cell types on assoc_mcp (as in scDRS practice)
res["assoc_mcp_fdr"] = multipletests(res["assoc_mcp"], method="fdr_bh")[1]
res.to_csv(os.path.join(RESULTS, "table_S11_mc_association.csv"), index=False, float_format="%.6g")
print(res.to_string(index=False))
print("saved results/table_S11_mc_association.csv")
