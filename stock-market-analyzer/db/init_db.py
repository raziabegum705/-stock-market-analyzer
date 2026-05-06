# db/init_db.py
# Initializes the SQLite database from schema.sql

import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(__file__), "market.db")
SCHEMA_PATH = os.path.join(os.path.dirname(__file__), "schema.sql")


def init_db():
    con = sqlite3.connect(DB_PATH)
    with open(SCHEMA_PATH, "r") as f:
        con.executescript(f.read())
    con.commit()
    con.close()
    print(f"[DB] Initialized: {DB_PATH}")


if __name__ == "__main__":
    init_db()
