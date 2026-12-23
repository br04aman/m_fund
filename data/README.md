# data/

Data lake for the analytics platform.

| Folder | Contents |
|---|---|
| `*.csv` (root) | Raw datasets exactly as supplied (prefixed filenames). |
| `raw/` | Staged copies with normalised names (`01_fund_master.csv` … `10_benchmark_indices.csv`) plus live NAV snapshots (`live_nav_<code>.csv`). |
| `processed/` | 10 cleaned CSVs (`clean_*.csv`) and metric outputs (`fund_scorecard.csv`, `cagr_report.csv`, `var_cvar_report.csv`, …). |
| `db/` | `bluestock_mf.db` — the SQLite star-schema warehouse (regenerable). |

## Regenerate

```bash
python scripts/data_ingestion.py    # root CSVs  -> raw/
python scripts/live_nav_fetch.py    # live NAVs  -> raw/  (needs network)
python scripts/clean_data.py        # raw/       -> processed/
python scripts/load_database.py     # processed/ -> db/bluestock_mf.db
```

> The database file (`*.db`) is git-ignored — rebuild it from source data.
