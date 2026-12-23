# sql/

SQL assets for the Bluestock MF warehouse.

| File | Purpose |
|---|---|
| `schema.sql` | Star-schema DDL — 2 dimension tables (`dim_fund`, `dim_date`) and 9 fact tables, plus indexes. |
| `queries.sql` | 10 analytical queries (top AUM, SIP YoY, state-wise flows, top Sharpe, etc.). |

## Build the database

```bash
python scripts/load_database.py     # executes schema.sql + loads processed CSVs
python scripts/run_queries.py       # runs queries.sql -> reports/sql_query_results.txt
```

Output: `data/db/bluestock_mf.db` (SQLite).

## Schema at a glance

```
dim_fund ──< fact_nav, fact_transactions, fact_portfolio, fact_performance
dim_date ── (calendar spine for time-based reporting)
fact_aum, fact_sip_industry, fact_category_inflows, fact_folio_count, fact_benchmark
```

Open the database with any SQLite client:

```bash
sqlite3 data/db/bluestock_mf.db ".tables"
```
