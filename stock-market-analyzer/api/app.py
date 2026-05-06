# api/app.py
# FastAPI backend — exposes endpoints for chart data, refresh, backtest, alerts, and portfolio.

import sys
import os

# Allow imports from project root
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import sqlite3
import datetime as dt
from typing import Optional

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from src.ingest import upsert_daily
from src.indicators import compute_indicators
from src.backtest import run_sma_backtest, save_backtest
from src.portfolio import positions, add_transaction
from db.init_db import init_db

DB = os.path.join(os.path.dirname(__file__), "..", "db", "market.db")

# ── Bootstrap DB on startup ──────────────────────────────────────────────────
init_db()

app = FastAPI(title="Stock Market Data Analyzer API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


# ── Helpers ───────────────────────────────────────────────────────────────────

def q(sql: str, params=()):
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    rows = con.execute(sql, params).fetchall()
    con.close()
    return [dict(r) for r in rows]


# ── Endpoints ─────────────────────────────────────────────────────────────────

@app.get("/")
def root():
    return {"message": "Stock Market Data Analyzer API is running 🚀"}


@app.post("/refresh/{ticker}")
def refresh(ticker: str):
    """Fetch latest data and recompute indicators for a ticker."""
    try:
        rows = upsert_daily(DB, ticker.upper())
        compute_indicators(DB, ticker.upper())
        return {"ok": True, "ticker": ticker.upper(), "rows": rows}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/chart/{ticker}")
def chart(ticker: str, days: int = 252):
    """Return OHLCV + indicators for charting."""
    rows = q(
        """SELECT c.date, c.open, c.high, c.low, c.close, c.volume,
                  i.sma20, i.sma50, i.rsi14, i.macd, i.macd_signal,
                  i.bb_upper, i.bb_mid, i.bb_lower
           FROM candles_daily c
           LEFT JOIN indicators_daily i ON i.ticker = c.ticker AND i.date = c.date
           WHERE c.ticker = ?
           ORDER BY c.date DESC LIMIT ?""",
        [ticker.upper(), days],
    )
    return list(reversed(rows))


@app.get("/summary/{ticker}")
def summary(ticker: str):
    """Return latest price, indicators, and a simple signal."""
    row = q(
        """SELECT c.date, c.close, i.sma20, i.sma50, i.rsi14,
                  i.macd, i.bb_upper, i.bb_lower
           FROM candles_daily c
           LEFT JOIN indicators_daily i ON i.ticker = c.ticker AND i.date = c.date
           WHERE c.ticker = ?
           ORDER BY c.date DESC LIMIT 1""",
        [ticker.upper()],
    )
    if not row:
        raise HTTPException(status_code=404, detail=f"No data for {ticker.upper()}")
    r = row[0]
    signal = "HOLD"
    if r["sma20"] and r["sma50"]:
        signal = "BUY" if r["sma20"] > r["sma50"] else "SELL"
    return {**r, "signal": signal}


class BacktestReq(BaseModel):
    ticker: str
    fee_bps: int = 5
    start: Optional[str] = None
    end: Optional[str] = None


@app.post("/backtest/sma")
def backtest(req: BacktestReq):
    """Run SMA20/50 crossover backtest and persist result."""
    stats = run_sma_backtest(DB, req.ticker.upper(), req.fee_bps, req.start, req.end)
    if "error" in stats:
        raise HTTPException(status_code=400, detail=stats["error"])
    bid = save_backtest(DB, "SMA20>50", req.model_dump(), req.ticker.upper(), stats)
    return {"id": bid, "stats": stats}


@app.get("/backtest/history")
def backtest_history():
    """List all stored backtests."""
    return q("SELECT id, name, ticker, pnl, max_dd, sharpe, trades, win_rate, created_at FROM backtests ORDER BY created_at DESC LIMIT 20")


@app.get("/portfolio")
def portfolio():
    """Return current open positions."""
    pos = positions(DB)
    return pos.to_dict(orient="records")


class TxReq(BaseModel):
    ticker: str
    side: str  # BUY | SELL
    qty: float
    price: float
    fees: float = 0.0


@app.post("/portfolio/tx")
def add_tx(req: TxReq):
    add_transaction(DB, req.ticker.upper(), req.side.upper(), req.qty, req.price, req.fees)
    return {"ok": True}


@app.get("/alerts")
def list_alerts():
    return q("SELECT * FROM alerts WHERE active=1")


@app.get("/watchlist")
def watchlist():
    """Return unique tickers with data in the database."""
    return q("SELECT DISTINCT ticker FROM candles_daily ORDER BY ticker")
