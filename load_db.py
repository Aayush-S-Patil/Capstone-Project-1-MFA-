from pathlib import Path
import sqlite3
import pandas as pd
from sqlalchemy import create_engine, text

ROOT = Path(__file__).resolve().parent
PROC = ROOT / "data" / "processed"
DB_PATH = ROOT / "bluestock_mf.db"

with sqlite3.connect(DB_PATH) as conn:
    conn.executescript((ROOT / "sql" / "schema.sql").read_text(encoding="utf-8"))

engine = create_engine(f"sqlite:///{DB_PATH}")

for csv_path in sorted(PROC.glob("*.csv")):
    df = pd.read_csv(csv_path)
    table = f"stg_{csv_path.stem}"
    df.to_sql(table, engine, if_exists="replace", index=False)
    with engine.connect() as conn:
        cnt = conn.execute(text(f"SELECT COUNT(*) FROM {table}")).scalar()
    print(f"{table}: csv={len(df)} db={cnt}")
