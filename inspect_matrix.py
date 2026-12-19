# Portable path config (no machine-specific literals)
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
from config import ROOT, DATA_DIR, SUBMISSION_DIR, RESULTS
PROJ, DATA, SUB, RES = str(ROOT), str(DATA_DIR), str(SUBMISSION_DIR), str(RESULTS)
import gzip, os

MATRIX = {
    "GSE155468": DATA + "/GSE155468_series_matrix.txt.gz",
    "GSE224559_human": DATA + "/GSE224559-GPL24676_series_matrix.txt.gz",
    "GSE224559_mouse": DATA + "/GSE224559-GPL24247_series_matrix.txt.gz",
    "GSE226492": DATA + "/GSE226492_series_matrix.txt.gz",
    "GSE254132": DATA + "/GSE254132_series_matrix.txt.gz",
}

def parse_matrix(path):
    attrs = {}
    samples = []
    with gzip.open(path, 'rt') as f:
        for line in f:
            line = line.rstrip('\n')
            if line.startswith('!series_matrix_table_begin'):
                continue
            if line.startswith('!series_matrix_table_end'):
                break
            if line.startswith('!'):
                parts = line.split('\t')
                attr = parts[0]
                vals = parts[1:]
                if attr == '!Sample_geo_accession':
                    samples = vals
                attrs[attr] = vals
    out = {}
    for i, gsm in enumerate(samples):
        d = {a: (vals[i] if i < len(vals) else '') for a, vals in attrs.items()}
        out[gsm] = d
    return out

for ds, path in MATRIX.items():
    if not os.path.exists(path):
        print(f"\n##### {ds}: FILE MISSING #####")
        continue
    print(f"\n##### {ds}  ({os.path.getsize(path)} bytes) #####")
    m = parse_matrix(path)
    print(f"  n_samples = {len(m)}")
    for gsm, d in m.items():
        title = d.get('!Sample_title', '')
        chara = d.get('!Sample_characteristics_ch1', '')
        src = d.get('!Sample_source_name_ch1', '')
        print(f"  {gsm}\n    title     : {title}\n    chara     : {chara}\n    source    : {src}")
