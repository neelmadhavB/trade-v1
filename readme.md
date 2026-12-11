# 📈 Auto Paper Trader

[![Python 3.11+](https://img.shields.io/badge/Python-3.11%2B-blue.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.110%2B-009688.svg)](https://fastapi.tiangolo.com/)
[![React](https://img.shields.io/badge/React-18%2B-61DAFB.svg)](https://react.dev/)
[![TypeScript](https://img.shields.io/badge/TypeScript-5%2B-3178C6.svg)](https://www.typescriptlang.org/)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-15%2B-336791.svg)](https://www.postgresql.org/)
[![Docker](https://img.shields.io/badge/Docker-Compose-2496ED.svg)](https://www.docker.com/)

**Auto Paper Trader** is a full-stack algorithmic paper-trading, quantitative signal-generation, and backtesting platform built for **NSE Stocks**, **NSE Indexes**, and **Cryptocurrency** markets.

> ⚠️ **Disclaimer:** This software is strictly for educational, research, and simulated paper-trading purposes. **No live broker order execution is performed.**

---

## ✨ Key Features

- **Multi-Asset Live Market Ingestion:** Fetches authentic OHLCV data across 15 major NSE Indexes (`NIFTY 50`, `NIFTY BANK`, etc.), NSE Equities (`nselib` → `nsepython` → `yfinance`), and Top 10 Cryptocurrency pairs (`ccxt`).
- **20 Built-In Quantitative Strategies:** Covers Trend Following, Momentum, Breakout, Mean Reversion, and Hybrid categories—all toggleable at runtime.
- **Smart Timeframe Recommendation Engine:** Evaluates strategy compatibility across 7 timeframes (`15m`, `30m`, `1h`, `4h`, `1d`, `2d`, `3d`) and warns users when a selected timeframe is suboptimal.
- **Market-Isolated Risk & Paper Trading Engine:**
  - Independent risk budgets and `asyncio.Lock` concurrency mutexes for `NSE` and `CRYPTO` markets
  - Global Master Kill-Switch (`algo_active`) accessible right from the UI header
  - Configurable position sizing (`1%` default risk per trade), max open trades (`5` per market), daily loss circuit breakers (`3%`), `2:1` reward-to-risk targets, dynamic trailing stop-losses, `0.1%` simulated slippage, and `15:15 IST` intraday NSE auto-square-off
- **Comprehensive Backtesting Engine:** Supports single-asset, portfolio, strategy comparison, historical replay, and walk-forward analysis with 13 institutional metrics (Sharpe, Sortino, CAGR, Max Drawdown, Profit Factor, etc.).
- **Automated IST Workers & Daily Excel Export:** Background 15-minute data/signal/trade loops (`Asia/Kolkata`) plus end-of-day multi-sheet Excel reporting (`data/reports/YYYY-MM-DD.xlsx`).
- **Interactive Trading Dashboard:** Material UI & Recharts frontend with live KPIs, candlestick charts, equity/drawdown curves, asset heatmaps, and Role-Based Access Control (`ADMIN`, `TRADER`, `VIEWER`).

---

## 🏗️ Architecture & Monorepo Structure

Built with **Clean Architecture**, **Repository Pattern**, **Tenacity DB Circuit Breakers**, and **SOLID principles**:

```text
auto-paper-trader/
├── ui/                     # React + Vite + TypeScript + Material UI frontend
├── backend/                # FastAPI + SQLAlchemy + Alembic REST API & core engines
│   ├── app/
│   │   ├── api/            # Versioned REST route controllers & RBAC dependencies
│   │   ├── core/           # Centralized config, JWT security, Tenacity DB resilience, Loguru
│   │   ├── models/         # PostgreSQL SQLAlchemy ORM models
│   │   ├── schemas/        # Pydantic v2 validation DTOs
│   │   ├── repositories/   # Database data-access layer
│   │   ├── services/       # Paper Trader, Atomic Risk Manager, Backtester, Excel Exporter
│   │   └── strategies/     # BaseStrategy framework & 20 strategy implementations
│   ├── alembic/            # Database schema migrations
│   └── tests/              # Pytest unit, integration, strategy & API test suites
├── jobs/                   # APScheduler background workers (Asia/Kolkata)
├── shared/                 # Cross-service constants (NSE indexes + Yahoo maps, crypto pairs, timeframes)
├── data/                   # Generated daily Excel reports (data/reports/YYYY-MM-DD.xlsx)
├── docs/                   # System architecture & project planning docs
├── docker/                 # Dockerfiles for frontend & backend
├── scripts/                # Database seeding & maintenance scripts
├── infra/                  # Deployment & cloud infrastructure templates
└── docker-compose.yml      # Multi-container orchestration
```

---

## 🛠️ Tech Stack

| Layer | Technologies |
| :--- | :--- |
| **Frontend** | React, Vite, TypeScript, Material UI (MUI), TanStack Query, React Router, Axios, Recharts, React Hook Form, Zod |
| **Backend** | Python 3.11+, FastAPI, SQLAlchemy (Async), Alembic, Pydantic v2, APScheduler, Pandas, NumPy, OpenPyXL, Tenacity, Loguru |
| **Database** | PostgreSQL (Single Source of Truth — local, Docker, Neon, or Supabase), Redis (Optional Caching/Rate Limiting) |
| **Market Data** | **NSE:** `nselib` → `nsepython` → `yfinance` (fallback & intraday) · **Crypto:** `ccxt` |
| **Testing & Ops** | Pytest (`>=80%` coverage target), Docker, Docker Compose, pgAdmin |

---

## 📊 Supported Strategies (20 Built-In)

| Category | Strategies |
| :--- | :--- |
| **Trend Following** | `EMA Crossover`, `SMA Crossover`, `SuperTrend`, `MACD Trend`, `ADX Trend` |
| **Momentum** | `RSI Momentum`, `Stochastic RSI`, `Rate of Change`, `Momentum Breakout`, `VWAP Trend` |
| **Breakout** | `Opening Range Breakout`, `Donchian Channel`, `Bollinger Breakout`, `Volume Breakout`, `NR7 Breakout` |
| **Mean Reversion** | `RSI Reversal`, `Bollinger Mean Reversion`, `VWAP Reversion` |
| **Hybrid** | `EMA + RSI`, `MACD + SuperTrend` |

---

## 🚀 Quick Start (Docker)

### 1. Clone & Configure Environment
```bash
git clone https://github.com/<your-username>/auto-paper-trader.git
cd auto-paper-trader
cp .env.example .env
```
Update `.env` with your PostgreSQL connection string (`DATABASE_URL`), JWT `SECRET_KEY`, and any optional market data API keys.

### 2. Launch All Services
```bash
docker compose up --build -d
```

### 3. Access the Platform
- **Web Dashboard (Frontend):** `http://localhost:5173`
- **Interactive API Docs (Swagger):** `http://localhost:8000/docs`
- **pgAdmin Database UI:** `http://localhost:5050`

---

## 💻 Local Development Setup

### Backend Setup
```bash
cd backend
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
pip install -r requirements.txt

# Run database migrations & seed initial assets/strategies
alembic upgrade head
python -m scripts.seed

# Start FastAPI server
uvicorn app.main:app --reload --port 8000
```

### Frontend Setup
```bash
cd ui
npm install
npm run dev
```

### Running Tests
```bash
pytest backend/tests --cov=backend/app --cov-report=term-missing
```

---

## 🔌 Core API Endpoints

| Domain | Endpoints |
| :--- | :--- |
| **System Control** | `GET /api/config` · `PATCH /api/config/kill-switch` |
| **Assets** | `GET /api/assets` · `GET /api/assets/indexes` · `GET /api/assets/crypto` |
| **Market Data** | `GET /api/candles` · `GET /api/candles/latest` |
| **Strategies** | `GET /api/strategies` · `PUT /api/strategies/{id}/enable` · `PUT /api/strategies/{id}/disable` |
| **Signals** | `GET /api/signals` · `POST /api/signals/run` · `GET /api/signals/today` |
| **Paper Trading** | `GET /api/trades` · `GET /api/trades/open` · `GET /api/trades/closed` · `POST /api/trades/run` |
| **Analytics** | `GET /api/performance` · `GET /api/dashboard` · `GET /api/backtest` |

---

## 📄 Daily Excel Reporting

At the close of each trading cycle, the reporting worker generates a formatted Excel workbook at `data/reports/YYYY-MM-DD.xlsx` containing three worksheets:
1. **`Signals`** — Timestamp, Asset, Strategy, Signal (`BUY`/`SELL`/`EXIT`), Price, Confidence Score, Timeframe
2. **`Paper Trades`** — Entry/Exit Timestamps, Asset, Strategy, Entry/Exit Prices, Quantity, Realized PnL, PnL %
3. **`Strategy Performance`** — Strategy Name, Total Trades, Wins, Losses, Win Rate, Profit Factor, Max Drawdown, Sharpe Ratio

---

## 🗺️ Roadmap & Extensibility

The codebase includes decoupled interfaces (`BaseBrokerAdapter`, `BaseNotifier`) ready for future expansion:
- [ ] Live Broker Adapters (Zerodha Kite, Angel One, Upstox, Binance)
- [ ] Real-Time Alert Dispatchers (Telegram, Email, WhatsApp)
- [ ] AI-Driven Strategy Ranking & Multi-Asset Portfolio Optimizer
- [ ] Cloud VM / Container Deployment Templates

---

## 📜 License

This project is licensed under the MIT License. See the [LICENSE](LICENSE) file for details.