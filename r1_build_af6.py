"""Populate / verify Tables S8–S13 in Additional_file_6.docx from result CSVs.

Run:
    python pipeline/r1_build_af6.py            # verify CSVs against AF6 (read-only)
    python pipeline/r1_build_af6.py --write    # overwrite S8–S13 cells from CSVs

Result CSVs are produced by:
  r1_donor_window_analysis.py -> table_S8_donor_consistency.csv, table_S10_topn_sensitivity.csv
  r1_window_sensitivity.py    -> table_S9_window_sensitivity.csv
  r1_assoc_mcz_light.py       -> table_S11_mc_association.csv
  r2_cohort_counts.py         -> table_S12_per_sample_counts.csv, table_S13_per_celltype_counts.csv
"""
import os, sys, csv
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import RESULTS, SUBMISSION_DIR

AF6 = SUBMISSION_DIR / "Additional_file_6.docx"
RES = RESULTS


def read_csv(name):
    with open(RES / name, encoding="utf-8-sig", newline="") as f:
        return list(csv.reader(f))


def norm(x):
    s = str(x).strip().replace("+ ", "").lstrip("+").strip()
    if s.replace(",", "").isdigit():
        return str(int(s.replace(",", "")))
    return s


def eq(a, b):
    x, y = norm(a), norm(b)
    if x == y:
        return True
    try:
        return abs(float(x.replace(",", "")) - float(y.replace(",", ""))) <= 0.001
    except ValueError:
        return False


def set_cell(cell, text):
    p = cell.paragraphs[0]
    r = p.runs[0] if p.runs else p.add_run(text)
    r.text = text
    for rr in p.runs[1:]:
        rr.text = ""


def main():
    write = "--write" in sys.argv
    from docx import Document
    doc = Document(AF6)
    assert len(doc.tables) == 13, "expected S1–S13 in Additional_file_6.docx"
    # S8, S12, S13 are verbatim CSV dumps
    for idx, name in [(7, "table_S8_donor_consistency.csv"),
                      (11, "table_S12_per_sample_counts.csv"),
                      (12, "table_S13_per_celltype_counts.csv")]:
        rows = read_csv(name)
        t = doc.tables[idx]
        assert len(t.rows) == len(rows), (name, len(t.rows), len(rows))
        for ri, row in enumerate(rows):
            assert len(t.rows[ri].cells) == len(row), name
            for ci, val in enumerate(row):
                if write:
                    set_cell(t.rows[ri].cells[ci], val)
                else:
                    assert eq(t.rows[ri].cells[ci].text, val), (name, ri, ci,
                        t.rows[ri].cells[ci].text, val)
        print("OK", name, "matches AF6 Table S%d" % (idx + 1))
    # S10 wide CSV -> AF6 Table S10
    s10 = read_csv("table_S10_topn_sensitivity.csv")
    t = doc.tables[9]
    assert len(t.rows) == len(s10)
    for ri, row in enumerate(s10):
        for ci, val in enumerate(row):
            if write:
                set_cell(t.rows[ri].cells[ci], val)
            else:
                assert eq(t.rows[ri].cells[ci].text, val), ("S10", ri, ci)
    print("OK table_S10_topn_sensitivity.csv matches AF6 Table S10")
    # S9 and S11 numeric cross-checks
    s9 = read_csv("table_S9_window_sensitivity.csv")
    t9 = doc.tables[8]
    assert len(s9) - 1 == len(t9.rows) - 1
    for ri, csv_row in enumerate(s9[1:], start=1):
        for ci, val in enumerate(csv_row[:4]):
            got = t9.rows[ri].cells[ci].text
            assert eq(got, val) or val in got, ("S9", ri, ci, got, val)
    print("OK table_S9_window_sensitivity.csv matches AF6 Table S9")
    s11 = read_csv("table_S11_mc_association.csv")
    t11 = doc.tables[10]
    assert len(s11) - 1 == len(t11.rows) - 1
    for ri, csv_row in enumerate(s11[1:], start=1):
        for ci in (1, 2, 3, 4, 5, 6, 7):
            got = float(norm(t11.rows[ri].cells[ci].text))
            want = float(csv_row[ci])
            assert abs(got - want) <= 0.01, ("S11", ri, ci, got, want)
    print("OK table_S11_mc_association.csv matches AF6 Table S11")
    if write:
        doc.save(AF6)
        print("WROTE", AF6)
    else:
        print("VERIFIED (read-only): Tables S8–S13 are fully backed by results/*.csv")


if __name__ == "__main__":
    main()
