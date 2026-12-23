"""
load_database.py — Day 2: Load the cleaned datasets into the SQLite star schema.

Creates data/db/bluestock_mf.db from sql/schema.sql and populates:
  dim_fund, dim_date, fact_nav, fact_transactions, fact_performance,
  fact_portfolio, fact_aum, fact_sip_industry, fact_category_inflows,
  fact_folio_count, fact_benchmark.

Run:  python scripts/load_database.py
"""
from __future__ import annotations

import sqlite3
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import config  # noqa: E402


def load_clean(key: str) -> pd.DataFrame:
    return pd.read_csv(config.PROCESSED_DIR / config.PROCESSED_FILES[key])


def build_dim_date(dates: pd.Series) -> pd.DataFrame:
    """Build a conformed date dimension from every date in the platform."""
    d = pd.to_datetime(pd.Series(dates).dropna().unique())
    dim = pd.DataFrame({"date": sorted(d)})
    dim["date_id"] = dim["date"].dt.strftime("%Y%m%d").astype(int)
    dim["year"] = dim["date"].dt.year
    dim["month"] = dim["date"].dt.month
    dim["month_name"] = dim["date"].dt.strftime("%b")
    dim["quarter"] = dim["date"].dt.quarter
    dim["is_weekday"] = (dim["date"].dt.weekday < 5).astype(int)
    dim["date"] = dim["date"].dt.strftime("%Y-%m-%d")
    return dim[["date_id", "date", "year", "month", "month_name",
                "quarter", "is_weekday"]]


def main() -> None:
    config.ensure_dirs()
    if config.DB_PATH.exists():
        config.DB_PATH.unlink()

    con = sqlite3.connect(config.DB_PATH)
    con.executescript((config.SQL_DIR / "schema.sql").read_text(encoding="utf-8"))
    con.commit()

    # ---- dimension & fact frames -------------------------------------
    fm = load_clean("fund_master")
    nav = load_clean("nav_history")
    perf = load_clean("scheme_performance")
    txn = load_clean("investor_transactions")
    txn["transaction_date"] = pd.to_datetime(txn["transaction_date"]).dt.strftime("%Y-%m-%d")
    port = load_clean("portfolio_holdings")
    port["portfolio_date"] = pd.to_datetime(port["portfolio_date"]).dt.strftime("%Y-%m-%d")
    aum = load_clean("aum_by_fund_house")
    aum["date"] = pd.to_datetime(aum["date"]).dt.strftime("%Y-%m-%d")
    sip = load_clean("monthly_sip_inflows")
    sip["month"] = pd.to_datetime(sip["month"]).dt.strftime("%Y-%m-%d")
    cat = load_clean("category_inflows")
    cat["month"] = pd.to_datetime(cat["month"]).dt.strftime("%Y-%m-%d")
    folio = load_clean("industry_folio_count")
    folio["month"] = pd.to_datetime(folio["month"]).dt.strftime("%Y-%m-%d")
    bench = load_clean("benchmark_indices")
    bench["date"] = pd.to_datetime(bench["date"]).dt.strftime("%Y-%m-%d")

    # fact_nav: rename the generic 'date' column to 'nav_date'
    nav_db = nav.rename(columns={"date": "nav_date"}).copy()
    nav_db["nav_date"] = pd.to_datetime(nav_db["nav_date"]).dt.strftime("%Y-%m-%d")

    dim_fund = fm[["amfi_code", "fund_house", "scheme_name", "category",
                   "sub_category", "plan", "launch_date", "benchmark",
                   "expense_ratio_pct", "exit_load_pct", "fund_manager",
                   "risk_category", "sebi_category_code"]].copy()
    dim_fund["launch_date"] = pd.to_datetime(dim_fund["launch_date"]).dt.strftime("%Y-%m-%d")

    # dim_date built from the union of all dated facts
    all_dates = pd.concat([
        pd.to_datetime(nav_db["nav_date"]),
        pd.to_datetime(txn["transaction_date"]),
        pd.to_datetime(aum["date"]),
        pd.to_datetime(bench["date"]),
    ])
    dim_date = build_dim_date(all_dates)

    # ---- insert -------------------------------------------------------
    inserts = {
        "dim_fund": dim_fund,
        "dim_date": dim_date,
        "fact_nav": nav_db[["amfi_code", "nav_date", "nav", "daily_return_pct"]],
        "fact_transactions": txn,
        "fact_performance": perf[["amfi_code", "scheme_name", "fund_house",
                                  "category", "plan", "return_1yr_pct",
                                  "return_3yr_pct", "return_5yr_pct",
                                  "benchmark_3yr_pct", "alpha", "beta",
                                  "sharpe_ratio", "sortino_ratio",
                                  "std_dev_ann_pct", "max_drawdown_pct",
                                  "aum_crore", "expense_ratio_pct",
                                  "morningstar_rating", "risk_grade"]],
        "fact_portfolio": port,
        "fact_aum": aum,
        "fact_sip_industry": sip,
        "fact_category_inflows": cat,
        "fact_folio_count": folio,
        "fact_benchmark": bench,
    }

    print("Loading tables into SQLite ...")
    for table, frame in inserts.items():
        frame.to_sql(table, con, if_exists="append", index=False)
        print(f"  {table:24s} {len(frame):>6d} rows")

    con.commit()

    # ---- verify -------------------------------------------------------
    print("\nRow counts in bluestock_mf.db:")
    cur = con.cursor()
    tables = [r[0] for r in cur.execute(
        "SELECT name FROM sqlite_master WHERE type='table' ORDER BY name").fetchall()]
    for table in tables:
        n = cur.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
        print(f"  {table:24s} {n:>6d}")
    con.close()
    print(f"\n[OK] Database written -> {config.DB_PATH}")


if __name__ == "__main__":
    main()
