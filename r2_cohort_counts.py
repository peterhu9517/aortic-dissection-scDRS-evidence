# Portable path config (no machine-specific literals)
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
from config import ROOT, DATA_DIR, SUBMISSION_DIR, RESULTS
PROJ, DATA, SUB, RES = str(ROOT), str(DATA_DIR), str(SUBMISSION_DIR), str(RESULTS)
# -*- coding: utf-8 -*-
"""Reconstruct per-sample and per-cell-type counts from processed objects (run with `python`)."""
import os, sys, io, csv, glob, json, h5py
import numpy as np
import pandas as pd
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

ROOT = RES
BASE = SUB
OUT = os.path.join(ROOT, "_r2_cohort_counts.json")

map_rows = list(csv.DictReader(open(os.path.join(ROOT, "layer2_multidataset_out", "authoritative_sample_map.csv"), encoding="utf-8-sig")))
by_ds = {}
for r in map_rows:
    key = "GSE224559" if r["dataset"] == "GSE224559_human" else r["dataset"]
    by_ds.setdefault(key, []).append(r)


def dec(g):
    cats = [x.decode() if isinstance(x, bytes) else str(x) for x in g["categories"][:]]
    codes = g["codes"][:]
    return np.array([cats[c] if c >= 0 else None for c in codes])


s12 = []
for f in sorted(glob.glob(os.path.join(ROOT, "layer2_multidataset_out", "*_processed.h5ad"))):
    ds = os.path.basename(f).split("_")[0]
    with h5py.File(f, "r") as h:
        s = dec(h["obs"]["sample"])
        cond = dec(h["obs"]["condition"])
        ct = dec(h["obs"]["cell_type"])
    df = pd.DataFrame({"sample": s, "condition": cond, "cell_type": ct})
    df["idx"] = df["sample"].astype(int)
    meta = by_ds[ds]
    assert df["idx"].max() < len(meta), (ds, df["idx"].max(), len(meta))
    for idx, grp in df.groupby("idx"):
        m = meta[int(idx)]
        assert m["authoritative_condition"] == grp["condition"].iloc[0], (ds, idx)
        mac = int((grp["cell_type"] == "Macrophage").sum())
        s12.append([ds, m["gsm"], m["inferred_condition"], m["authoritative_condition"],
                    str(len(grp)), str(mac)])
s12.append(["GSE222318", "not in 39-sample GEO map", "source-study Group1 labels",
            "not mapped per sample", "124,901 (83,630 disease / 41,271 control)",
            "not separable by sample"])

af1 = list(csv.DictReader(open(os.path.join(BASE, "Additional_file_1.csv"), encoding="utf-8-sig")))
s13 = [[r["dataset"], r["cell_type"], r["n_Disease"], r["n_Control"],
        str(int(r["n_Disease"]) + int(r["n_Control"]))] for r in af1]

with open(OUT, "w", encoding="utf-8") as fh:
    json.dump({"s12": s12, "s13": s13}, fh, ensure_ascii=False, indent=1)

s12_path = os.path.join(ROOT, "table_S12_per_sample_counts.csv")
with open(s12_path, "w", encoding="utf-8-sig", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(["Dataset", "GSM", "Inferred condition", "Official condition",
                "Total cells", "Macrophage cells"])
    w.writerows(s12)

s13_path = os.path.join(ROOT, "table_S13_per_celltype_counts.csv")
with open(s13_path, "w", encoding="utf-8-sig", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(["Dataset", "Cell type", "Disease cells", "Control cells", "Total cells"])
    w.writerows(s13)

print("wrote", OUT, "S12", len(s12), "rows; S13", len(s13), "rows")
print("wrote", s12_path, s13_path)
