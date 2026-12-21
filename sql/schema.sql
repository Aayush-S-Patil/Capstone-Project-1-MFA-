PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS dim_fund(
    amfi_code TEXT PRIMARY KEY,
    fund_house TEXT,
    scheme_name TEXT,
    category TEXT,
    sub_category TEXT,
    plan_type TEXT,
    risk_geade TEXT,
    expense_ratio REAL
);

CREATE TABLE IF NOT EXISTS dim_date(
    date_id TEXT PRIMARY KEY,
    full_date TEXT UNIQUE NOT NULL,
    year INTEGER,
    quarter INTEGER,
    month INTEGER,
    day_of_weeek INTEGER
);

CREATE TABLE IF NOT EXISTS fact_nav(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    amfi_code TEXT NOT NULL,
    nav_date TEXT NOT NULL,
    nav REAL NOT NULL CHECK(nav >= 0),
    FOREIGN KEY(amfi_code) REFERENCES dim_fund(amfi_code)
); 

CREATE TABLE IF NOT EXISTS fact_transactions(
    txn_id TEXT PRIMARY KEY,
    amfi_code TEXT NOT NULL,
    txn_date TEXT NOT NULL,
    txn_tpye TEXT CHECK(txn_tpye IN ('SIP', 'Lumpsum', 'Redemption')),
    amount REAL NOT NULL CHECK(amount > 0),
    state TEXT,
    kyc_status TEXT,  
    FOREIGN KEY(amfi_code) REFERENCES dim_fund(amfi_code)
);

CREATE TABLE IF NOT EXISTS fact_performance(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    amfi_code TEXT NOT NULL,
    return_1y REAL,
    return_3y REAL,
    return_5y REAL,
    sharpe_ratio REAL,
    expense_ratio REAL,
    flag_nep_sharpe INTEGER DEFAULT 0,
    FOREIGN KEY(amfi_code) REFERENCES dim_fund(amfi_code)
);

CREATE TABLE IF NOT EXISTS fact_aum(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    fund_house TEXT NOT NULL,
    aum_cr REAL NOT NULL CHECK(aum_cr >= 0)
);