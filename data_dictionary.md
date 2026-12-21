# Data Dictionary

Project: Mutual Fund Analytics (Capstone 1)  
Raw files: `data/raw/` (10 base CSVs + AMFI NAV extracts)  
Processed files: `data/processed/` (10 cleaned CSVs)  
SQLite DB: `bluestock_mf.db`

## Tables

### dim_fund
Source: `01_fund_master.csv`
- `amfi_code` (TEXT, PK): AMFI scheme code.
- `fund_house` (TEXT): AMC name.
- `scheme_name` (TEXT): Fund / plan name.
- `category` (TEXT): Broad asset class (Equity, Debt, Hybrid, etc.).
- `sub_category` (TEXT): SEBI sub-category.
- `plan_type` (TEXT): Direct or Regular.
- `risk_grade` (TEXT): Risk label from source.
- `expense_ratio` (REAL): TER percentage.

### dim_date
Derived from parsed dates across the cleaned tables.
- `date_id` (INTEGER, PK): `YYYYMMDD`.
- `full_date` (TEXT): `YYYY-MM-DD`.
- `year` (INTEGER): 4-digit year.
- `quarter` (INTEGER): 1–4.
- `month` (INTEGER): 1–12.
- `day_of_week` (INTEGER): 0–6 (Mon–Sun).

### fact_nav
Source: `02_nav_history.csv` (plus live pulls from `mfapi.in`)
- `id` (INTEGER, PK): Row id.
- `amfi_code` (TEXT, FK -> `dim_fund.amfi_code`): Scheme code.
- `nav_date` (TEXT): `YYYY-MM-DD`.
- `nav` (REAL): NAV after sorting, deduping, ffill for holidays/weekends, `nav > 0`.
- `daily_return` (REAL): Pct change vs prior NAV for the same scheme.

### fact_transactions
Source: `08_investor_transactions.csv`
- `txn_id` (TEXT, PK): Transaction id.
- `amfi_code` (TEXT, FK -> `dim_fund.amfi_code`): Scheme code.
- `txn_date` (TEXT): `YYYY-MM-DD`.
- `transaction_type` (TEXT): `SIP`, `Lumpsum`, or `Redemption`.
- `amount` (REAL): Positive transaction amount.
- `state` (TEXT): Investor state.
- `kyc_status` (TEXT): KYC state from source.

### fact_performance
Source: `07_scheme_performance.csv`
- `id` (INTEGER, PK): Row id.
- `amfi_code` (TEXT, FK -> `dim_fund.amfi_code`): Scheme code.
- `return_1y` (REAL): 1-year return.
- `return_3y` (REAL): 3-year return.
- `return_5y` (REAL): 5-year return.
- `sharpe_ratio` (REAL): Sharpe ratio.
- `expense_ratio` (REAL): Checked against 0.1–2.5% in cleaning script.
- `flag_neg_sharpe` (INTEGER): 1 if `sharpe_ratio < 0`, else 0.

### fact_aum
Source: `03_aum_by_fund_house.csv`
- `id` (INTEGER, PK): Row id.
- `fund_house` (TEXT): AMC name.
- `aum_cr` (REAL): AUM in INR crores.

## Other processed CSVs
The remaining files in `data/processed/` (`04_monthly_sip_inflows.csv`, `05_category_inflows.csv`, `06_industry_folio_count.csv`, `09_portfolio_holdings.csv`, `10_benchmark_indices.csv`) are snake_cased and deduplicated from `data/raw/`, and loaded as `stg_*` tables in `bluestock_mf.db` for row-count checks.
