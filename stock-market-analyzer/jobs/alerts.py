# jobs/alerts.py
# Evaluates alert rules (RSI < threshold, close < BB lower) on latest candle.

import sqlite3
import datetime as dt
import os

DB_PATH = os.path.join(os.path.dirname(__file__), "..", "db", "market.db")


def fire_alert(text: str):
    """Alert handler — replace with email / Telegram / webhook in production."""
    timestamp = dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print(f"[ALERT {timestamp}] {text}")


def evaluate_once(db: str = DB_PATH):
    """Check all active alerts against the latest indicator data."""
    con = sqlite3.connect(db)
    cur = con.cursor()

    alerts = cur.execute(
        "SELECT id, ticker, rule, threshold, last_fired FROM alerts WHERE active=1"
    ).fetchall()

    fired = 0
    for (aid, ticker, rule, thr, last) in alerts:
        row = cur.execute(
            """SELECT i.rsi14, i.bb_lower, c.close, c.date
               FROM indicators_daily i
               JOIN candles_daily c ON c.ticker = i.ticker AND c.date = i.date
               WHERE i.ticker = ?
               ORDER BY c.date DESC LIMIT 1""",
            (ticker,),
        ).fetchone()

        if not row:
            continue

        rsi, bb_lower, close, date = row

        triggered = (
            (rule == "RSI_LT" and rsi is not None and rsi < thr)
            or (rule == "CLOSE_LT_BBLOWER" and bb_lower is not None and close < bb_lower)
        )

        if triggered:
            fire_alert(
                f"{ticker} | Rule: {rule} | Date: {date} | "
                f"Close={close:.2f}, RSI={rsi:.1f if rsi else 'N/A'}, BB_Lower={bb_lower:.2f if bb_lower else 'N/A'}"
            )
            cur.execute(
                "UPDATE alerts SET last_fired=? WHERE id=?",
                (dt.datetime.utcnow().isoformat(), aid),
            )
            fired += 1

    con.commit()
    con.close()
    print(f"[Alerts] Evaluated {len(alerts)} rule(s), fired {fired}.")


if __name__ == "__main__":
    evaluate_once()
