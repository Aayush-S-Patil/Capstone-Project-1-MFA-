from pathlib import Path
import pandas as pd

RAW_DIR = Path("data/raw")

Files = [
    "01_fund_master.csv",
    "02_nav_history.csv",
    "03_aum_by_fund_house.csv",
    "04_monthly_sip_inflows.csv",
    "05_category_inflows.csv",
    "06_industry_folio_count.csv",
    "07_scheme_performance.csv",
    "08_investor_transactions.csv",
    "09_portfolio_holdings.csv",
    "10_benchmark_indices.csv"
]

def load_datasets(raw_dir=RAW_DIR) -> dict[str, pd.DataFrame]:
    loaded: dict[str, pd.DataFrame] = {}

    for name in Files:
        path = raw_dir / name
        print(f"\n-----{name}-----")

        if not path.exists():
            print(f"Missing file: {path}")
            continue

        df = pd.read_csv(path)
        loaded[name] = df
        print("Shape:", df.shape)
        print("Dtypes:\n", df.dtypes)
        print("Missing values:", int(df.isna().sum().sum()))
        print("Duplicated Rows:", int(df.duplicated().sum()))
        print("Head:\n", df.head(7))

    return loaded

if __name__ == "__main__":
    load_datasets()