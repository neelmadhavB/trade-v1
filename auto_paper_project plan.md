# Auto Paper Trader — Master System Specification & Architecture Plan

> **Strict Execution Policy:** This platform is exclusively for algorithmic learning, backtesting, and simulated paper trading. **No real broker order execution is permitted.**

---

## 1. Objective & Core Scope

Build a production-ready, full-stack algorithmic paper trading platform named **Auto Paper Trader** supporting:
- **Asset Classes:** NSE Stocks, NSE Indexes (15 major indexes), and Cryptocurrency pairs (Top 10 USDT pairs)
- **Quantitative Engine:** 20 built-in technical strategies across 5 categories with a Timeframe Recommendation Engine
- **Simulated Execution:** Paper trading with realistic `0.1%` slippage, commission modeling, trailing stops, and risk guardrails
- **Resilience & Concurrency:** Market-isolated risk pools (`NSE` vs. `CRYPTO`), atomic `asyncio.Lock` mutexes, Tenacity DB circuit breakers, and a global kill-switch (`algo_active`)
- **Analytics & Reporting:** Multi-mode backtesting engine (13 metrics), interactive Recharts UI, and automated daily multi-sheet Excel reporting (`data/reports/YYYY-MM-DD.xlsx`)

---

## 2. Monorepo Architecture

```text
auto-paper-trader/
├── ui/                     # React + Vite + TypeScript + Material UI frontend
├── backend/                # FastAPI + SQLAlchemy + Alembic REST API & core engines
│   ├── app/
│   │   ├── api/            # Route controllers, JWT/RBAC dependencies & rate limiting
│   │   ├── core/           # Config (Pydantic BaseSettings), security, logging, DB circuit breaker
│   │   ├── models/         # SQLAlchemy ORM models
│   │   ├── schemas/        # Pydantic v2 request/response DTOs
│   │   ├── repositories/   # Database access layer (Repository Pattern)
│   │   ├── services/       # Paper Trader, Risk Manager, Backtester, Excel Reporter
│   │   └── strategies/     # BaseStrategy interface, indicators & 20 strategies
│   ├── alembic/            # Database schema migrations
│   └── tests/              # Pytest unit, integration, strategy, API & backtest suites
├── jobs/                   # APScheduler background workers (Asia/Kolkata IST)
├── shared/                 # Cross-service constants & enums
│   └── constants/
│       ├── indexes.py      # VALID_NSE_INDEXES + Yahoo Finance ^NSE* symbol mappings
│       ├── crypto.py       # SUPPORTED_CRYPTO
│       └── timeframes.py   # Supported timeframes & ENABLED_BY_DEFAULT = True
├── data/
│   └── reports/            # Daily generated Excel workbooks (YYYY-MM-DD.xlsx)
├── docs/                   # Architecture & API documentation
├── docker/                 # Dockerfiles for frontend & backend
├── scripts/                # Seed scripts & maintenance utilities
├── infra/                  # Cloud deployment & IaC templates
└── docker-compose.yml      # Multi-container orchestration
```

---

## 3. Technology Stack

- **Frontend (`ui/`):** React, Vite, TypeScript (`strict: true`), Material UI (MUI), TanStack Query, React Router, Axios, Recharts, React Hook Form, Zod, Vite Environment Config
- **Backend (`backend/`):** Python 3.11+, FastAPI, SQLAlchemy (Async 2.0), Alembic, Pydantic v2, APScheduler, Pandas, NumPy, OpenPyXL, Tenacity (DB retries), Loguru, Pytest
- **Database:** PostgreSQL (Primary Source of Truth — supports local Postgres, Docker Postgres, Neon, or Supabase) with Tenacity exponential-backoff retries and local SQLite emergency fallback cache. **Never use Excel as primary storage.**
- **Market Data Providers (Authentic Live Data Only — No Synthetic/Mock Generators):**
  - **NSE Daily (`1d`+):** `nselib` → `nsepython` → `yfinance` (fallback)
  - **NSE Intraday (`15m`, `30m`, `1h`, `4h`):** `yfinance` using `.NS` stock suffixes and `^NSE*` index tickers
  - **Crypto (All Timeframes):** `ccxt` (`binance` public OHLCV)

---

## 4. Database Schema (PostgreSQL)

### 4.1 `system_config`
- `id`: Serial / UUID (PK)
- `market_context`: `VARCHAR(20)` Unique (`NSE`, `CRYPTO`)
- `algo_active`: `BOOLEAN` (Default `True` — Global Kill-Switch)
- `max_open_trades`: `INTEGER` (Default `5` per market context)
- `risk_per_trade_pct`: `NUMERIC(5,4)` (Default `0.0100` -> `1%`)
- `daily_loss_limit_pct`: `NUMERIC(5,4)` (Default `0.0300` -> `3%`)
- `reward_risk_ratio`: `NUMERIC(5,2)` (Default `2.00` -> `2:1`)
- `base_capital`: `NUMERIC(14,2)` (Default `100000.00`)
- `slippage_pct`: `NUMERIC(5,4)` (Default `0.0010` -> `0.1%`)
- `updated_at`: `TIMESTAMP`

