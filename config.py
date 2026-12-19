"""Portable path configuration for the aortic-dissection scDRS reproducibility package.

No personal or machine-specific paths appear in the analysis scripts. Set these
environment variables if your data live elsewhere:

  AAD_PROJECT_ROOT   root of this extracted package (default: directory of config.py)
  AAD_DATA_DIR       directory holding the external public raw data (default: ROOT/data)
  AAD_SUBMISSION_DIR directory of the manuscript / Additional files (default: ROOT/submission)

Expected external data layout under AAD_DATA_DIR (all public, see README.txt):
  OMIX007191-02.sumstats                 GNDC/CNCB AAD GWAS summary statistics (hg19)
  aao_subset_backup.h5ad                 CELLxGENE healthy arterial atlas subset (57,999 cells)
  GSE_AD_subsets/GSE*/                   10x raw matrices for the six GEO cohorts
  *_series_matrix.txt.gz                 official GEO series matrices for label verification
"""
import os
from pathlib import Path

ROOT = Path(os.environ.get("AAD_PROJECT_ROOT", Path(__file__).resolve().parent)).resolve()
DATA_DIR = Path(os.environ.get("AAD_DATA_DIR", ROOT / "data")).resolve()
SUBMISSION_DIR = Path(os.environ.get("AAD_SUBMISSION_DIR", ROOT / "submission")).resolve()
RESULTS = ROOT / "results"
PIPELINE = ROOT / "pipeline"

for d in (RESULTS, DATA_DIR, SUBMISSION_DIR):
    d.mkdir(parents=True, exist_ok=True)
