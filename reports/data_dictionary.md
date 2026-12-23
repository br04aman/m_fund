# Data Dictionary — Bluestock MF Analytics Platform

All figures are in Indian Rupees unless stated otherwise. Rates are percentages
(`_pct`) unless a column name states otherwise. Sources: AMFI India, mfapi.in,
NSE/BSE public data (see project brief §3).

---

## 1. dim_fund  (`01_fund_master.csv`, 40 rows)
| Column | Type | Description |
|---|---|---|
| amfi_code | TEXT (PK) | AMFI scheme code, 6 digits (e.g. 125497) |
| fund_house | TEXT | AMC name (e.g. SBI Mutual Fund) |
| scheme_name | TEXT | Full official AMFI scheme name |
| category | TEXT | Equity / Debt |
| sub_category | TEXT | Large Cap / Mid Cap / Small Cap / ELSS / Liquid / Gilt / Index … |
| plan | TEXT | Regular or Direct |
| launch_date | DATE | Fund launch date (YYYY-MM-DD) |
| benchmark | TEXT | Official benchmark index |
| expense_ratio_pct | REAL | Annual expense ratio % |
| exit_load_pct | REAL | Exit load % |
| fund_manager | TEXT | Primary fund manager |
| risk_category | TEXT | SEBI risk grade: Low / Moderate / High / Very High |
| sebi_category_code | TEXT | Internal code (EC01=LargeCap, EC03=SmallCap, DC01=Liquid) |

## 2. dim_date  (derived, 1,297 rows)
| Column | Type | Description |
|---|---|---|
| date_id | INTEGER (PK) | YYYYMMDD surrogate key |
| date | DATE | Calendar date |
| year | INTEGER | Year |
| month | INTEGER | Month number |
| month_name | TEXT | Short month name |
| quarter | INTEGER | Quarter 1–4 |
| is_weekday | INTEGER | 1 = Mon–Fri, 0 = weekend |

## 3. fact_nav  (`02_nav_history.csv`, 46,000 rows)
| Column | Type | Description |
|---|---|---|
| nav_id | INTEGER (PK) | Surrogate key |
| amfi_code | TEXT (FK → dim_fund) | Scheme code |
| nav_date | DATE | Business-day NAV date |
| nav | REAL | Net Asset Value in Rs. (anchored to real mfapi.in values) |
| daily_return_pct | REAL | `(nav_t / nav_{t-1} − 1) × 100`, computed per scheme |

## 4. fact_transactions  (`08_investor_transactions.csv`, 32,778 rows)
| Column | Type | Description |
|---|---|---|
| tx_id | INTEGER (PK) | Surrogate key |
| investor_id | TEXT | Investor identifier (INV000001…) |
| amfi_code | TEXT (FK) | Fund transacted |
| transaction_date | DATE | Date of transaction |
| transaction_type | TEXT | SIP / Lumpsum / Redemption |
| amount_inr | INTEGER | Transaction amount (Rs.) |
| state | TEXT | Investor state |
| city | TEXT | Investor city |
| city_tier | TEXT | T30 (Top 30 cities) / B30 (Beyond Top 30) |
| age_group | TEXT | 18-25 / 26-35 / 36-45 / 46-55 / 56+ |
| gender | TEXT | Male / Female |
| annual_income_lakh | REAL | Annual income in Rs. lakh |
| payment_mode | TEXT | UPI / Net Banking / Mandate / Cheque |
| kyc_status | TEXT | Verified / Pending |

