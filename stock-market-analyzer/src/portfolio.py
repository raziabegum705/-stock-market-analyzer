# src/portfolio.py
# Portfolio position tracking from transaction history.

import sqlite3
import pandas as pd
import os

DB_PATH = os.path.join(os.path.dirname(__file__), "..", "db", "market.db")


def positions(db: str = DB_PATH) -> pd.DataFrame:
    """Aggregate portfolio transactions into current open positions."""
    con = sqlite3.connect(db)
    tx = pd.read_sql_query(
        "SELECT * FROM portfolio_tx ORDER BY ts", con, parse_dates=["ts"]
    )
    con.close()

    if tx.empty:
        return pd.DataFrame(columns=["ticker", "qty", "avg_cost"])

    tx["signed_qty"] = tx["qty"].where(tx["side"] == "BUY", -tx["qty"])

    pos = (
        tx.groupby("ticker", as_index=False)
        .agg(qty=("signed_qty", "sum"), avg_cost=("price", "mean"))
    )
    return pos[pos["qty"] != 0].reset_index(drop=True)


def add_transaction(db: str, ticker: str, side: str, qty: float, price: float, fees: float = 0.0):
    """Add a BUY or SELL transaction to the portfolio."""
    import uuid, datetime as dt
    con = sqlite3.connect(db)
    con.execute(
        "INSERT INTO portfolio_tx (id, ticker, ts, side, qty, price, fees) VALUES (?,?,?,?,?,?,?)",
        (str(uuid.uuid4()), ticker, dt.datetime.utcnow().isoformat(), side, qty, price, fees),
    )
    con.commit()
    con.close()


if __name__ == "__main__":
    df = positions()
    print(df)
