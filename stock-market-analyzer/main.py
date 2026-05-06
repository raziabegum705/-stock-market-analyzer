#!/usr/bin/env python3
"""
main.py — Stock Market Data Analyzer
======================================
Run this script to:
  1. Initialize the database
  2. Ingest stock data for a default watchlist
  3. Compute technical indicators
  4. Run a sample backtest
  5. Print a quick summary report

To start the API server separately, run:
    uvicorn api.app:app --reload --port 8000

To open the dashboard, open frontend/index.html in your browser.
"""

import os
import sys

# Allow relative imports from project root
sys.path.insert(0, os.path.dirname(__file__))

from db.init_db import init_db
from src.ingest import upsert_daily
from src.indicators import compute_indicators
from src.backtest import run_sma_backtest, save_backtest

DB = os.path.join(os.path.dirname(__file__), "db", "market.db")

DEFAULT_WATCHLIST = ["AAPL", "MSFT", "GOOGL"]


def run_pipeline(tickers=None):
    tickers = tickers or DEFAULT_WATCHLIST
    print("\n" + "="*60)
    print("  Stock Market Data Analyzer — Pipeline")
    print("="*60)

    # Step 1: Initialize DB
    print("\n[1/4] Initializing database …")
    init_db()

    # Step 2: Ingest data
    print("\n[2/4] Ingesting stock data …")
    for t in tickers:
        try:
            upsert_daily(DB, t)
        except Exception as e:
            print(f"  [!] Skipping {t}: {e}")

    # Step 3: Compute indicators
    print("\n[3/4] Computing indicators …")
    for t in tickers:
        try:
            compute_indicators(DB, t)
        except Exception as e:
            print(f"  [!] Indicator error for {t}: {e}")

    # Step 4: Run backtest + print report
    print("\n[4/4] Running SMA backtest …")
    print("\n" + "-"*60)
    print(f"  {'Ticker':<8} {'PnL%':>7} {'Sharpe':>8} {'MaxDD%':>8} {'Trades':>7} {'Win%':>7}")
    print("-"*60)
    for t in tickers:
        try:
            stats = run_sma_backtest(DB, t)
            if "error" in stats:
                print(f"  {t:<8} {stats['error']}")
                continue
            save_backtest(DB, "SMA20>50", {"ticker": t, "fee_bps": 5}, t, stats)
            print(
                f"  {t:<8} "
                f"{stats['pnl']*100:>7.1f} "
                f"{stats['sharpe']:>8.2f} "
                f"{stats['max_dd']*100:>8.1f} "
                f"{stats['trades']:>7} "
                f"{stats['win_rate']*100:>7.1f}"
            )
        except Exception as e:
            print(f"  {t:<8} ERROR: {e}")

    print("-"*60)
    print("\n✅ Pipeline complete!")
    print("\nNext steps:")
    print("  → Start API:       uvicorn api.app:app --reload --port 8000")
    print("  → Open dashboard:  frontend/index.html  (in browser)")
    print("  → Explore Swagger: http://localhost:8000/docs")
    print()


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Stock Market Data Analyzer Pipeline")
    parser.add_argument("--tickers", nargs="+", default=DEFAULT_WATCHLIST, help="Ticker symbols to analyze")
    args = parser.parse_args()
    run_pipeline(args.tickers)
