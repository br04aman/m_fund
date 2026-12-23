# Bluestock Fintech — Mutual Fund Analytics Platform

End-to-end data engineering, ETL pipeline and interactive dashboard for the
Bluestock Fintech *Mutual Fund Analytics* project.

The platform ingests publicly available mutual-fund data (AMFI India,
mfapi.in, NSE/BSE), transforms it through a reproducible Python ETL pipeline,
loads it into a normalised SQLite star schema, and presents insights through
exploratory analysis, risk-adjusted performance analytics and an interactive
four-page dashboard.

> **Scope:** 40 schemes · 10 fund houses · 10 datasets · ~87,000 rows ·
> Jan 2022 – May 2026.
>
> Mutual fund investments are subject to market risks. All data is sourced
> from publicly available information; this project is for educational
> purposes only and does not constitute financial advice.

---

## Project highlights

| Objective | Outcome |
|---|---|
| Automated ETL from raw AMFI data | `scripts/` pipeline, staged + cleaned CSVs |
| Normalised SQL schema | 11-table star schema (`sql/schema.sql`) |
| Comprehensive EDA | 27 publication-quality charts + findings |
| Performance & risk metrics | CAGR, Sharpe, Sortino, Alpha/Beta, max drawdown, scorecard |
| Interactive executive dashboard | Plotly HTML dashboard (4 pages) |
| Advanced risk analytics | VaR/CVaR, rolling Sharpe, HHI, SIP continuity, recommender |
| Benchmark comparison | Nifty 50/100/500, BSE SmallCap, CRISIL Gilt/Liquid |
| Report & presentation | `Final_Report.pdf`, `Bluestock_MF_Presentation.pptx` |

**Headline results:** monthly SIP inflows nearly tripled to a record
**Rs. 31,002 crore** (Dec 2025); **SBI Mutual Fund** leads AUM at
**Rs. 12.50 lakh crore**; **Mirae Asset Large Cap Fund** tops the fund
scorecard at **86.25 / 100**.

---

## Project structure

```
M_fund/
├── run_pipeline.py          Master orchestration script (run the whole pipeline)
├── requirements.txt         Pinned Python dependencies
├── README.md                This file
├── data/
│   ├── *.csv                Raw datasets (as supplied)
│   ├── raw/                 Staged copies with normalised names + live NAVs
│   ├── processed/           10 cleaned CSVs + metric outputs
│   └── db/                  bluestock_mf.db  (SQLite star schema)
├── sql/
│   ├── schema.sql           Star-schema DDL (2 dims + 9 facts + indexes)
│   └── queries.sql          10 analytical queries
├── scripts/                 All pipeline modules (see scripts/README.md)
├── notebooks/               5 notebooks: ingestion -> cleaning -> EDA -> analytics
├── dashboard/               bluestock_mf_dashboard.html  (interactive)
└── reports/                 Final_Report.pdf, Bluestock_MF_Presentation.pptx,
                             data_dictionary.md, findings, charts/
```

---

## Technology stack

| Category | Tools |
|---|---|
| Language | Python 3.11 |
| Data | pandas, numpy |
| Database | SQLite (SQLAlchemy) |
| Visualisation | matplotlib, seaborn, Plotly |
| Reporting | ReportLab (PDF), python-pptx (deck) |
| APIs | requests (mfapi.in) |
| Notebooks | nbformat |

---

## Setup

```bash
# 1. Clone / open the project folder
cd M_fund

# 2. (Recommended) create a virtual environment
python -m venv .venv
.venv\Scripts\activate            # Windows
# source .venv/bin/activate       # macOS / Linux

# 3. Install dependencies
pip install -r requirements.txt
```

---

## How to run

### Run the entire pipeline (recommended)

```bash
python run_pipeline.py
```

This executes every stage in order and rebuilds all artefacts (database,
charts, dashboard, report, deck).

Useful flags:

```bash
python run_pipeline.py --skip-live      # skip the live mfapi.in fetch (no network)
python run_pipeline.py --skip-capture   # skip headless-browser dashboard screenshots
python run_pipeline.py --only metrics   # run a single stage by key
```

### Run individual stages

| Stage | Command |
|---|---|
| Data ingestion (ETL) | `python scripts/data_ingestion.py` |
| Live NAV fetch | `python scripts/live_nav_fetch.py` |
| Data cleaning | `python scripts/clean_data.py` |
| Build SQLite database | `python scripts/load_database.py` |
| Run SQL queries | `python scripts/run_queries.py` |
| EDA charts | `python scripts/eda_analysis.py` |
| Performance metrics | `python scripts/compute_metrics.py` |
| Advanced analytics | `python scripts/advanced_analytics.py` |
| Fund recommender | `python scripts/recommender.py` |
| Build dashboard | `python scripts/build_dashboard.py` |
| Build report | `python scripts/build_report.py` |
| Build presentation | `python scripts/build_presentation.py` |

### Open the dashboard

The dashboard is a single self-contained HTML file. Open it directly in any
modern browser — no server required:

```
dashboard/bluestock_mf_dashboard.html
```

Use the tab bar to switch between the four pages:
**Industry Overview · Fund Performance · Investor Analytics · SIP & Market Trends.**

> Power BI / Tableau are GUI tools that cannot be scripted headlessly, so an
> equivalent interactive Plotly HTML dashboard is shipped as the deliverable.

---

## Methodology

- **Returns** are annualised on a **252-trading-day** basis.
- **Risk-free rate** is held at **6.5%** per annum (RBI repo-rate proxy).
- **Sharpe / Sortino** use daily returns; **Alpha / Beta** come from an OLS
  regression of fund vs NIFTY 100 returns.
- **Maximum drawdown** is the largest peak-to-trough decline of the NAV.
- **Fund scorecard** = 30% (3-yr CAGR) + 25% (Sharpe) + 20% (Alpha) +
  15% (inverse expense ratio) + 10% (inverse max drawdown).
- **HHI** (Herfindahl-Hirschman Index) measures sector concentration
  (> 2,500 = concentrated).

---

## Deliverables

| Deliverable | Location |
|---|---|
| Final report (PDF) | `reports/Final_Report.pdf` |
| Presentation (12 slides) | `reports/Bluestock_MF_Presentation.pptx` |
| Interactive dashboard | `dashboard/bluestock_mf_dashboard.html` |
| SQLite warehouse | `data/db/bluestock_mf.db` |
| Data dictionary | `reports/data_dictionary.md` |
| Charts | `reports/charts/` |

---

## Data sources

All data is public and used for educational purposes only:

- **AMFI India** — fund master, NAV history, AUM, SIP inflows, folios,
  transactions, portfolio holdings.
- **mfapi.in** — live NAV snapshots (REST API).
- **NSE / BSE** — benchmark index series.

---

## License / disclaimer

For educational use only. Not investment advice. Mutual fund investments
are subject to market risks.
