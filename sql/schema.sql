-- ==========================================================================
-- Bluestock Fintech — Mutual Fund Analytics Platform
-- schema.sql : SQLite star-schema DDL
-- ==========================================================================
-- Dimension tables : dim_fund, dim_date
-- Fact tables      : fact_nav, fact_transactions, fact_performance,
--                    fact_portfolio, fact_aum, fact_sip_industry,
--                    fact_category_inflows, fact_folio_count, fact_benchmark
-- ==========================================================================

PRAGMA foreign_keys = ON;

-- --------------------------------------------------------------------------
-- DIMENSIONS
-- --------------------------------------------------------------------------
DROP TABLE IF EXISTS dim_fund;
CREATE TABLE dim_fund (
    amfi_code          TEXT PRIMARY KEY,
    fund_house         TEXT NOT NULL,
    scheme_name        TEXT NOT NULL,
    category           TEXT,
    sub_category       TEXT,
    plan               TEXT,
    launch_date        DATE,
    benchmark          TEXT,
    expense_ratio_pct  REAL,
    exit_load_pct      REAL,
    fund_manager       TEXT,
    risk_category      TEXT,
    sebi_category_code TEXT
);

DROP TABLE IF EXISTS dim_date;
CREATE TABLE dim_date (
    date_id     INTEGER PRIMARY KEY,   -- YYYYMMDD
    date        DATE NOT NULL,
    year        INTEGER,
    month       INTEGER,
    month_name  TEXT,
    quarter     INTEGER,
    is_weekday  INTEGER                -- 1 = Mon-Fri, 0 = weekend
);

-- --------------------------------------------------------------------------
-- FACTS
-- --------------------------------------------------------------------------
DROP TABLE IF EXISTS fact_nav;
CREATE TABLE fact_nav (
    nav_id           INTEGER PRIMARY KEY AUTOINCREMENT,
    amfi_code        TEXT NOT NULL,
    nav_date         DATE NOT NULL,
    nav              REAL NOT NULL,
    daily_return_pct REAL,
    FOREIGN KEY (amfi_code) REFERENCES dim_fund (amfi_code)
);

DROP TABLE IF EXISTS fact_transactions;
CREATE TABLE fact_transactions (
    tx_id            INTEGER PRIMARY KEY AUTOINCREMENT,
    investor_id      TEXT,
    amfi_code        TEXT,
    transaction_date DATE,
    transaction_type TEXT,
    amount_inr       INTEGER,
    state            TEXT,
    city             TEXT,
    city_tier        TEXT,
    age_group        TEXT,
    gender           TEXT,
    annual_income_lakh REAL,
    payment_mode     TEXT,
    kyc_status       TEXT,
    FOREIGN KEY (amfi_code) REFERENCES dim_fund (amfi_code)
);

DROP TABLE IF EXISTS fact_performance;
CREATE TABLE fact_performance (
    amfi_code            TEXT PRIMARY KEY,
    scheme_name          TEXT,
    fund_house           TEXT,
    category             TEXT,
    plan                 TEXT,
    return_1yr_pct       REAL,
    return_3yr_pct       REAL,
    return_5yr_pct       REAL,
    benchmark_3yr_pct    REAL,
    alpha                REAL,
    beta                 REAL,
    sharpe_ratio         REAL,
    sortino_ratio        REAL,
    std_dev_ann_pct      REAL,
    max_drawdown_pct     REAL,
    aum_crore            REAL,
    expense_ratio_pct    REAL,
    morningstar_rating   INTEGER,
    risk_grade           TEXT
);

DROP TABLE IF EXISTS fact_portfolio;
CREATE TABLE fact_portfolio (
    holding_id       INTEGER PRIMARY KEY AUTOINCREMENT,
    amfi_code        TEXT,
    stock_symbol     TEXT,
    stock_name       TEXT,
    sector           TEXT,
    weight_pct       REAL,
    market_value_cr  REAL,
    current_price_inr REAL,
    portfolio_date   DATE,
    FOREIGN KEY (amfi_code) REFERENCES dim_fund (amfi_code)
);

DROP TABLE IF EXISTS fact_aum;
CREATE TABLE fact_aum (
    aum_id         INTEGER PRIMARY KEY AUTOINCREMENT,
    date           DATE,
    fund_house     TEXT,
    aum_lakh_crore REAL,
    aum_crore      REAL,
    num_schemes    INTEGER
);

DROP TABLE IF EXISTS fact_sip_industry;
CREATE TABLE fact_sip_industry (
    sip_id                   INTEGER PRIMARY KEY AUTOINCREMENT,
    month                    DATE,
    sip_inflow_crore         REAL,
    active_sip_accounts_crore REAL,
    new_sip_accounts_lakh    REAL,
    sip_aum_lakh_crore       REAL,
    yoy_growth_pct           REAL
);

DROP TABLE IF EXISTS fact_category_inflows;
CREATE TABLE fact_category_inflows (
    cat_id           INTEGER PRIMARY KEY AUTOINCREMENT,
    month            DATE,
    category         TEXT,
    net_inflow_crore REAL
);

DROP TABLE IF EXISTS fact_folio_count;
CREATE TABLE fact_folio_count (
    folio_id            INTEGER PRIMARY KEY AUTOINCREMENT,
    month               DATE,
    total_folios_crore  REAL,
    equity_folios_crore REAL,
    debt_folios_crore   REAL,
    hybrid_folios_crore REAL,
    others_folios_crore REAL
);

DROP TABLE IF EXISTS fact_benchmark;
CREATE TABLE fact_benchmark (
    bench_id    INTEGER PRIMARY KEY AUTOINCREMENT,
    date        DATE,
    index_name  TEXT,
    close_value REAL
);

-- --------------------------------------------------------------------------
-- INDEXES (fast lookups on the hot query columns)
-- --------------------------------------------------------------------------
CREATE INDEX idx_nav_code_date   ON fact_nav (amfi_code, nav_date);
CREATE INDEX idx_nav_date        ON fact_nav (nav_date);
CREATE INDEX idx_txn_code        ON fact_transactions (amfi_code);
CREATE INDEX idx_txn_date        ON fact_transactions (transaction_date);
CREATE INDEX idx_txn_state       ON fact_transactions (state);
CREATE INDEX idx_perf_code       ON fact_performance (amfi_code);
CREATE INDEX idx_hold_code       ON fact_portfolio (amfi_code);
CREATE INDEX idx_bench_name_date ON fact_benchmark (index_name, date);
CREATE INDEX idx_date_date       ON dim_date (date);
