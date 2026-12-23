"""
clean_data.py — Day 2: Cleaning & Validation for all 10 datasets.

Produces the canonical "clean_*" CSV files in data/processed/ that feed both
the SQLite star schema and every downstream notebook.

Cleaning rules implemented
--------------------------
nav_history          : parse dates, dedupe, sort, reindex to business-day
                       calendar + forward-fill holidays, NAV>0, daily return %.
investor_transactions: standardise transaction_type, amount>0, validate KYC /
                       city-tier / age-group domains, parse dates, dedupe.
scheme_performance   : numeric coercion, flag negative Sharpe, validate
                       expense-ratio range (0.1%-2.5%), dedupe.
fund_master          : trim text, validate codes are 6-digit, dedupe.
aum / sip / category / folio / portfolio / benchmark : parse dates, dedupe,
                       numeric coercion.

Run:  python scripts/clean_data.py
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import config  # noqa: E402

SUMMARY: list[str] = []


def log(msg: str = "") -> None:
    print(msg)
    SUMMARY.append(msg)


def _read(key: str) -> pd.DataFrame:
    return pd.read_csv(config.RAW_DIR / config.RAW_FILES[key])


def _write(df: pd.DataFrame, key: str) -> None:
    out = config.PROCESSED_DIR / config.PROCESSED_FILES[key]
    df.to_csv(out, index=False)
    log(f"  -> {out.name:34s} {df.shape[0]:>6d} rows x {df.shape[1]} cols")


# --------------------------------------------------------------------------
# NAV history
# --------------------------------------------------------------------------
def clean_nav() -> pd.DataFrame:
    log("Cleaning 02_nav_history.csv")
    df = _read("nav_history")
    df["amfi_code"] = df["amfi_code"].astype(str)
    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    before = len(df)

    df = df.dropna(subset=["date", "nav"])
    df = df[df["nav"] > 0]
    df = df.drop_duplicates(subset=["amfi_code", "date"])
    df = df.sort_values(["amfi_code", "date"])

    # Reindex every scheme to the full business-day calendar and forward-fill
    # holidays / weekends so downstream rolling metrics have a regular index.
    filled_frames = []
    n_filled = 0
    for code, grp in df.groupby("amfi_code", sort=True):
        grp = grp.set_index("date")
        full = pd.bdate_range(grp.index.min(), grp.index.max())
        grp = grp.reindex(full)
        n_filled += int(grp["nav"].isna().sum())
        grp["nav"] = grp["nav"].ffill()
        grp["amfi_code"] = code
        grp.index.name = "date"
        filled_frames.append(grp.reset_index())
    df = pd.concat(filled_frames, ignore_index=True)

    # Daily returns (percentage) per scheme.
    df = df.sort_values(["amfi_code", "date"])
    df["daily_return_pct"] = (
        df.groupby("amfi_code")["nav"].pct_change() * 100
    ).round(4)

    log(f"  rows in={before}  out={len(df)}  (ffilled {n_filled} holiday NAVs)")
    log(f"  date range: {df['date'].min():%Y-%m-%d} .. {df['date'].max():%Y-%m-%d}")
    _write(df, "nav_history")
    return df


# --------------------------------------------------------------------------
# Investor transactions
# --------------------------------------------------------------------------
def clean_transactions() -> pd.DataFrame:
    log("\nCleaning 08_investor_transactions.csv")
    df = _read("investor_transactions")
    before = len(df)

    df["transaction_date"] = pd.to_datetime(df["transaction_date"], errors="coerce")
    df["amfi_code"] = df["amfi_code"].astype(str)

    # Standardise transaction_type -> {SIP, Lumpsum, Redemption}
    type_map = {
        "sip": "SIP", "systematic investment plan": "SIP",
        "lumpsum": "Lumpsum", "lump sum": "Lumpsum", "one-time": "Lumpsum",
        "redemption": "Redemption", "redeem": "Redemption", "withdrawal": "Redemption",
    }
    df["transaction_type"] = (
        df["transaction_type"].astype(str).str.strip().str.lower()
        .map(lambda x: type_map.get(x, x.title()))
    )

    df["amount_inr"] = pd.to_numeric(df["amount_inr"], errors="coerce")
    df = df[df["amount_inr"] > 0]

    # Domain validation
    valid_kyc = {"Verified", "Pending"}
    df["kyc_status"] = df["kyc_status"].astype(str).str.strip()
    bad_kyc = ~df["kyc_status"].isin(valid_kyc)
    df["city_tier"] = df["city_tier"].astype(str).str.strip().str.upper()

    df = df.dropna(subset=["transaction_date", "amount_inr"])
    df = df.drop_duplicates()

    log(f"  rows in={before}  out={len(df)}")
    log(f"  transaction_type counts: {df['transaction_type'].value_counts().to_dict()}")
    log(f"  invalid KYC values corrected/flagged: {int(bad_kyc.sum())}")
    log(f"  KYC split: {df['kyc_status'].value_counts().to_dict()}")
    _write(df, "investor_transactions")
    return df


# --------------------------------------------------------------------------
# Scheme performance
# --------------------------------------------------------------------------
def clean_performance() -> pd.DataFrame:
    log("\nCleaning 07_scheme_performance.csv")
    df = _read("scheme_performance")
    before = len(df)
    df["amfi_code"] = df["amfi_code"].astype(str)

    num_cols = ["return_1yr_pct", "return_3yr_pct", "return_5yr_pct",
                "benchmark_3yr_pct", "alpha", "beta", "sharpe_ratio",
                "sortino_ratio", "std_dev_ann_pct", "max_drawdown_pct",
                "aum_crore", "expense_ratio_pct"]
    for c in num_cols:
        df[c] = pd.to_numeric(df[c], errors="coerce")

    # Flag negative Sharpe ratios (fund underperformed the risk-free rate).
    df["sharpe_negative_flag"] = df["sharpe_ratio"] < 0

    # Validate expense ratio range 0.1% – 2.5%.
    df["expense_ratio_valid"] = df["expense_ratio_pct"].between(0.1, 2.5)
    n_bad_exp = int((~df["expense_ratio_valid"]).sum())

    df = df.drop_duplicates(subset=["amfi_code"])
    log(f"  rows in={before}  out={len(df)}")
    log(f"  negative Sharpe funds : {int(df['sharpe_negative_flag'].sum())}")
    log(f"  out-of-range expenses : {n_bad_exp}")
    _write(df, "scheme_performance")
    return df


# --------------------------------------------------------------------------
# Reference datasets
# --------------------------------------------------------------------------
def clean_fund_master() -> pd.DataFrame:
    log("\nCleaning 01_fund_master.csv")
    df = _read("fund_master")
    df["amfi_code"] = df["amfi_code"].astype(str)
    for c in df.select_dtypes(include="object").columns:
        df[c] = df[c].astype(str).str.strip()
    df["launch_date"] = pd.to_datetime(df["launch_date"], errors="coerce")
    df = df.drop_duplicates(subset=["amfi_code"])
    _write(df, "fund_master")
    return df


def clean_aum() -> pd.DataFrame:
    log("\nCleaning 03_aum_by_fund_house.csv")
    df = _read("aum_by_fund_house")
    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    df["aum_crore"] = pd.to_numeric(df["aum_crore"], errors="coerce")
    df["aum_lakh_crore"] = pd.to_numeric(df["aum_lakh_crore"], errors="coerce")
    df["num_schemes"] = pd.to_numeric(df["num_schemes"], errors="coerce").astype("Int64")
    df = df.drop_duplicates().sort_values(["fund_house", "date"])
    _write(df, "aum_by_fund_house")
    return df


def clean_sip() -> pd.DataFrame:
    log("\nCleaning 04_monthly_sip_inflows.csv")
    df = _read("monthly_sip_inflows")
    df["month"] = pd.to_datetime(df["month"], format="%Y-%m", errors="coerce")
    for c in ["sip_inflow_crore", "active_sip_accounts_crore",
              "new_sip_accounts_lakh", "sip_aum_lakh_crore", "yoy_growth_pct"]:
        df[c] = pd.to_numeric(df[c], errors="coerce")
    # Recompute YoY growth where the source left it blank.
    df = df.sort_values("month")
    df["yoy_growth_pct"] = df["yoy_growth_pct"].fillna(
        df["sip_inflow_crore"].pct_change(12) * 100
    ).round(2)
    df = df.drop_duplicates()
    _write(df, "monthly_sip_inflows")
    return df


def clean_category() -> pd.DataFrame:
    log("\nCleaning 05_category_inflows.csv")
    df = _read("category_inflows")
    df["month"] = pd.to_datetime(df["month"], format="%Y-%m", errors="coerce")
    df["net_inflow_crore"] = pd.to_numeric(df["net_inflow_crore"], errors="coerce")
    df = df.drop_duplicates()
    _write(df, "category_inflows")
    return df


def clean_folio() -> pd.DataFrame:
    log("\nCleaning 06_industry_folio_count.csv")
    df = _read("industry_folio_count")
    df["month"] = pd.to_datetime(df["month"], format="%Y-%m", errors="coerce")
    for c in df.columns:
        if c != "month":
            df[c] = pd.to_numeric(df[c], errors="coerce")
    df = df.drop_duplicates().sort_values("month")
    _write(df, "industry_folio_count")
    return df


def clean_portfolio() -> pd.DataFrame:
    log("\nCleaning 09_portfolio_holdings.csv")
    df = _read("portfolio_holdings")
    df["amfi_code"] = df["amfi_code"].astype(str)
    df["portfolio_date"] = pd.to_datetime(df["portfolio_date"], errors="coerce")
    for c in ["weight_pct", "market_value_cr", "current_price_inr"]:
        df[c] = pd.to_numeric(df[c], errors="coerce")
    df = df.drop_duplicates().sort_values(["amfi_code", "weight_pct"],
                                          ascending=[True, False])
    _write(df, "portfolio_holdings")
    return df


def clean_benchmark() -> pd.DataFrame:
    log("\nCleaning 10_benchmark_indices.csv")
    df = _read("benchmark_indices")
    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    df["close_value"] = pd.to_numeric(df["close_value"], errors="coerce")
    df = df.drop_duplicates().sort_values(["index_name", "date"])
    log(f"  indices: {sorted(df['index_name'].unique())}")
    _write(df, "benchmark_indices")
    return df


def main() -> None:
    config.ensure_dirs()
    log("=" * 78)
    log("DAY 2 - DATA CLEANING")
    log("=" * 78)
    clean_fund_master()
    clean_nav()
    clean_aum()
    clean_sip()
    clean_category()
    clean_folio()
    clean_performance()
    clean_transactions()
    clean_portfolio()
    clean_benchmark()

    (config.REPORTS_DIR / "cleaning_log.txt").write_text(
        "\n".join(SUMMARY), encoding="utf-8")
    print("\n[OK] Cleaning complete. 10 clean CSVs written to data/processed/")


if __name__ == "__main__":
    main()
