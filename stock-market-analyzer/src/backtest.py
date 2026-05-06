# src/backtest.py
# Vectorized long-only SMA crossover backtest with costs and performance metrics.

import pandas as pd
import numpy as np
import sqlite3
import json
import uuid
import datetime as dt
import os

DB_PATH = os.path.join(os.path.dirname(__file__), "..", "db", "market.db")


def run_sma_backtest(
    db: str = DB_PATH,
    ticker: str = "AAPL",
    fee_bps: int = 5,
    start: str = None,
    end: str = None,
) -> dict:
    """
    Backtest a long-only SMA20 > SMA50 crossover strategy.
    Returns PnL, Sharpe, MaxDD, trades, win rate, and the equity curve.
    """
    con = sqlite3.connect(db)
    df = pd.read_sql_query(
        """
        SELECT c.date, c.close, i.sma20, i.sma50
        FROM candles_daily c
        JOIN indicators_daily i ON i.ticker = c.ticker AND i.date = c.date
        WHERE c.ticker = ?
        ORDER BY c.date
        """,
        con,
        params=[ticker],
    )
    con.close()

    if start:
        df = df[df["date"] >= start]
    if end:
        df = df[df["date"] <= end]

    df = df.dropna().reset_index(drop=True)

    if df.empty:
        return {"error": "No data after filters."}

    # Signal: 1 = long when SMA20 > SMA50, 0 = flat
    signal = (df["sma20"] > df["sma50"]).astype(int)
    pos = signal.shift(1).fillna(0)  # Enter next day

    ret = df["close"].pct_change().fillna(0.0)
    gross = pos * ret

    # Transaction costs
    turns = (pos.diff().abs().fillna(0) > 0).astype(int)
    cost = turns * (fee_bps / 10000.0)
    net = gross - cost

    equity = (1 + net).cumprod()
    pnl = float(equity.iloc[-1] - 1)

    roll = equity.pct_change().fillna(0.0)
    sharpe = float(np.sqrt(252) * (roll.mean() / (roll.std() + 1e-9)))

    peak = equity.cummax()
    max_dd = float((equity / peak - 1).min())

    trades = int(turns.sum())
    win_rate = float((net[turns == 1] > 0).mean()) if trades else 0.0

    return {
        "pnl": round(pnl, 4),
        "max_dd": round(max_dd, 4),
        "sharpe": round(sharpe, 4),
        "trades": trades,
        "win_rate": round(win_rate, 4),
        "curve": [round(v, 4) for v in equity.tolist()],
        "dates": df["date"].tolist(),
    }


def save_backtest(db: str, name: str, params: dict, ticker: str, stats: dict) -> str:
    """Persist a backtest result to the database."""
    con = sqlite3.connect(db)
    cur = con.cursor()
    bid = str(uuid.uuid4())
    cur.execute(
        """INSERT INTO backtests
           (id, name, params_json, start, end, ticker, pnl, max_dd, sharpe, trades, win_rate, created_at)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        (
            bid, name, json.dumps(params),
            stats.get("dates", [""])[0],
            stats.get("dates", ["", ""])[-1],
            ticker,
            stats["pnl"], stats["max_dd"], stats["sharpe"],
            stats["trades"], stats["win_rate"],
            dt.datetime.utcnow().isoformat(),
        ),
    )
    con.commit()
    con.close()
    return bid


if __name__ == "__main__":
    result = run_sma_backtest(ticker="AAPL")
    print(f"PnL: {result['pnl']*100:.1f}%  Sharpe: {result['sharpe']:.2f}  MaxDD: {result['max_dd']*100:.1f}%")
