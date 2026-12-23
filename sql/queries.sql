-- ==========================================================================
-- queries.sql — 10 analytical queries against bluestock_mf.db
-- Run with:  sqlite3 data/db/bluestock_mf.db < sql/queries.sql
-- or via    python scripts/run_queries.py (prints every result set).
-- ==========================================================================

-- Q1. Top 5 funds by total AUM (scheme level, Rs crore)
SELECT amfi_code, scheme_name, fund_house, category, aum_crore
FROM fact_performance
ORDER BY aum_crore DESC
LIMIT 5;

-- Q2. Average monthly NAV per fund (most recent 12 months)
SELECT amfi_code,
       strftime('%Y-%m', nav_date)        AS month,
       ROUND(AVG(nav), 3)                 AS avg_nav
FROM fact_nav
WHERE nav_date >= date((SELECT MAX(nav_date) FROM fact_nav), '-12 months')
GROUP BY amfi_code, month
ORDER BY amfi_code, month;

-- Q3. SIP inflow Year-on-Year growth
SELECT strftime('%Y-%m', month)   AS month,
       sip_inflow_crore,
       ROUND(yoy_growth_pct, 2)   AS yoy_growth_pct,
       active_sip_accounts_crore
FROM fact_sip_industry
WHERE yoy_growth_pct IS NOT NULL
ORDER BY month;

-- Q4. Investor transactions by state (count + total value)
SELECT state,
       COUNT(*)                      AS num_transactions,
       SUM(amount_inr)               AS total_amount_inr,
       ROUND(AVG(amount_inr), 0)     AS avg_amount_inr
FROM fact_transactions
GROUP BY state
ORDER BY total_amount_inr DESC;

-- Q5. Funds with expense ratio below 1%
SELECT amfi_code, scheme_name, fund_house, plan, expense_ratio_pct, sharpe_ratio
FROM fact_performance
WHERE expense_ratio_pct < 1.0
ORDER BY expense_ratio_pct ASC;

-- Q6. Top 5 funds by Sharpe ratio (risk-adjusted performance)
SELECT amfi_code, scheme_name, category, return_3yr_pct, sharpe_ratio, alpha
FROM fact_performance
ORDER BY sharpe_ratio DESC
LIMIT 5;

-- Q7. Top 5 categories by net inflow (FY2024-25 total)
SELECT category, ROUND(SUM(net_inflow_crore), 0) AS net_inflow_crore
FROM fact_category_inflows
GROUP BY category
ORDER BY net_inflow_crore DESC
LIMIT 5;

-- Q8. Latest quarterly AUM by fund house (Rs lakh crore)
SELECT fund_house, date, aum_lakh_crore, num_schemes
FROM fact_aum
WHERE date = (SELECT MAX(date) FROM fact_aum)
ORDER BY aum_lakh_crore DESC;

-- Q9. Monthly transaction volume and value by transaction type
SELECT strftime('%Y-%m', transaction_date) AS month,
       transaction_type,
       COUNT(*)              AS num_txns,
       SUM(amount_inr)       AS total_amount_inr
FROM fact_transactions
GROUP BY month, transaction_type
ORDER BY month, transaction_type;

-- Q10. Average SIP amount and transaction count by investor age group
SELECT age_group,
       COUNT(*)                  AS num_transactions,
       ROUND(AVG(amount_inr),0)  AS avg_amount_inr,
       SUM(amount_inr)           AS total_amount_inr
FROM fact_transactions
WHERE transaction_type = 'SIP'
GROUP BY age_group
ORDER BY age_group;
