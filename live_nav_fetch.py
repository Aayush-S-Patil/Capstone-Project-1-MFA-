from pathlib import Path
import pandas as pd
import requests

API_BASE = "http://api.mfapi.in/mf"
OUT_DIR = Path("data/raw")

SCHEME_CODES = {
    125497: "hdfc_top_100",
    119551: "sbi_bluechip",
    120503: "icici_bluechip",
    118632: "nippon_large_cap",
    119092: "axis_bluechip",
    120841: "kotak_bluechip"
}

def fetch_nav(scheme_code: int) -> pd.DataFrame:
    resp = requests.get(f"{API_BASE}/{scheme_code}")
    resp.raise_for_status()
    payload = resp.json()

    meta = payload.get("meta", {})
    rows = payload.get("data", [])
    if not rows:
        raise ValueError(f"No NAV rows found for scheme code {scheme_code}")
        
    df = pd.DataFrame(rows)
    df["scheme_code"] = meta.get("scheme_code", scheme_code)
    df["scheme_name"] = meta.get("scheme_name", "")
    df["nav"] = pd.to_numeric(df["nav"], errors="coerce")
    return df

def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for code, label in SCHEME_CODES.items():
        df = fetch_nav(code)
        out_file = OUT_DIR / f"nav_{code}_{label}.csv"
        df.to_csv(out_file, index=False)
        print(f"Saved {len(df)} rows -> {out_file}")

if __name__ == "__main__":
    main()