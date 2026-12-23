"""
config.py — Central configuration for the Bluestock MF Analytics Platform.

Defines cross-platform paths (pathlib) and shared constants used by every
script in the pipeline.  Import this module instead of hard-coding paths.
"""
from pathlib import Path

# --------------------------------------------------------------------------
# Directory layout (see Section 6.1 of the project brief)
# --------------------------------------------------------------------------
BASE_DIR = Path(__file__).resolve().parent.parent

DATA_DIR = BASE_DIR / "data"
RAW_DIR = DATA_DIR / "raw"
PROCESSED_DIR = DATA_DIR / "processed"
DB_DIR = DATA_DIR / "db"

NOTEBOOKS_DIR = BASE_DIR / "notebooks"
SCRIPTS_DIR = BASE_DIR / "scripts"
SQL_DIR = BASE_DIR / "sql"
DASHBOARD_DIR = BASE_DIR / "dashboard"
REPORTS_DIR = BASE_DIR / "reports"
CHARTS_DIR = REPORTS_DIR / "charts"

DB_PATH = DB_DIR / "bluestock_mf.db"

# --------------------------------------------------------------------------
# Raw dataset file names (as stored in data/raw/ after ingestion)
# --------------------------------------------------------------------------
RAW_FILES = {
    "fund_master": "01_fund_master.csv",
    "nav_history": "02_nav_history.csv",
    "aum_by_fund_house": "03_aum_by_fund_house.csv",
    "monthly_sip_inflows": "04_monthly_sip_inflows.csv",
    "category_inflows": "05_category_inflows.csv",
    "industry_folio_count": "06_industry_folio_count.csv",
    "scheme_performance": "07_scheme_performance.csv",
    "investor_transactions": "08_investor_transactions.csv",
    "portfolio_holdings": "09_portfolio_holdings.csv",
    "benchmark_indices": "10_benchmark_indices.csv",
}

# --------------------------------------------------------------------------
# Processed (cleaned) dataset file names
# --------------------------------------------------------------------------
PROCESSED_FILES = {
    "fund_master": "clean_fund_master.csv",
    "nav_history": "clean_nav.csv",
    "aum_by_fund_house": "clean_aum.csv",
    "monthly_sip_inflows": "clean_sip_inflows.csv",
    "category_inflows": "clean_category_inflows.csv",
    "industry_folio_count": "clean_folio_count.csv",
    "scheme_performance": "clean_performance.csv",
    "investor_transactions": "clean_transactions.csv",
    "portfolio_holdings": "clean_portfolio_holdings.csv",
    "benchmark_indices": "clean_benchmark_indices.csv",
}

# --------------------------------------------------------------------------
# Model / analytics constants
# --------------------------------------------------------------------------
RISK_FREE_RATE = 0.065          # RBI repo-rate proxy (6.5% p.a.)
TRADING_DAYS = 252              # Annualisation factor for daily returns
TODAY = "2026-05-29"            # "as of" date for the latest NAV snapshot


def ensure_dirs():
    """Create every project directory if it does not already exist."""
    for d in (RAW_DIR, PROCESSED_DIR, DB_DIR, NOTEBOOKS_DIR, SCRIPTS_DIR,
              SQL_DIR, DASHBOARD_DIR, REPORTS_DIR, CHARTS_DIR):
        d.mkdir(parents=True, exist_ok=True)
