# scripts/

All executable pipeline modules. Import `config.py` for paths — never
hard-code absolute paths.

## Pipeline modules (in execution order)

| Script | Day | Purpose |
|---|---|---|
| `config.py` | — | Central paths + constants (risk-free rate, trading days) |
| `data_ingestion.py` | 1 | Stage raw files → `data/raw/`, profile data, write quality report |
| `live_nav_fetch.py` | 1 | Fetch live NAVs from mfapi.in → `data/raw/live_nav_*.csv` |
| `clean_data.py` | 2 | Clean all 10 datasets → `data/processed/` |
| `load_database.py` | 2 | Build SQLite star schema → `data/db/bluestock_mf.db` |
| `run_queries.py` | 2 | Execute `sql/queries.sql` → `reports/sql_query_results.txt` |
| `make_notebooks.py` | — | Generate the 5 notebooks in `notebooks/` |
| `charts.py` | — | Shared matplotlib/seaborn styling helpers |
| `eda_analysis.py` | 3 | 20 EDA charts + `reports/eda_findings.md` |
| `compute_metrics.py` | 4 | Returns, CAGR, Sharpe, Sortino, Alpha/Beta, drawdown, scorecard |
| `performance_charts.py` | 4 | Benchmark & risk charts (21–24) |
| `advanced_analytics.py` | 6 | VaR/CVaR, rolling Sharpe, cohort, SIP continuity, HHI |
| `recommender.py` | 6 | Rule-based fund recommender by risk appetite |
| `build_dashboard.py` | 5 | Interactive Plotly HTML dashboard (4 pages) |
| `capture_dashboard.py` | 7 | Headless-Chrome screenshots of the dashboard |
| `build_report.py` | 7 | Assemble `reports/Final_Report.pdf` |
| `build_presentation.py` | 7 | Build the 12-slide `Bluestock_MF_Presentation.pptx` |

Orchestrate everything from the project root with `python run_pipeline.py`.

## Usage examples

```bash
python scripts/compute_metrics.py       # rebuild the scorecard
python scripts/recommender.py           # print recommendations for all appetites
```
