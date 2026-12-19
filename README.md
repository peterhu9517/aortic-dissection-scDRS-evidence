# Reproducible wall-cell susceptibility and donor-fragile macrophage signal in aortic disease

Analysis code supporting the revised manuscript *"Wall-cell enrichment of aortic-disease genetic susceptibility replicates across healthy-aorta donors, whereas the macrophage signal in established disease is not donor-robust: an integrated single-cell reproducibility analysis"* (submitted to **BMC Medical Genomics**, Major Revision; transferred with guaranteed peer review from *Genome Medicine*).

**Repository:** https://github.com/peterhu9517/aortic-dissection-scDRS-evidence
**Archived DOI:** 10.57760/sciencedb.019x8 (ScienceDB V1, published 2026-11-18; the revised V2 snapshot with the final 59-item code archive was submitted for review on 2026-12-19 and is pending approval. The identical final code package is supplied as Additional file 4.)
**Licence:** MIT (code); CC-BY-4.0 for any shared processed data.

## Interpretation after major revision

- Layer 1 and Option 2 are **not** independent: 8 of 16 curated genes (50%) are shared, and both are scored on the same 57,999 healthy-aorta cells. Their correlation (r = 0.78, bootstrap 95% CI 0.29–0.96) is directional support only.
- The expression-matched negative-control analysis exposed **miscalibration of the cell-level Welch test** (7/8 cell types "FDR-significant" under the null) and was **not** used as evidence supporting wall-cell enrichment. Inference relies on within-donor consistency (6/6 donors; two-sided sign test P = 0.031) and the scDRS group-level Monte Carlo test (SMC `assoc_mcp = 0.0030`, BH-FDR = 0.024, `assoc_mcz = +3.16`; fibroblast directional `assoc_mcp = 0.061`; macrophage `assoc_mcp = 0.936`). The Monte Carlo test uses expression-matched control gene sets but does **not** model donor structure.
- In established disease, **sample/donor-level inference is primary**. Cell-level macrophage deltas are directionally elevated in three of four comparable cohorts but exploratory. No cohort showed robust support across sample-level analyses: GSE254132 showed an isolated nominal mixed-model association (P = 0.00255) that failed its Welch test (P = 0.126), 95% CI (−0.0693 to +0.2795) and sample-level permutation (P = 0.102); permutation was non-significant in all four cohorts (P = 0.102–0.541). Only GSE213740 reversed direction on sample aggregation.

## Data sources (all public, de-identified)

| Source | Accession | Reference |
|---|---|---|
| AAD GWAS summary statistics | OMIX007191-02 (NGDC/CNCB), 9,797,427 variants, GRCh37/hg19 | Du et al., *Genomics Proteomics Bioinformatics* 2025;23(5):qzaf039 |
| Healthy arterial vasculature atlas (57,999 aortic cells) | CZ CELLxGENE Discover `8f17ac63-aaba-44b5-9b78-60f121da4c2f`, dataset `473452ed-3b89-466a-9610-14eb36cbd12c` | Zhao et al., *Cell Genomics* 2025;5(12):101034 |
| Six GEO cohorts | GSE213740, GSE155468, GSE224559, GSE226492, GSE254132, GSE222318 | cited individually in the manuscript reference list |

Raw single-cell matrices and GWAS summary statistics are **not** committed (see `.gitignore`); download them from the accessions above.

## Core analysis scripts

| Script | Purpose |
|---|---|
| `01_prepare_data.py`, `run_prep.py`, `run_probe.py` | data preparation / probing |
| `build_aad_gs.py` | 16-gene curated module and GWAS-weighted gene score (Option 2) |
| `run_layer1.py`, `02_run_scdrs.py`, `03_collect_results.py` | scDRS on the healthy-aorta atlas (Layers 1 & Option 2) |
| `compare_layers.py` | compare cell-type z-score vectors |
| `run_layer2.py`, `run_layer2_multidataset.py` | cross-cohort disease-module scoring (Layer 2) |
| `fix_composition.py`, `make_gene_info.py` | composition and gene-annotation helpers |
| `robustness_simple.py`, `robustness_negctrl.py` | original robustness / expression-matched negative-control analyses |

## Major-revision scripts (the added analysis chain)

| Script | Purpose |
|---|---|
| `revision_analyses.py` | gene-set overlap (8/16), sample-level means + 95% CI, Welch tests, mixed-effects models, 2,000 **sample-level** label permutations, sample-level forest plot |
| `revision_sensitivity.py` | 11-gene reduced-panel re-scoring from original count matrices (removes MIF, ALOX5, TP53, JAG1, MRC2) |
| `r1_assoc_mcz_light.py` | scDRS group-level Monte Carlo association test (`assoc_mcp`/`assoc_mcz`) from archived control scores (curated layer only; Table S11) |
| `r1_group_analysis.py` | full scDRS `perform-downstream` wrapper (requires neighbourhood graph; retained for provenance) |
| `r1_build_af6.py` | generates Additional file 6 Tables S8–S13 from the results CSVs in `results/` (donor consistency S8, window S9, TOP_N S10, Monte Carlo S11, per-sample S12, per-cell-type S13); the donor/window/TOP_N inputs are computed by `r1_donor_window_analysis.py` and `r1_window_sensitivity.py` |
| `r2_cohort_counts.py` | reconstructs per-sample (Table S12) and per-cell-type (Table S13) counts from processed object `obs` tables |
| `revision_figures.py` | **FINAL** deterministic figure generation: Figures 1–3 and graphical abstract (identical archival copy: `revision_figures_v2.py`; pure Matplotlib, no AI image tool) |
| `r3_build_af3.py` | regenerates the vector Additional file 3 PDF (Figures S1–S22 plus legends); figure-only scripts `make_figures.py` / `make_fig4.py` are retained as helpers |

Reproducing the primary result:

```bash
python revision_analyses.py          # -> revision_out/donor_primary_table.csv,
                                     #    sample_level_permutation.csv, gene_set_overlap.csv
python revision_sensitivity.py       # -> revision_out/sensitivity_full/sensitivity_results.csv
python r1_assoc_mcz_light.py         # -> Table S11 group-level Monte Carlo statistics
python r2_cohort_counts.py           # -> _r2_cohort_counts.json (Tables S12-S13)
python revision_figures.py           # -> revision_out/figures/*.png (final figures)
```

The reduced-panel sensitivity re-loads the original 10x/txt count matrices because the
processed lightweight `.h5ad` objects have `X = None`.

## Requirements

See `requirements.txt`. Python 3.13; scDRS 1.0.2; Scanpy 1.12.5; AnnData 0.13.4;
statsmodels (MixedLM); h5py, python-docx and Matplotlib for counts/manuscript/figure generation.

## Licence

Code: **MIT**. Processed data (if shared): **CC-BY-4.0**.