### 4.2 `assets`
- `id`: Serial / UUID (PK)
- `symbol`: `VARCHAR` (Unique, Indexed)
- `name`: `VARCHAR`
- `asset_type`: `ENUM` (`stock`, `index`, `crypto`)
- `exchange`: `ENUM` (`nse`, `crypto`)
- `is_active`: `BOOLEAN` (Default `True`)
- `created_at`: `TIMESTAMP`

### 4.3 `candles`
- `id`: BigSerial (PK)
- `asset_id`: FK → `assets.id`
- `timeframe`: `VARCHAR` (`15m`, `30m`, `1h`, `4h`, `1d`, `2d`, `3d`)
- `timestamp`: `TIMESTAMP`
- `open`, `high`, `low`, `close`, `volume`: `NUMERIC` (Required)
- `vwap`, `open_interest`: `NUMERIC` (Optional)
- `created_at`: `TIMESTAMP`
- **Indexes & Constraints:** Indexed on `asset_id`, `timestamp`, `timeframe`; Unique constraint on `(asset_id, timeframe, timestamp)` to prevent duplicates.

### 4.4 `strategies`
- `id`: Serial / UUID (PK)
- `name`: `VARCHAR` (Unique)
- `category`: `VARCHAR` (`Trend Following`, `Momentum`, `Breakout`, `Mean Reversion`, `Hybrid`)
- `description`: `TEXT`
- `minimum_timeframe`: `VARCHAR`
- `ideal_timeframe`: `VARCHAR`
- `recommended_timeframes`: `JSONB`
- `enabled`: `BOOLEAN` (Default `True` via `ENABLED_BY_DEFAULT = True`)
- `created_at`: `TIMESTAMP`

### 4.5 `signals`
- `id`: Serial / UUID (PK)
- `strategy_id`: FK → `strategies.id`
- `asset_id`: FK → `assets.id`
- `generated_at`: `TIMESTAMP`
- `signal_type`: `ENUM` (`BUY`, `SELL`, `EXIT`)
- `price`: `NUMERIC`
- `confidence_score`: `FLOAT`
- `timeframe`: `VARCHAR`
- `notes`: `TEXT`

### 4.6 `paper_trades`
- `id`: Serial / UUID (PK)
- `asset_id`: FK → `assets.id`
- `strategy_id`: FK → `strategies.id`
- `market_context`: `VARCHAR(20)` (`NSE` or `CRYPTO`)
- `timeframe`: `VARCHAR`
- `entry_time`: `TIMESTAMP`
- `entry_price`: `NUMERIC` (Includes `0.1%` simulated slippage)
- `exit_time`: `TIMESTAMP` (Nullable)
- `exit_price`: `NUMERIC` (Nullable)
- `quantity`: `NUMERIC`
- `stop_loss`: `NUMERIC`
- `target`: `NUMERIC`
- `trailing_stop`: `NUMERIC`
- `commission`: `NUMERIC` (Default `0.0`)
- `status`: `ENUM` (`OPEN`, `CLOSED`)
- `pnl`: `NUMERIC`
- `pnl_percent`: `FLOAT`
- `error_category`: `VARCHAR` (Optional post-trade tag: `Volatility`, `Slippage`, `Tight_SL`, `Logic_Flaw`)

### 4.7 `strategy_performance`
- `id`: Serial / UUID (PK)
- `strategy_id`: FK → `strategies.id` (Unique)
- `trades`, `wins`, `losses`: `INTEGER`
- `win_rate`, `profit_factor`, `sharpe_ratio`, `max_drawdown`, `average_return`: `FLOAT`

---

## 5. Assets, Timeframes & Strategies

### 5.1 Supported Assets (`shared/constants/`)
- **NSE Indexes (`shared/constants/indexes.py`):** `NIFTY 50`, `NIFTY NEXT 50`, `NIFTY BANK`, `NIFTY FINANCIAL SERVICES`, `NIFTY MIDCAP 100`, `NIFTY SMALLCAP 100`, `NIFTY IT`, `NIFTY FMCG`, `NIFTY AUTO`, `NIFTY PHARMA`, `NIFTY ENERGY`, `NIFTY PSU BANK`, `NIFTY METAL`, `NIFTY REALTY`, `NIFTY INFRA` (plus Yahoo ticker map `^NSEI`, `^NSEBANK`, etc.).
- **Crypto Assets (`shared/constants/crypto.py`):** `BTCUSDT`, `ETHUSDT`, `BNBUSDT`, `SOLUSDT`, `XRPUSDT`, `DOGEUSDT`, `ADAUSDT`, `AVAXUSDT`, `LINKUSDT`, `MATICUSDT`.

