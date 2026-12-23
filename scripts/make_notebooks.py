"""
make_notebooks.py — Generate the five deliverable notebooks.

Each notebook re-uses the tested pipeline modules (single source of truth)
rather than duplicating logic, then renders the generated charts inline.
Notebooks are written to notebooks/.

Run:  python scripts/make_notebooks.py
"""
from __future__ import annotations

import sys
from pathlib import Path

import nbformat as nbf

sys.path.insert(0, str(Path(__file__).resolve().parent))
import config  # noqa: E402

BOOTSTRAP = """\
# --- Environment bootstrap: run from the project root ---
import sys, os
from pathlib import Path

ROOT = Path.cwd().parent if Path.cwd().name == "notebooks" else Path.cwd()
os.chdir(ROOT)
sys.path.insert(0, str(ROOT / "scripts"))
import config
print("Project root :", ROOT)
print("Charts dir   :", config.CHARTS_DIR)
"""

SHOW_CHARTS = """\
from IPython.display import Image, display
import config
for p in sorted(config.CHARTS_DIR.glob("*.png")):
    display(Image(filename=str(p), width=760))
"""


def nb(cells):
    n = nbf.v4.new_notebook()
    n.cells = cells
    n.metadata = {"kernelspec": {"display_name": "Python 3", "language": "python",
                                 "name": "python3"},
                  "language_info": {"name": "python", "version": "3.11"}}
    return n


def md(t): return nbf.v4.new_markdown_cell(t)
def code(t): return nbf.v4.new_code_cell(t)


def build_01():
    return nb([
        md("# Day 1 — Project Setup & Data Ingestion (ETL)\n"
           "Ingest the 10 provided datasets, profile the fund master, validate "
           "AMFI codes and emit a data-quality report."),
        code(BOOTSTRAP),
        code("import data_ingestion\ndata_ingestion.main()"),
        md("### Live NAV from mfapi.in\nFetches 5 schemes + the HDFC Top 100 "
           "anchor and saves raw CSVs (skips gracefully when offline)."),
        code("import live_nav_fetch\nlive_nav_fetch.main()"),
        md("### Data-quality report"),
        code("from pathlib import Path\nimport config\n"
             "print((config.REPORTS_DIR / 'data_quality_report.txt').read_text()[-2000:])"),
    ])


def build_02():
    return nb([
        md("# Day 2 — Data Cleaning & SQL Database Design\n"
           "Clean all 10 datasets, build the SQLite star schema, load the data "
           "and run the 10 analytical queries."),
        code(BOOTSTRAP),
        code("import clean_data\nclean_data.main()"),
        code("import load_database\nload_database.main()"),
        md("### 10 analytical SQL queries"),
        code("import run_queries\nrun_queries.main()"),
    ])


def build_03():
    return nb([
        md("# Day 3 — Exploratory Data Analysis\n"
           "20 publication-quality charts across NAV, AUM, SIP, category, "
           "demographic, geographic and portfolio dimensions."),
        code(BOOTSTRAP),
        code("import eda_analysis\neda_analysis.main()"),
        md("## Charts"),
        code(SHOW_CHARTS),
        md("## Key EDA findings"),
        code("import config\n"
             "from IPython.display import Markdown\n"
             "Markdown((config.REPORTS_DIR / 'eda_findings.md').read_text())"),
    ])


def build_04():
    return nb([
        md("# Day 4 — Fund Performance Analytics\n"
           "Returns, CAGR, Sharpe, Sortino, Alpha/Beta, Max Drawdown, a "
           "composite scorecard and benchmark comparison."),
        code(BOOTSTRAP),
        code("import compute_metrics\ncompute_metrics.main()"),
        md("## Fund scorecard\nTop funds by the composite 0-100 score."),
        code("import pandas as pd, config\n"
             "sc = pd.read_csv(config.PROCESSED_DIR / 'fund_scorecard.csv')\n"
             "sc[['score_rank','scheme_name','category','score','cagr_3yr',"
             "'sharpe_ratio','alpha','max_drawdown']].head(15)"),
        code("import performance_charts\nperformance_charts.main()"),
        md("## Charts"),
        code("from IPython.display import Image, display\nimport config\n"
             "for nm in ['21_benchmark_comparison','22_risk_return_bubble',"
             "'23_fund_scorecard_top15','24_drawdown_profile']:\n"
             "    display(Image(filename=str(config.CHARTS_DIR / f'{nm}.png'), width=760))"),
    ])


def build_05():
    return nb([
        md("# Day 5–6 — Advanced Analytics & Risk Metrics\n"
           "VaR/CVaR, rolling Sharpe, investor cohorts, SIP continuity, a "
           "rule-based recommender and sector-concentration (HHI)."),
        code(BOOTSTRAP),
        code("import advanced_analytics\nadvanced_analytics.main()"),
        code("import pandas as pd, config\n"
             "pd.read_csv(config.PROCESSED_DIR / 'var_cvar_report.csv').head(10)"),
        md("### Cohort analysis"),
        code("pd.read_csv(config.PROCESSED_DIR / 'cohort_analysis.csv')"),
        md("### Fund recommender"),
        code("import pandas as pd, config\nfrom recommender import recommend\n"
             "perf = pd.read_csv(config.PROCESSED_DIR / 'scheme_performance.csv')\n"
             "recommend('Moderate', perf)"),
        md("## Charts"),
        code(SHOW_CHARTS),
        md("## Key insights"),
        code("from IPython.display import Markdown\nimport config\n"
             "Markdown((config.REPORTS_DIR / 'advanced_findings.md').read_text())"),
    ])


def main():
    config.ensure_dirs()
    builders = {
        "01_data_ingestion.ipynb": build_01,
        "02_data_cleaning.ipynb": build_02,
        "03_eda_analysis.ipynb": build_03,
        "04_performance_analytics.ipynb": build_04,
        "05_advanced_analytics.ipynb": build_05,
    }
    for fname, builder in builders.items():
        path = config.NOTEBOOKS_DIR / fname
        nbf.write(builder(), str(path))
        print(f"  -> notebooks/{fname}")
    print("[OK] 5 notebooks written.")


if __name__ == "__main__":
    main()
