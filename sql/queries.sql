-- 1] Top 5 Fund Houses by Total AUM.
SELECT fund_house, ROUND(SUM(aum_cr), 2) AS total_aum_cr
FROM fact_aum
GROUP BY fund_house
ORDER BY total_aum_cr DESC
LIMIT 5;

-- 2] Average NAV per month
SELECT strftime('%Y-%m', nav_date) AS month, ROUND(AVG(nav), 2) AS avg_nav
FROM fact_nav
GROUP BY month
ORDER BY month;

-- 3] SIP inflow YoY growth
WITH yearly_SIP AS (SELECT strftime('%Y', txn_date) AS year, SUM(amount) AS sip_amount
    FROM fact_transactions
    WHERE txn_type = 'SIP'
    GROUP BY year
)
SELECT year, 
ROUND(sip_amount, 2) AS sip_amount, 
ROUND((sip_amount - LAG(sip_amount) OVER (ORDER BY year))*100.0 / NULLIF(LAG(sip_amount) OVER (ORDER BY year), 0),2) AS yoy_growth_pct
FROM yearly_SIP
ORDER BY year;

-- 4] Transactions by state
SELECT state, COUNT(*) AS txn_count, 
ROUND(SUM(amount), 2) AS total_amount
FROM fact_transactions
GROUP BY state
ORDER BY total_amount DESC;

-- 5] Funds with expense_ratio < 1%
SELECT DISTINCT amfi_code, expense_ratio
FROM fact_performance
WHERE expense_ratio IS NOT NULL AND expense_ratio < 1.0
ORDER BY expense_ratio ASC;

-- 6] Schemes flagged with negative Sharpe ratio
SELECT amfi_code, sharpe_ratio, flag_neg_sharpe
FROM fact_performance
WHERE flag_neg_sharpe = 1
ORDER BY sharpe_ratio ASC;

-- 7] Transaction count and volume by type
SELECT transaction_type, COUNT(*) AS txn_count, ROUND(SUM(amount), 2) AS total_amount
FROM fact_transactions
GROUP BY transaction_type
ORDER BY total_amount DESC;

-- 8] KYC status breakdown
SELECT kyc_status, COUNT(*) AS txn_count
FROM fact_transactions
GROUP BY kyc_status
ORDER BY txn_count DESC;

-- 9] Latest NAV date per scheme
SELECT amfi_code, MAX(nav_date) AS latest_nav_date
FROM fact_nav
GROUP BY amfi_code
ORDER BY amfi_code;

-- 10] Top 10 schemes by transaction volume
SELECT amfi_code, COUNT(*) AS txn_count, ROUND(SUM(amount), 2) AS total_volume
FROM fact_transactions
GROUP BY amfi_code
ORDER BY total_volume DESC
LIMIT 10;