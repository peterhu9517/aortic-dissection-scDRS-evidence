"""R1 revision: append Section I (three new analysis tables) to Additional file 6.

New tables:
  Table S8  - donor-level cell-type z-score consistency (healthy aorta, 6 donors)
  Table S9  - variant-to-gene window sensitivity (10/25/50/100 kb)
  Table S10 - gene-set size (TOP_N) sensitivity
Existing 42 paragraphs / 7 tables must remain byte-identical in text.
"""
from docx import Document
from docx.shared import Pt
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
import os

BASE = "C:/Users/胡行健/WorkBuddy/2026-11-10-09-05-56/Submission_Final_Genome_Medicine"
AF6 = os.path.join(BASE, "Additional_file_6.docx")
BAK = os.path.join(BASE, "_非上传_内部参考/Additional_file_6.R1追加前备份.docx")

b4 = Document(BAK)
d = Document(AF6)
n_par0, n_tbl0 = len(b4.paragraphs), len(b4.tables)
assert n_par0 == 42 and n_tbl0 == 7, (n_par0, n_tbl0)

def add_para(text, bold=False, italic=False, size=11):
    p = d.add_paragraph()
    r = p.add_run(text)
    r.font.name = "Calibri"
    r.font.size = Pt(size)
    r.bold = bold
    r.italic = italic
    return p

def add_table(headers, rows, caption):
    add_para(caption)
    t = d.add_table(rows=1, cols=len(headers))
    try:
        t.style = "Table Grid"
    except Exception:
        pass
    hdr = t.rows[0].cells
    for i, h in enumerate(headers):
        hdr[i].text = ""
        run = hdr[i].paragraphs[0].add_run(h)
        run.bold = True
        run.font.name = "Calibri"; run.font.size = Pt(9)
    for row in rows:
        cells = t.add_row().cells
        for i, v in enumerate(row):
            cells[i].text = ""
            run = cells[i].paragraphs[0].add_run(str(v))
            run.font.name = "Calibri"; run.font.size = Pt(9)
    # repeat header row across pages
    trPr = t.rows[0]._tr.get_or_add_trPr()
    h = OxmlElement("w:tblHeader"); h.set(qn("w:val"), "true"); trPr.append(h)
    add_para("")
    return t

# ---- Section I heading and prose -------------------------------------------
add_para("I. New sensitivity analyses added in response to the major revision", bold=True, size=12)
add_para(
    "The three analyses below were added to address the Editor's comments on donor structure "
    "(comment 3) and on the robustness of the MAGMA-free variant-to-gene gene-score construction "
    "(comment 2). Donor-level stratification was performed on the healthy-aorta atlas using the "
    "donor_id field (six donors, 19 libraries, five aortic segments); per-cell-type mean scDRS "
    "z-scores were recomputed independently within each donor. The window and set-size analyses "
    "were performed at the gene-set-construction level only (identical 9,797,427 variants, hg19 "
    "gene annotation and atlas genes; single-cell scores were not recomputed). Alternative gene "
    "weighting schemes were not evaluated because they require re-running score_cell with the "
    "control-score matrix, which is not archived; this is stated as a limitation in the main text.")

# Table S8: donor consistency
add_table(
    ["Donor", "n cells", "SMC z", "Fibroblast z", "Macrophage z", "SMC > others", "Fibro > others"],
    [
        ["patient1", "9,814", "+1.319", "+0.516", "-0.755", "yes", "yes"],
        ["patient2", "2,822", "+1.506", "+0.509", "-1.160", "yes", "yes"],
        ["patient3", "9,989", "+0.772", "+0.351", "-1.195", "yes", "yes"],
        ["patient4", "13,468", "+0.589", "+0.231", "-1.194", "yes", "yes"],
        ["patient5", "9,822", "+1.559", "+0.893", "-1.093", "yes", "yes"],
        ["patient6", "12,084", "+1.196", "+0.669", "-0.958", "yes", "yes"],
        ["mean +/- SD", "-", "+1.157 +/- 0.396", "+0.528 +/- 0.234", "-1.059 +/- 0.174", "6/6", "6/6"],
    ],
    "Table S8. Donor-level consistency of Layer 1 scDRS z-scores in the healthy aorta. "
    "Smooth muscle and fibroblasts exceeded all other cell types within the same donor in 6/6 "
    "donors; macrophages were below other cell types in 0/6. Two-sided sign test P = 0.031 "
    "(n = 6; limited power). This is within-atlas stratification, not replication in an "
    "independent cohort. For Option 2 (GWAS-weighted set), SMC and fibroblasts were positive in "
    "6/6 donors (donor-mean +0.470 and +0.359) whereas macrophages were positive in 2/6 "
    "(donor-mean -0.169), consistent with directional support only.")

# Table S9: window sensitivity
add_table(
    ["Window", "Genes scored", "Jaccard top1000 vs 50 kb", "Spearman adj-score vs 50 kb", "16-gene panel in top1000"],
    [
        ["10 kb", "28,695", "0.460", "0.672", "8/16"],
        ["25 kb", "28,861", "0.621", "0.825", "8/16"],
        ["50 kb (original)", "29,043", "1.000", "1.000", "8/16"],
        ["100 kb", "29,229", "0.572", "0.806", "7/16"],
    ],
    "Table S9. Sensitivity of the GWAS-derived gene set to the variant-to-gene window. "
    "The top-1,000 gene set is only moderately robust to window choice (Jaccard 0.46-0.62), "
    "confirming that 50 kb is an arbitrary choice; the overlap with the 16-gene curated panel is "
    "stable (7-8/16), so the non-independence of the two layers is robust. Gene-set-construction "
    "level only; single-cell scores were not recomputed.")

# Table S10: TOP_N sensitivity
add_table(
    ["TOP_N", "250", "500", "1,000 (original)", "2,000", "5,000", "10,000"],
    [["Curated genes in GWAS set", "5/16", "7/16", "8/16", "10/16", "11/16", "13/16"]],
    "Table S10. Sensitivity of curated-panel overlap to GWAS gene-set size (TOP_N). "
    "The AAD.gs set is the top 1,000 genes of gene_scores.csv by adjusted score; weights were "
    "1 + 2 x within-set percentile (1.000-3.000, step 0.002). Overlap with the 16-gene panel "
    "increases monotonically with set size.")

d.save(AF6)

# ---- verification ----------------------------------------------------------
v = Document(AF6)
assert len(v.paragraphs) >= n_par0 and len(v.tables) >= n_tbl0
# original paragraphs and tables unchanged
for i in range(n_par0):
    assert v.paragraphs[i].text == b4.paragraphs[i].text, ("para drift", i)
for j in range(n_tbl0):
    a = [[c.text for c in r.cells] for r in b4.tables[j].rows]
    b = [[c.text for c in r.cells] for r in v.tables[j].rows]
    assert a == b, ("table drift", j)
print("original paragraphs", n_par0, "tables", n_tbl0, "UNCHANGED")
print("new totals: paragraphs", len(v.paragraphs), "tables", len(v.tables))
print("new table captions:")
for p in v.paragraphs[n_par0:]:
    if p.text.startswith("Table S"):
        print("  ", p.text[:80])
print("OK: AF6 section I appended and verified")