## 5. fact_performance  (`07_scheme_performance.csv`, 40 rows)
| Column | Type | Description |
|---|---|---|
| amfi_code | TEXT (PK/FK) | Scheme code |
| scheme_name / fund_house / category / plan | TEXT | Descriptive attributes |
| return_1yr_pct | REAL | 1-year absolute return % |
| return_3yr_pct | REAL | 3-year CAGR % |
| return_5yr_pct | REAL | 5-year CAGR % |
| benchmark_3yr_pct | REAL | Benchmark 3-year CAGR % |
| alpha | REAL | Return above benchmark |
| beta | REAL | Market sensitivity (1.0 = market) |
| sharpe_ratio | REAL | Risk-adjusted return (Rf = 6.5%) |
| sortino_ratio | REAL | Downside-risk-adjusted return |
| std_dev_ann_pct | REAL | Annualised volatility % |
| max_drawdown_pct | REAL | Worst peak-to-trough decline % (negative) |
| aum_crore | REAL | Scheme AUM (Rs. crore) |
| expense_ratio_pct | REAL | Expense ratio % |
| morningstar_rating | INTEGER | 1–5 star rating |
| risk_grade | TEXT | Risk grade label |

## 6. fact_portfolio  (`09_portfolio_holdings.csv`, 322 rows)
| Column | Type | Description |
|---|---|---|
| holding_id | INTEGER (PK) | Surrogate key |
| amfi_code | TEXT (FK) | Equity fund code |
| stock_symbol | TEXT | NSE/BSE symbol |
| stock_name | TEXT | Company name |
| sector | TEXT | Sector (Banking, IT, Utilities …) |
| weight_pct | REAL | Portfolio weight % |
| market_value_cr | REAL | Holding market value Rs. crore |
| current_price_inr | REAL | Stock price Rs. |
| portfolio_date | DATE | Portfolio snapshot date |

## 7. fact_aum  (`03_aum_by_fund_house.csv`, 90 rows)
| Column | Type | Description |
|---|---|---|
| aum_id | INTEGER (PK) | Surrogate key |
| date | DATE | Quarter-end date |
| fund_house | TEXT | AMC name |
| aum_lakh_crore | REAL | AUM in Rs. lakh crore |
| aum_crore | REAL | AUM in Rs. crore |
| num_schemes | INTEGER | Number of schemes managed |

## 8. fact_sip_industry  (`04_monthly_sip_inflows.csv`, 48 rows)
| Column | Type | Description |
|---|---|---|
| sip_id | INTEGER (PK) | Surrogate key |
| month | DATE | Month (YYYY-MM) |
| sip_inflow_crore | REAL | Monthly SIP inflow Rs. crore |
| active_sip_accounts_crore | REAL | Active SIP accounts (crore) |
| new_sip_accounts_lakh | REAL | New SIP registrations (lakh) |
| sip_aum_lakh_crore | REAL | SIP AUM Rs. lakh crore |
| yoy_growth_pct | REAL | YoY growth in SIP inflow % |

## 9. fact_category_inflows  (`05_category_inflows.csv`, 144 rows)
| Column | Type | Description |
|---|---|---|
| cat_id | INTEGER (PK) | Surrogate key |
| month | DATE | Month |
| category | TEXT | Fund category (Large Cap, Mid Cap, ELSS …) |
| net_inflow_crore | REAL | Net inflow Rs. crore |

## 10. fact_folio_count  (`06_industry_folio_count.csv`, 21 rows)
| Column | Type | Description |
|---|---|---|
| folio_id | INTEGER (PK) | Surrogate key |
| month | DATE | Month |
| total_folios_crore | REAL | Total MF folios (crore) |
| equity_folios_crore | REAL | Equity folios (crore) |
| debt_folios_crore | REAL | Debt folios (crore) |
| hybrid_folios_crore | REAL | Hybrid folios (crore) |
| others_folios_crore | REAL | Other folios (crore) |

## 11. fact_benchmark  (`10_benchmark_indices.csv`, 8,050 rows)
| Column | Type | Description |
|---|---|---|
| bench_id | INTEGER (PK) | Surrogate key |
| date | DATE | Trading date |
| index_name | TEXT | NIFTY50 / NIFTY100 / NIFTY_MIDCAP150 / BSE_SMALLCAP / CRISIL_LIQUID / CRISIL_GILT / NIFTY500 |
| close_value | REAL | Index closing value |
