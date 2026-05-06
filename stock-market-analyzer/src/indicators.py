# src/indicators.py
# Computes technical indicators (SMA, RSI, MACD, Bollinger Bands) and stores them.

import pandas as pd
import sqlite3
import os

from ta.trend import SMAIndicator, MACD
from ta.momentum import RSIIndicator
from ta.volatility import BollingerBands

DB_PATH = os.path.join(os.path.dirname(__file__), "..", "db", "market.db")


def compute_indicators(db: str = DB_PATH, ticker: str = "AAPL"):
    """Compute indicators for a ticker and save to indicators_daily table."""
    con = sqlite3.connect(db)
    df = pd.read_sql_query(
        "SELECT date, close FROM candles_daily WHERE ticker=? ORDER BY date",
        con,
        params=[ticker],
    )

    if df.empty:
        print(f"[Indicators] No data for {ticker}. Run ingest first.")
        con.close()
        return

    s = df["close"]

    sma20 = SMAIndicator(s, window=20).sma_indicator()
    sma50 = SMAIndicator(s, window=50).sma_indicator()
    rsi14 = RSIIndicator(s, window=14).rsi()

    _macd = MACD(s)
    macd = _macd.macd()
    macd_sig = _macd.macd_signal()
    macd_hist = _macd.macd_diff()

    bb = BollingerBands(s, window=20, window_dev=2)

    out = pd.DataFrame(
        {
            "date": df["date"],
            "sma20": sma20,
            "sma50": sma50,
            "rsi14": rsi14,
            "macd": macd,
            "macd_signal": macd_sig,
            "macd_hist": macd_hist,
            "bb_upper": bb.bollinger_hband(),
            "bb_mid": bb.bollinger_mavg(),
            "bb_lower": bb.bollinger_lband(),
        }
    ).dropna()

    cur = con.cursor()
    cur.executemany(
        """INSERT OR REPLACE INTO indicators_daily
           (ticker, date, sma20, sma50, rsi14, macd, macd_signal, macd_hist, bb_upper, bb_mid, bb_lower)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        [(ticker, *r) for r in out.itertuples(index=False, name=None)],
    )
    con.commit()
    con.close()
    print(f"[Indicators] Computed {len(out)} rows for {ticker}")


def simple_signal_row(prev: dict, now: dict) -> str:
    """Return BUY/SELL/HOLD signal based on SMA20/50 crossover."""
    buy = (prev["sma20"] < prev["sma50"]) and (now["sma20"] >= now["sma50"])
    sell = (prev["sma20"] > prev["sma50"]) and (now["sma20"] <= now["sma50"])
    return "BUY" if buy else "SELL" if sell else "HOLD"


if __name__ == "__main__":
    for t in ["AAPL", "MSFT", "GOOGL"]:
        compute_indicators(ticker=t)
