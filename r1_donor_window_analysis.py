"""Compute Tables S8 (donor-level consistency) and S10 (TOP_N gene-set sensitivity).

Run from anywhere:
    python pipeline/r1_donor_window_analysis.py

Inputs (configured in ../config.py):
  results/layer1_out/full_score.csv       scDRS curated-layer per-cell z-scores
  DATA_DIR/aao_subset_backup.h5ad         CELLxGENE atlas with donor_id / cell_type / var symbols
  results/option2_out/gene_scores.csv     GWAS-weighted gene scores (Ensembl IDs, adj_score)

Outputs:
  results/table_S8_donor_consistency.csv
  results/table_S10_topn_sensitivity.csv

All statistics are computed from the input files; no numbers are hard-coded.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import DATA_DIR, RESULTS

import h5py
import numpy as np
import pandas as pd
from scipy.stats import binomtest

ATLAS = DATA_DIR / "aao_subset_backup.h5ad"
SCORE = RESULTS / "layer1_out" / "full_score.csv"
GSCORES = RESULTS / "option2_out" / "gene_scores.csv"
OUT = RESULTS
PANEL = ["ENO1", "MIF", "COL6A3", "LRP1", "TP53", "LOXL1", "JAG1", "MRC2",
         "ALOX5", "LTBP4", "COMP", "ACAN", "FBN1", "ACTA2", "MYH11", "ELN"]
TOP_N = [250, 500, 1000, 2000, 5000, 10000]


def h5_read(h, group, key):
    """Read a string array or categorical column from an AnnData h5ad file."""
    o = h[group][key]
    if isinstance(o, h5py.Group):
        if "categories" in o:
            cats = [x.decode() if isinstance(x, bytes) else str(x) for x in o["categories"][:]]
            codes = np.asarray(o["codes"][:])
            return np.array([cats[c] if 0 <= c < len(cats) else None for c in codes], dtype=object)
        vals = [x.decode() if isinstance(x, bytes) else str(x) for x in o["values"][:]]
        mask = np.asarray(o["mask"][:]) if "mask" in o else np.zeros(len(vals), dtype=bool)
        return np.array([v if not m else None for v, m in zip(vals, mask)], dtype=object)
    return np.array([x.decode() if isinstance(x, bytes) else str(x) for x in o[:]], dtype=object)


def donor_table():
    scores = pd.read_csv(SCORE)
    scores = scores.rename(columns={scores.columns[0]: "cell_id"})
    with h5py.File(ATLAS, "r") as h:
        obs = pd.DataFrame({
            "cell_id": h5_read(h, "obs", "_index"),
            "donor_id": h5_read(h, "obs", "donor_id"),
            "cell_type": h5_read(h, "obs", "cell_type"),
        })
    df = scores.merge(obs, on="cell_id", how="inner")
    assert len(df) == len(scores), "score/atlas barcode mismatch"
    mean_z = df.groupby(["donor_id", "cell_type"])["zscore"].mean().unstack()
    donors = sorted(mean_z.index)
    ct = mean_z.columns.tolist()
    rows = []
    for d in donors:
        row = mean_z.loc[d]
        smc, fib, mac = row["blood vessel smooth muscle cell"], row["fibroblast"], row["macrophage"]
        others = [c for c in ct if c != "blood vessel smooth muscle cell"]
        # fibroblasts are the second wall-cell type; compare against non-wall cell types
        others_f = [c for c in ct if c not in ("fibroblast", "blood vessel smooth muscle cell")]
        rows.append({
            "Donor": d,
            "n cells": int((df["donor_id"] == d).sum()),
            "SMC z": round(float(smc), 3),
            "Fibroblast z": round(float(fib), 3),
            "Macrophage z": round(float(mac), 3),
            "SMC > others": "yes" if smc > row[others].max() else "no",
            "Fibro > others": "yes" if fib > row[others_f].max() else "no",
        })
    smc_all = mean_z["blood vessel smooth muscle cell"].values
    fib_all = mean_z["fibroblast"].values
    mac_all = mean_z["macrophage"].values
    n_smc = sum(r["SMC > others"] == "yes" for r in rows)
    n_fib = sum(r["Fibro > others"] == "yes" for r in rows)
    p_smc = binomtest(n_smc, len(donors), 0.5, alternative="two-sided").pvalue
    p_fib = binomtest(n_fib, len(donors), 0.5, alternative="two-sided").pvalue
    rows.append({
        "Donor": "mean +/- SD",
        "n cells": "-",
        "SMC z": "%.3f +/- %.3f" % (smc_all.mean(), smc_all.std(ddof=1)),
        "Fibroblast z": "%.3f +/- %.3f" % (fib_all.mean(), fib_all.std(ddof=1)),
        "Macrophage z": "%.3f +/- %.3f" % (mac_all.mean(), mac_all.std(ddof=1)),
        "SMC > others": "%d/%d" % (n_smc, len(donors)),
        "Fibro > others": "%d/%d" % (n_fib, len(donors)),
    })
    out = pd.DataFrame(rows)
    out.to_csv(OUT / "table_S8_donor_consistency.csv", index=False)
    print(out.to_string(index=False))


def topn_table():
    gs = pd.read_csv(GSCORES).sort_values("adj_score", ascending=False)
    with h5py.File(ATLAS, "r") as h:
        ens = h5_read(h, "var", "_index")
        sym = h5_read(h, "var", "feature_name")
    symmap = dict(zip(ens, sym))
    gs["symbol"] = gs["gene"].map(symmap)
    labels = {250: "250", 500: "500", 1000: "1,000 (original)",
              2000: "2,000", 5000: "5,000", 10000: "10,000"}
    hdr = {"TOP_N": "TOP_N"}
    vals = {"TOP_N": "Curated genes in GWAS set"}
    for n in TOP_N:
        top = set(gs.head(n)["symbol"].dropna())
        ov = sorted(top & set(PANEL))
        hdr[labels[n]] = labels[n]
        vals[labels[n]] = "%d/16" % len(ov)
    out = pd.DataFrame([hdr, vals])
    out.to_csv(OUT / "table_S10_topn_sensitivity.csv", index=False, header=False)
    print(out.to_string(index=False, header=False))


if __name__ == "__main__":
    donor_table()
    topn_table()
