# Portable path config (no machine-specific literals)
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
from config import ROOT, DATA_DIR, SUBMISSION_DIR, RESULTS
PROJ, DATA, SUB, RES = str(ROOT), str(DATA_DIR), str(SUBMISSION_DIR), str(RESULTS)
import gzip, os, glob
import pandas as pd

OUT = RES + "/layer2_multidataset_out"

MX = {
    "GSE155468": DATA + "/GSE155468_series_matrix.txt.gz",
    "GSE213740": DATA + "/GSE213740_series_matrix.txt.gz",
    "GSE224559_human": DATA + "/GSE224559-GPL24676_series_matrix.txt.gz",
    "GSE226492": DATA + "/GSE226492_series_matrix.txt.gz",
    "GSE254132": DATA + "/GSE254132_series_matrix.txt.gz",
}

def parse_matrix(path):
    attrs, samples = {}, []
    with gzip.open(path, 'rt') as f:
        for line in f:
            line = line.rstrip('\n')
            if line.startswith('!series_matrix_table_begin'): continue
            if line.startswith('!series_matrix_table_end'): break
            if line.startswith('!'):
                parts = line.split('\t')
                if parts[0] == '!Sample_geo_accession': samples = parts[1:]
                else: attrs[parts[0]] = parts[1:]
    out = {}
    for i, gsm in enumerate(samples):
        gsm = gsm.strip().strip('"')
        out[gsm] = {a: (v[i].strip().strip('"') if i < len(v) else '') for a, v in attrs.items()}
    return out

# ---- 官方(authoritative)分组规则, 全部依据 GEO matrix 的 !Sample_title ----
def auth_condition(ds, gsm, d):
    title = d.get('!Sample_title', '').strip().strip('"')
    if ds == "GSE155468":
        return ("Control", "Control") if title.lower().startswith("control") else ("Disease", "ATAA")
    if ds == "GSE213740":
        return ("Control", "Control") if "normal" in title.lower() or "donor" in title.lower() else ("Disease", "ATAAD")
    if ds == "GSE224559_human":
        return ("Disease", "AD")  # 3 个人夹层样本, 无对照
    if ds == "GSE226492":
        return ("Control", "Control") if "nondiseased" in title.lower() else ("Disease", "disease")
    if ds == "GSE254132":
        return ("Control", "Normal_aorta") if title.upper().startswith("NA") else ("Disease", "ATAD")
    return ("?", "")

# ---- 管线当初的推断逻辑 (与 cond_subtype 完全一致) ----
def cond_subtype(name, dataset):
    n = name.upper()
    if dataset == "GSE213740":
        return ("Control","Control") if "NORMAL" in n else ("Disease","ATAAD")
    if dataset == "GSE155468":
        return ("Control","Control") if "CON" in n else ("Disease","ATAA")
    if dataset == "GSE224559":
        return ("Disease","AD")  # 人夹层, 排除小鼠
    if dataset == "GSE226492":
        if "CON" in n: return ("Control","Control")
        if "AD" in n: return ("Disease","AD")
        if "AA" in n: return ("Disease","AA")
        if "MF" in n: return ("Disease","MF")
        return ("Disease","other")
    if dataset == "GSE254132":
        return ("Control","Normal_aorta") if ("NA" in n and "ATAD" not in n) else ("Disease","ATAD")
    return ("Disease","")

# ---- 重建管线当初看到的样本前缀 ----
def list_samples():
    out = {}
    # GSE213740 (旧目录)
    d = DATA + "/GSE_AD_subsets" + "/GSE213740"
    if os.path.isdir(d):
        out["GSE213740"] = [os.path.basename(b).replace("_barcodes.tsv.gz","")
                            for b in glob.glob(f"{d}/*barcodes.tsv.gz")]
    # GSE155468
    out["GSE155468"] = [os.path.basename(f).replace(".txt.gz","")
        for f in glob.glob(DATA + "/GSE_AD_subsets" + "/GSM*_Con*.txt.gz")+glob.glob(DATA + "/GSE_AD_subsets" + "/GSM*_TAA*.txt.gz")]
    # GSE224559 (只取人, 排除 mouse)
    out["GSE224559_human"] = [os.path.basename(b).replace("_barcodes.tsv.gz","")
        for b in glob.glob(DATA + "/GSE_AD_subsets" + "/GSE224559/*barcodes.tsv.gz")
        if "mouse" not in os.path.basename(b).lower()]
    # GSE226492
    out["GSE226492"] = [os.path.basename(b).replace("_barcodes.tsv.gz","")
        for b in glob.glob(DATA + "/GSE_AD_subsets" + "/GSE226492/*barcodes.tsv.gz")]
    # GSE254132 (外层 GSM 目录名)
    out["GSE254132"] = [os.path.basename(os.path.dirname(os.path.dirname(mx)))
        for mx in glob.glob(DATA + "/GSE_AD_subsets" + "/GSE254132/*/*/matrix.mtx.gz")]
    return out

samples = list_samples()
rows = []
total_ok = total_chk = 0
print("="*70)
for ds, prefix_list in samples.items():
    mx = parse_matrix(MX[ds])
    gsm2d = mx
    n_ok = n_chk = 0
    mism = []
    for pref in prefix_list:
        gsm = pref.split('_')[0]
        if gsm not in gsm2d:
            mism.append(f"{pref} (GSM {gsm} 不在 matrix 中)")
            continue
        inf_c, inf_s = cond_subtype(pref, ds)
        aut_c, aut_s = auth_condition(ds, gsm, gsm2d[gsm])
        n_chk += 1; total_chk += 1
        ok = (inf_c == aut_c)
        if ok: n_ok += 1; total_ok += 1
        else: mism.append(f"{pref}: 推断={inf_c}/{inf_s} vs 官方={aut_c}/{aut_s}")
        title = gsm2d[gsm].get('!Sample_title','').strip().strip('"')
        rows.append(dict(dataset=ds, gsm=gsm, sample=pref, geo_title=title,
                        inferred_condition=inf_c, authoritative_condition=aut_c, match=ok))
    print(f"[{ds}] 样本 {n_chk} 个 | 标签一致 {n_ok}/{n_chk} | "
          f"{'✅ 全部一致' if n_ok==n_chk else '⚠️ 见下'}")
    for m in mism: print("    ⚠️", m)
print("="*70)
print(f"总计: {total_ok}/{total_chk} 样本标签推断==官方 ✅" if total_ok==total_chk
      else f"总计: {total_ok}/{total_chk} 一致, 有差异见上")

df = pd.DataFrame(rows)
df.to_csv(f"{OUT}/authoritative_sample_map.csv", index=False)
print(f"\n已写出样本→分组对照表: {OUT}/authoritative_sample_map.csv ({len(df)} 行)")
