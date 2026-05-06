# 📈 Stock Market Data Analyzer

> **⚠️ Disclaimer:** This project is for **educational purposes only** and does not constitute financial advice. Past performance does not guarantee future results.

A full-stack, industry-grade stock market analysis system built with **Python + FastAPI + Chart.js**. Fetches real market data, computes technical indicators, backtests strategies, and visualizes everything in a clean light-theme dashboard.

---

## 🚀 Features

| Feature | Details |
|---|---|
| **Data Ingestion** | Fetches daily OHLCV via `yfinance` (Yahoo Finance) |
| **Technical Indicators** | SMA 20/50, RSI 14, MACD, Bollinger Bands |
| **Vectorized Backtest** | SMA crossover strategy with fees, Sharpe, MaxDD |
| **REST API** | FastAPI with auto-generated Swagger docs |
| **Dashboard** | Light-theme, single-file HTML with live charts |
| **Alert System** | RSI < threshold, Close < BB Lower rules |
| **Portfolio Tracking** | Manual BUY/SELL transaction history |

---

## 🗂 Folder Structure

```
stock-market-analyzer/
│
├── api/
│   └── app.py              ← FastAPI application (all endpoints)
│
├── db/
│   ├── schema.sql          ← SQLite database schema
│   └── init_db.py          ← Database initialization script
│
├── frontend/
│   └── index.html          ← Dashboard (open in browser — light theme)
│
├── jobs/
│   └── alerts.py           ← Alert evaluation job
│
├── src/
│   ├── ingest.py           ← Yahoo Finance data fetcher
│   ├── indicators.py       ← SMA, RSI, MACD, Bollinger Bands
│   ├── backtest.py         ← Vectorized SMA crossover backtest
│   └── portfolio.py        ← Portfolio position tracker
│
├── data/                   ← (Optional) CSV fallback data
├── outputs/                ← Generated charts and reports
│
├── main.py                 ← Run full pipeline (ingest → indicators → backtest)
├── requirements.txt        ← Python dependencies
├── .gitignore
└── README.md
```

---

## ⚙️ Tech Stack

- **Python 3.11+**
- **yfinance** — Yahoo Finance market data
- **pandas / numpy** — Data manipulation and math
- **ta** — Technical analysis indicators
- **FastAPI + uvicorn** — REST API backend
- **SQLite** — Lightweight local database
- **Chart.js** — Frontend charting library
- **pydantic** — Data validation

---

## 🖥️ How to Run in VS Code

### Step 1 — Clone or Download the Project

```bash
# If cloned from GitHub:
git clone https://github.com/YOUR_USERNAME/stock-market-analyzer.git
cd stock-market-analyzer
```

### Step 2 — Open in VS Code

```bash
code .
```

### Step 3 — Create a Virtual Environment

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS / Linux
python3 -m venv venv
source venv/bin/activate
```

### Step 4 — Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 5 — Run the Pipeline (Ingest + Indicators + Backtest)

```bash
python main.py
```

Expected output:
```
============================================================
  Stock Market Data Analyzer — Pipeline
============================================================

[1/4] Initializing database …
[DB] Initialized: db/market.db

[2/4] Ingesting stock data …
[Ingest] Fetching AAPL from 2018-01-01 to 2025-...
[Ingest] Upserted 1800 rows for AAPL
...

[3/4] Computing indicators …
[Indicators] Computed 1751 rows for AAPL
...

[4/4] Running SMA backtest …
------------------------------------------------------------
  Ticker     PnL%   Sharpe   MaxDD%  Trades    Win%
------------------------------------------------------------
  AAPL       142.3     1.21    -28.4      24    54.2
  MSFT       198.7     1.45    -22.1      22    59.1
  GOOGL       89.4     0.97    -33.2      26    50.0
------------------------------------------------------------

✅ Pipeline complete!
```

### Step 6 — Start the API Server

Open a **new terminal** in VS Code (`` Ctrl+` ``):

```bash
uvicorn api.app:app --reload --port 8000
```

API will be running at: `http://localhost:8000`
Swagger docs at: `http://localhost:8000/docs`

### Step 7 — Open the Dashboard

Open `frontend/index.html` in your browser:
- **Right-click** → Open with Live Server (VS Code extension)
- Or drag and drop the file into any browser

The dashboard connects to your local API at `localhost:8000`.

---