### 5.2 Supported Timeframes
`15m`, `30m`, `1h`, `4h`, `1d`, `2d`, `3d`.

### 5.3 All 20 Built-In Strategies (`ENABLED_BY_DEFAULT = True`)
1. **Trend Following:** `EMA Crossover`, `SMA Crossover`, `SuperTrend`, `MACD Trend`, `ADX Trend`
2. **Momentum:** `RSI Momentum`, `Stochastic RSI`, `Rate of Change`, `Momentum Breakout`, `VWAP Trend`
3. **Breakout:** `Opening Range Breakout`, `Donchian Channel`, `Bollinger Breakout`, `Volume Breakout`, `NR7 Breakout`
4. **Mean Reversion:** `RSI Reversal`, `Bollinger Mean Reversion`, `VWAP Reversion`
5. **Hybrid:** `EMA + RSI`, `MACD + SuperTrend`

### 5.4 Timeframe Recommendation Engine
Each strategy defines `minimum_supported_timeframe`, `ideal_timeframe`, and `recommended_timeframes`.
- Example (`15m` selected):
  - `✅ SuperTrend Recommended`
  - `✅ EMA Crossover Recommended`
  - `⚠ MACD Performs Better On 30m+`
  - `❌ Donchian Channel Not Recommended`

---

## 6. Risk Management, Execution Safeguards & Scheduled Jobs

- **Global Kill-Switch (`algo_active`):** Master toggle in DB/UI; when `False`, all signal generation and trade entries are immediately suppressed.
- **Atomic Concurrency Locks (`asyncio.Lock`):** Separate locks for `NSE` and `CRYPTO` prevent parallel strategy signals from breaching `max_open_trades` (`5` per market) or `daily_loss_limit` (`3%` per market).
- **Realistic Fill Modeling:** Applies `0.1%` simulated slippage (`price * 1.001` on `BUY`, `price * 0.999` on `SELL`) and fee deductions.
- **APScheduler Jobs (`timezone="Asia/Kolkata"`):**
  - **Every 15m:** Fetch Market Data → Generate Signals → Run Paper Trading Cycle.
  - **15:15 IST Daily (Mon–Fri):** Intraday NSE Auto-Square Off (liquidates open intraday `NSE` trades on `15m`/`30m`/`1h` timeframes).
  - **Post-Trade / Periodic:** Recalculate `strategy_performance`.
  - **Daily EOD:** Export `data/reports/YYYY-MM-DD.xlsx` with 3 worksheets (`Signals`, `Paper Trades`, `Strategy Performance`).

---

## 7. Backtesting Engine

Supports **Single Asset Backtest**, **Portfolio Backtest**, **Strategy Comparison**, **Historical Replay**, and **Walk Forward Analysis**, outputting all 13 metrics:
`Net Profit`, `ROI`, `CAGR`, `Win Rate`, `Profit Factor`, `Sharpe Ratio`, `Sortino Ratio`, `Maximum Drawdown`, `Average Trade`, `Largest Win`, `Largest Loss`, `Consecutive Wins`, `Consecutive Losses`.

---

## 8. REST API & Frontend Pages

- **API Endpoints:**
  - Config/Control: `GET /api/config`, `PATCH /api/config/kill-switch`
  - Assets: `GET /api/assets`, `GET /api/assets/indexes`, `GET /api/assets/crypto`
  - Market Data: `GET /api/candles`, `GET /api/candles/latest`
  - Strategies: `GET /api/strategies`, `PUT /api/strategies/{id}/enable`, `PUT /api/strategies/{id}/disable`
  - Signals: `GET /api/signals`, `POST /api/signals/run`, `GET /api/signals/today`
  - Paper Trading: `GET /api/trades`, `GET /api/trades/open`, `GET /api/trades/closed`, `POST /api/trades/run`
  - Analytics: `GET /api/performance`, `GET /api/dashboard`, `GET /api/backtest`
- **Frontend Pages (`ui/`):** `Dashboard` (with Global Kill-Switch toggle & Asset Heatmap), `Signals`, `Market Data`, `Strategies`, `Paper Trading`, `Backtesting`.
- **Recharts Visualizations:** `Candlestick`, `Equity Curve`, `PnL Curve`, `Drawdown Curve`, `Strategy Comparison`, `Win/Loss Distribution`.
- **Security & Quality:** JWT Auth, RBAC (`ADMIN`, `TRADER`, `VIEWER`), Loguru logging, Pytest (`>=80%` coverage), and extensible `BaseBrokerAdapter` / `BaseNotifier` hooks.