from pathlib import Path
import re
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
RAW_DIR = ROOT / "data" / "raw"
OUT_DIR = ROOT / "data" / "processed"
OUT_DIR.mkdir(parents=True, exist_ok=True)


def norm_cols(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df.columns = [re.sub(r"[^a-z0-9]+", "_", c.strip().lower()).strip("_") for c in df.columns]
    return df


def pick(df: pd.DataFrame, *names: str) -> str | None:
    for n in names:
        if n in df.columns:
            return n
    return None


def clean_txn_type(val) -> str | None:
    if pd.isna(val):
        return None
    s = re.sub(r"[^a-z]+", " ", str(val).lower()).strip()
    if re.search(r"\b(sip|systematic)\b", s):
        return "SIP"
    if re.search(r"\b(lump|purchase|buy|invest)\b", s):
        return "Lumpsum"
    if re.search(r"\b(redeem|redemption|sell|withdraw)\b", s):
        return "Redemption"
    return None


def clean_nav(df: pd.DataFrame) -> pd.DataFrame:
    df = norm_cols(df)
    code = pick(df, "amfi_code", "scheme_code", "code")
    dt = pick(df, "date", "nav_date")
    nav = pick(df, "nav", "net_asset_value")
    df[code] = df[code].astype(str).str.strip()
    df[dt] = pd.to_datetime(df[dt], errors="coerce")
    df[nav] = pd.to_numeric(df[nav], errors="coerce")
    df = df.dropna(subset=[code, dt]).sort_values([code, dt])
    df = df.drop_duplicates(subset=[code, dt], keep="last").copy()
    df[nav] = df.groupby(code)[nav].ffill()
    df = df[df[nav] > 0].copy()
    df["daily_return"] = df.groupby(code)[nav].pct_change()
    df[dt] = df[dt].dt.strftime("%Y-%m-%d")
    return df


def clean_txns(df: pd.DataFrame) -> pd.DataFrame:
    df = norm_cols(df)
    tcol = pick(df, "transaction_type", "txn_type", "type")
    acol = pick(df, "amount", "txn_amount")
    dcol = pick(df, "date", "txn_date", "transaction_date")
    kcol = pick(df, "kyc_status", "kyc")
    if tcol:
        df[tcol] = df[tcol].map(clean_txn_type)
        df = df[df[tcol].notna()]
    if acol:
        df[acol] = pd.to_numeric(df[acol], errors="coerce")
        df = df[df[acol] > 0]
    if dcol:
        parsed = pd.to_datetime(df[dcol], errors="coerce", format="mixed")
        df = df[parsed.notna()].copy()
        df[dcol] = parsed.dt.strftime("%Y-%m-%d")
    if kcol:
        df[kcol] = df[kcol].astype(str).str.strip().str.title()
    return df.drop_duplicates().reset_index(drop=True)


def clean_perf(df: pd.DataFrame) -> pd.DataFrame:
    df = norm_cols(df)
    for c in df.columns:
        if any(k in c for k in ("return", "cagr", "sharpe", "alpha", "beta", "ratio")):
            df[c] = pd.to_numeric(df[c], errors="coerce")
    sharpe = pick(df, "sharpe_ratio", "sharpe")
    df["flag_neg_sharpe"] = (df[sharpe] < 0).astype(int) if sharpe else 0
    exp = pick(df, "expense_ratio", "ter")
    if exp:
        df["expense_ratio_in_range"] = df[exp].between(0.1, 2.5, inclusive="both")
    return df.drop_duplicates().reset_index(drop=True)


def main() -> None:
    files = sorted(RAW_DIR.glob("[0-9][0-9]_*.csv"))[:10]
    for path in files:
        df = pd.read_csv(path)
        stem = path.stem
        if "nav_history" in stem:
            out = clean_nav(df)
            out.to_csv(OUT_DIR / "clean_nav.csv", index=False)
        elif "investor_transactions" in stem:
            out = clean_txns(df)
            out.to_csv(OUT_DIR / "clean_transactions.csv", index=False)
        elif "scheme_performance" in stem:
            out = clean_perf(df)
            out.to_csv(OUT_DIR / "clean_performance.csv", index=False)
        else:
            out = norm_cols(df).drop_duplicates().reset_index(drop=True)
        out.to_csv(OUT_DIR / path.name, index=False)
        print(f"{path.name}: {len(df)} -> {len(out)}")


if __name__ == "__main__":
    main()