## 📡 API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/` | Health check |
| `POST` | `/refresh/{ticker}` | Fetch & compute indicators |
| `GET` | `/chart/{ticker}?days=252` | OHLCV + indicators for charting |
| `GET` | `/summary/{ticker}` | Latest price, RSI, signal |
| `POST` | `/backtest/sma` | Run SMA crossover backtest |
| `GET` | `/backtest/history` | List stored backtests |
| `GET` | `/portfolio` | Current positions |
| `GET` | `/alerts` | Active alert rules |
| `GET` | `/watchlist` | All tracked tickers |

---

## 🐙 How to Push to GitHub

### Step 1 — Create a GitHub Repository

1. Go to [github.com](https://github.com) → Click **New Repository**
2. Name: `stock-market-analyzer`
3. Description: `Python stock market data analyzer with FastAPI backend and Chart.js dashboard`
4. Set to **Public**
5. **Do NOT** initialize with README (you already have one)
6. Click **Create Repository**

### Step 2 — Initialize Git & Push

```bash
# Inside your project folder
git init
git add .
git commit -m "feat: initial project — ingest, indicators, backtest, FastAPI, dashboard"

# Connect to your GitHub repo
git remote add origin https://github.com/YOUR_USERNAME/stock-market-analyzer.git
git branch -M main
git push -u origin main
```

### Step 3 — Recommended Commit Strategy (Day-by-day proof)

```bash
# Day 1 — Setup
git commit -m "chore: project setup, venv, requirements.txt"

# Day 2 — Data ingestion
git commit -m "feat: yfinance ingestion, SQLite schema, upsert logic"

# Day 3 — Indicators
git commit -m "feat: SMA20/50, RSI14, MACD, Bollinger Bands"

# Day 4 — Backtest
git commit -m "feat: vectorized SMA crossover backtest with Sharpe & MaxDD"

# Day 5 — API + Dashboard
git commit -m "feat: FastAPI endpoints, light-theme Chart.js dashboard"

# Day 6 — Polish
git commit -m "docs: README, .gitignore, interview prep, final cleanup"
```

### Step 4 — Recommended GitHub Tags

```
python  pandas  yfinance  fastapi  stock-market  technical-analysis
backtesting  data-analysis  finance  sqlite  chart-js
```

---

## 📊 Sample Output

After running `python main.py` and opening the dashboard:

- **KPI Cards**: Live close price, period return, 52W high/low, SMA20, RSI14
- **Price Chart**: Close + SMA20 (green) + SMA50 (amber)
- **RSI Chart**: Momentum oscillator (overbought > 70, oversold < 30)
- **MACD Chart**: MACD line + signal line
- **Volume Chart**: Daily bar chart
- **Backtest Card**: PnL%, Sharpe, MaxDD%, trades, win rate + equity curve
- **OHLCV Table**: Last 15 sessions with all indicators

---

## 📚 Learning Outcomes

- Building a modular Python data pipeline
- Using `yfinance` to fetch real market data
- Computing technical indicators with the `ta` library
- Vectorized backtesting with pandas/numpy
- Designing a REST API with FastAPI
- Building interactive charts with Chart.js
- SQLite database design for time-series data
- Git workflow and GitHub proof of work

---

## 🎯 Interview Prep

**Q: Explain your project.**
> I built a Python stock market analyzer that ingests daily OHLCV data from Yahoo Finance, computes technical indicators (SMA, RSI, MACD, Bollinger Bands), backtests a crossover strategy, and exposes everything through a FastAPI backend with a Chart.js dashboard. The system uses SQLite for persistence and follows a modular design so data providers can be swapped easily.

**Q: What is a moving average and why did you use it?**
> A moving average smooths price data over a period (e.g., 20 or 50 days) to reduce noise and reveal trend direction. I used SMA20 vs SMA50 crossovers to generate buy/sell signals in the backtest.

**Q: What is RSI?**
> Relative Strength Index (RSI) is a momentum oscillator between 0–100. Above 70 suggests overbought conditions; below 30 suggests oversold. It helps identify potential reversal points.

**Q: How does your backtest work?**
> It uses a vectorized approach with pandas. When SMA20 crosses above SMA50, the strategy goes long (enters position). Returns are computed daily, transaction costs are deducted per trade (5 bps), and metrics like Sharpe ratio and max drawdown are calculated from the equity curve.

---

*⚠️ This project is for educational purposes only. Not financial advice.*
