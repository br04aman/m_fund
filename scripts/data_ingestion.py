"""
data_ingestion.py — Day 1: Data Ingestion & Quality Validation.

Responsibilities
----------------
1. Bootstrap the project folder structure.
2. Normalise the raw CSV file names into data/raw/ (strip the download
   prefixes) so the rest of the pipeline has stable, readable paths.
3. Load all 10 provided datasets with pandas and log shape / dtypes / head.
4. Profile the fund master (fund houses, categories, risk grades).
5. Validate that every AMFI code in the master list exists in the NAV history.
6. Emit a plain-text data-quality report to reports/data_quality_report.txt.

Run:  python scripts/data_ingestion.py
"""
from __future__ import annotations

import shutil
import sys
from datetime import datetime

import pandas as pd

sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))
import config  # noqa: E402

LOG_LINES: list[str] = []


def log(msg: str = "") -> None:
    """Print a line and buffer it for the data-quality report."""
    print(msg)
    LOG_LINES.append(msg)


# --------------------------------------------------------------------------
# 1 + 2. Bootstrap folders and normalise raw file names
# --------------------------------------------------------------------------
def stage_raw_files() -> dict[str, "config.Path"]:
    """Copy the downloaded CSVs into data/raw/ using clean canonical names."""
    config.ensure_dirs()
    staged: dict[str, object] = {}

    # The provided files look like: 1788499980509-304c1255-08_investor_transactions.csv
    for src in sorted(config.DATA_DIR.glob("*.csv")):
        clean_name = src.name.split("-")[-1]          # -> 08_investor_transactions.csv
        dst = config.RAW_DIR / clean_name
        if not dst.exists():
            shutil.copy2(src, dst)
        staged[clean_name] = dst

    log("Staged raw datasets in data/raw/:")
    for name in sorted(staged):
        log(f"   - {name}")
    log()
    return staged


# --------------------------------------------------------------------------
# 3. Load every dataset
# --------------------------------------------------------------------------
def load_all() -> dict[str, pd.DataFrame]:
    """Load the 10 canonical datasets from data/raw/ without type coercion."""
    datasets: dict[str, pd.DataFrame] = {}
    log("=" * 78)
    log("DATASET INVENTORY (shape / dtypes / head)")
    log("=" * 78)
    for key, fname in config.RAW_FILES.items():
        path = config.RAW_DIR / fname
        df = pd.read_csv(path)
        datasets[key] = df
        log(f"\n[{key}]  {fname}")
        log(f"  shape : {df.shape[0]} rows x {df.shape[1]} cols")
        log(f"  dtypes: {dict(df.dtypes.astype(str))}")
        log("  head  :")
        log(df.head(3).to_string())
    log()
    return datasets


# --------------------------------------------------------------------------
# 4. Profile the fund master
# --------------------------------------------------------------------------
def profile_fund_master(fm: pd.DataFrame) -> None:
    log("=" * 78)
    log("FUND MASTER PROFILE")
    log("=" * 78)
    log(f"  schemes            : {fm['amfi_code'].nunique()}")
    log(f"  fund houses ({fm['fund_house'].nunique()}): {sorted(fm['fund_house'].unique())}")
    log(f"  categories         : {sorted(fm['category'].unique())}")
    log(f"  sub-categories     : {sorted(fm['sub_category'].unique())}")
    log(f"  plans              : {sorted(fm['plan'].unique())}")
    log(f"  risk categories    : {sorted(fm['risk_category'].unique())}")
    log(f"  expense ratio range: {fm['expense_ratio_pct'].min():.2f}% - "
        f"{fm['expense_ratio_pct'].max():.2f}%")
    log()


# --------------------------------------------------------------------------
# 5. Validate AMFI codes across datasets
# --------------------------------------------------------------------------
def validate_codes(datasets: dict[str, pd.DataFrame]) -> None:
    log("=" * 78)
    log("DATA-QUALITY: AMFI CODE VALIDATION & NULL CHECKS")
    log("=" * 78)

    master_codes = set(datasets["fund_master"]["amfi_code"].astype(str))
    nav_codes = set(datasets["nav_history"]["amfi_code"].astype(str))
    perf_codes = set(datasets["scheme_performance"]["amfi_code"].astype(str))
    txn_codes = set(datasets["investor_transactions"]["amfi_code"].astype(str))
    hold_codes = set(datasets["portfolio_holdings"]["amfi_code"].astype(str))

    missing_nav = master_codes - nav_codes
    missing_perf = master_codes - perf_codes
    orphan_txn = txn_codes - master_codes
    orphan_hold = hold_codes - master_codes

    log(f"  master codes                        : {len(master_codes)}")
    log(f"  master codes missing from nav_history: {len(missing_nav)} {sorted(missing_nav)}")
    log(f"  master codes missing from performance: {len(missing_perf)} {sorted(missing_perf)}")
    log(f"  transaction codes not in master      : {len(orphan_txn)} {sorted(orphan_txn)}")
    log(f"  holdings codes not in master         : {len(orphan_hold)} {sorted(orphan_hold)}")
    log()

    log("  Null counts per dataset:")
    for key, df in datasets.items():
        nulls = int(df.isna().sum().sum())
        log(f"   - {key:24s}: {nulls} null cell(s)")
    log()

    log("  Duplicate row counts per dataset:")
    for key, df in datasets.items():
        log(f"   - {key:24s}: {int(df.duplicated().sum())} duplicate row(s)")
    log()


# --------------------------------------------------------------------------
# Entry point
# --------------------------------------------------------------------------
def main() -> None:
    log("BLUESTOCK FINTECH - MUTUAL FUND ANALYTICS PLATFORM")
    log(f"Day 1 Data Ingestion | generated {datetime.now():%Y-%m-%d %H:%M}")
    log()

    stage_raw_files()
    datasets = load_all()
    profile_fund_master(datasets["fund_master"])
    validate_codes(datasets)

    report_path = config.REPORTS_DIR / "data_quality_report.txt"
    report_path.write_text("\n".join(LOG_LINES), encoding="utf-8")
    print(f"\n[OK] Data-quality report written -> {report_path}")


if __name__ == "__main__":
    main()
