# src/ingest.py
# Fetches daily OHLCV data from Yahoo Finance and stores it in SQLite.

import yfinance as yf
import pandas as pd
import sqlite3
import datetime as dt
import os

DB_PATH = os.path.join(os.path.dirname(__file__), "..", "db", "market.db")


def fetch_daily(ticker: str, start: str = "2018-01-01", end: str = None) -> pd.DataFrame:
    """Download daily OHLCV from Yahoo Finance."""
    end = end or dt.date.today().isoformat()
    print(f"[Ingest] Fetching {ticker} from {start} to {end} ...")
    df = yf.download(ticker, start=start, end=end, auto_adjust=False, progress=False)

    if df.empty:
        raise ValueError(f"No data returned for ticker: {ticker}")

    # Flatten MultiIndex columns if present
    if isinstance(df.columns, pd.MultiIndex):
        df.columns = df.columns.get_level_values(0)

    df = df.rename(columns=str.lower).reset_index()
    df["date"] = pd.to_datetime(df["date"]).dt.date.astype(str)

    # Handle both 'adj close' and 'adj_close'
    if "adj close" in df.columns:
        df.rename(columns={"adj close": "adj_close"}, inplace=True)
    elif "adj_close" not in df.columns:
        df["adj_close"] = df["close"]

    return df[["date", "open", "high", "low", "close", "adj_close", "volume"]]


def upsert_daily(db: str = DB_PATH, ticker: str = "AAPL"):
    """Fetch and upsert daily candles into the database."""
    df = fetch_daily(ticker)
    con = sqlite3.connect(db)
    cur = con.cursor()
    cur.executemany(
        """INSERT OR REPLACE INTO candles_daily
           (ticker, date, open, high, low, close, adj_close, volume)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
        [(ticker, *r) for r in df.itertuples(index=False, name=None)],
    )
    con.commit()
    con.close()
    print(f"[Ingest] Upserted {len(df)} rows for {ticker}")
    return len(df)


if __name__ == "__main__":
    upsert_daily(ticker="AAPL")
    upsert_daily(ticker="MSFT")
    upsert_daily(ticker="GOOGL")
