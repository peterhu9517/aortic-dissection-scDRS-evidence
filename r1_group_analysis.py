# Portable path config (no machine-specific literals)
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
from config import ROOT, DATA_DIR, SUBMISSION_DIR, RESULTS
PROJ, DATA, SUB, RES = str(ROOT), str(DATA_DIR), str(SUBMISSION_DIR), str(RESULTS)
"""R1 revision: native scDRS group-level Monte Carlo association test.

Reproduces `scdrs perform-downstream --group-analysis` (assoc_mcp / assoc_mcz)
for the two gene sets used in the manuscript, using the archived healthy-aorta
atlas and the original gene sets. Added for the BMC Medical Genomics R1 revision
in response to the Editor (comment 3) and Reviewer 1 (major point 3).

Outputs: scdrs_pipeline/revision_out/group_analysis_<layer>_*.csv
"""
import os
import h5py
import numpy as np
import pandas as pd
import scipy.sparse as sp
import anndata as ad
import scanpy as sc
import scdrs
from scdrs.method import score_cell, downstream_group_analysis

ROOT = RES
H5AD = DATA + "/aao_subset_backup.h5ad"
OUT = os.path.join(ROOT, "revision_out")
os.makedirs(OUT, exist_ok=True)

print("reading atlas with h5py (anndata 0.11 cannot read newer /uns encodings) ...", flush=True)

def _vals(h, g):
    x = g[:]
    return np.array([v.decode() if isinstance(v, bytes) else str(v) for v in x], dtype=object)

def _cat(obs, name):
    g = obs[name]
    c = _vals(h=None, g=g["categories"][:]) if False else np.array(
        [v.decode() if isinstance(v, bytes) else str(v) for v in g["categories"][:]], dtype=object)
    return c[np.asarray(g["codes"][:])]

with h5py.File(H5AD, "r") as h:
    var_names = _vals(None, h["var"]["_index"]["values"][:])
    data = h["X"]["data"][:]
    indices = h["X"]["indices"][:]
    indptr = h["X"]["indptr"][:]
    n_obs = len(h["obs"]["_index"]["values"])
    if len(indptr) == n_obs + 1:
        X = sp.csr_matrix((data, indices, indptr), shape=(n_obs, len(var_names)))
    else:
        X = sp.csc_matrix((data, indices, indptr), shape=(n_obs, len(var_names))).tocsr()
    barcodes = _vals(None, h["obs"]["_index"]["values"][:])
    obs = pd.DataFrame({"author_cell_type": _cat(h["obs"], "author_cell_type"),
                        "donor_id": _cat(h["obs"], "donor_id")}, index=barcodes)
adata = ad.AnnData(X=X, obs=obs, var=pd.DataFrame(index=var_names))
scdrs.pp.preprocess(adata)
print("atlas", adata.shape, flush=True)

# Layer 1: 16 curated aortic-disease genes (uniform weights)
gs1 = [l.strip() for l in open(os.path.join(ROOT, "aad_geneset.txt"), encoding="utf-8") if l.strip()]

# Option 2: 1,000 GWAS-derived genes with 1-3 linear weights
line = open(os.path.join(ROOT, "option2_out/AAD.gs"), encoding="utf-8").read().split("\n")[1]
items = [x.split(":") for x in line.split(",")]
items[0][0] = items[0][0].split("\t")[-1]
gs2 = [x[0] for x in items]
w2 = np.array([float(x[1]) for x in items])

for name, genes, weights, n_ctrl in [("Layer1", gs1, None, 1000), ("Option2", gs2, w2, 500)]:
    print("=== %s: %d genes, n_ctrl=%d ===" % (name, len(genes), n_ctrl), flush=True)
    df = score_cell(adata, genes, gene_weight=weights, n_ctrl=n_ctrl,
                    return_ctrl_norm_score=True, verbose=True)
    print("score_cell columns", list(df.columns)[:10], "...", len(df.columns), flush=True)
    df.to_csv(os.path.join(OUT, "full_score_with_ctrl_%s.csv.gz" % name), compression="gzip")
    try:
        res = downstream_group_analysis(adata, df, ["author_cell_type"])
        for key, tbl in res.items():
            p = os.path.join(OUT, "group_analysis_%s_%s.csv" % (name, key))
            tbl.to_csv(p)
            print("--- %s / %s ---" % (name, key), flush=True)
            print(tbl.to_string(), flush=True)
    except Exception as e:
        print("group_analysis failed:", type(e).__name__, str(e)[:500], flush=True)
        print("retrying with neighbours", flush=True)
        sc.tl.pca(adata, n_comps=20)
        sc.pp.neighbors(adata, n_neighbors=15, n_pcs=20)
        res = downstream_group_analysis(adata, df, ["author_cell_type"])
        for key, tbl in res.items():
            tbl.to_csv(os.path.join(OUT, "group_analysis_%s_%s.csv" % (name, key)))
            print("--- %s / %s ---" % (name, key), flush=True)
            print(tbl.to_string(), flush=True)
print("ALL DONE", flush=True)
