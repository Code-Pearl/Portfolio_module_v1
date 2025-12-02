# data_manager.py
import os
import pandas as pd
import yfinance as yf
import sqlite3
from pathlib import Path

DATA_DIR = Path("data_cache")
DATA_DIR.mkdir(exist_ok=True)
PARQUET_FILE = DATA_DIR / "prices.parquet"
DB_FILE = DATA_DIR / "prices.db"

def get_data(universe, start=None, end=None, force_download=False):
    if not force_download and PARQUET_FILE.exists():
        print("Loading cached data from Parquet...")
        df = pd.read_parquet(PARQUET_FILE)
        opens = df["Open"]
        closes = df["Close"]
        print(f"Loaded {len(closes)} days, {len(closes.columns)} tickers")
        return opens, closes

    print("Downloading fresh data...")
    data = yf.download(universe, start=start, end=end, auto_adjust=True, progress=True)

    if isinstance(data.columns, pd.MultiIndex):
        opens = data["Open"]
        closes = data["Close"]
    else:
        opens = data[["Open"]]
        closes = data[["Close"]]

    # Save cache
    combined = pd.concat({"Open": opens, "Close": closes}, axis=1)
    combined.to_parquet(PARQUET_FILE)
    print(f"Saved to {PARQUET_FILE}")

    # Also save to SQLite (optional)
    conn = sqlite3.connect(DB_FILE)
    records = []
    for col in closes.columns:
        tmp = pd.DataFrame({
            "date": closes.index,
            "ticker": col,
            "open": opens[col].values,
            "close": closes[col].values
        })
        records.append(tmp)
    pd.concat(records).to_sql("prices", conn, if_exists="replace", index=False)
    conn.close()

    return opens, closes