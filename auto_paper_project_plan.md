# Auto Paper Trader — Master System Specification & Production Architecture Plan

> **Strict Execution Policy:** This platform is exclusively for algorithmic learning, backtesting, and simulated paper trading. **No real broker order execution is permitted.**

---

## 1. Objective & Core Scope

Build a permanent, **$0/month production-ready**, full-stack algorithmic paper trading platform named **Auto Paper Trader** supporting:
- **Asset Classes:** NSE Stocks (`.NS`), NSE Indexes (15 major indexes), and Cryptocurrency pairs (`-USD` / `USDT` pairs).
- **Quantitative Engine:** Built-in technical strategies across Trend Following, Momentum, Breakout, Mean Reversion, and Hybrid categories with a Timeframe Recommendation Engine.
- **Simulated Execution:** Paper trading with realistic `0.1%` slippage, commission modeling (NSE statutory charges vs. Crypto bps), trailing stops, and strict risk guardrails.
- **Zero-Cost Stateless Resilience:**
  - **Hosting:** Cloudflare Pages (React/Vite UI) + Render Free Web Service (`uvicorn --workers 1`) + Cloudflare R2 (10-year cold Parquet archive) + Turso Free Tier (5 GB libSQL operational state).
  - **External Bar-Aligned Scheduling:** `cron-job.org` invoking `POST /api/cron/tick` at `:00:08, :15:08, :30:08, :45:08` with `X-Cron-Secret` and Turso-persisted `last_evaluated_bar_ts` watermarks.
  - **Production Guardrails (`backend/app/core/guardrails.py`):** Market-isolated risk pools (`NSE_BSE` vs. `CRYPTO`), Global Kill-Switch (`algo_active`), `15:15 IST` intraday auto-square-off, exponential-backoff DB retries (`with_db_retry`), and post-trade failure attribution (`trade_analysis`).
  - **Dual-Stream Off-Site Backups (`backend/app/services/gdrive_backup.py`):** Daily automated Google Drive + local staging exports separating **Market/Tick OHLCV Data** (`.csv.gz`) from **User Paper-Trade Ledgers** (`.json.gz`).

---

## 2. Monorepo Architecture

```text
trade-v1/
├── ui/                          # React + Vite + TypeScript + Tailwind/MUI frontend (Cloudflare Pages)
├── backend/                     # FastAPI + SQLAlchemy Async + Pydantic v2 API (Render Free)
│   ├── app/
│   │   ├── api/
│   │   │   ├── cron.py          # /api/cron/tick, /api/admin/system-config, /api/admin/backup-drive
│   │   │   ├── market.py        # /api/market/sync, /api/market/candles, /api/market/symbols
│   │   │   ├── portfolios.py    # /api/portfolios, orders, trades, mark-to-market
│   │   │   └── strategies.py    # /api/strategies, backtest, tournament, scanner, run-active
│   │   ├── core/
│   │   │   ├── database.py      # Async SQLAlchemy engine (Turso libSQL / SQLite)
│   │   │   └── guardrails.py    # SystemConfig, TradeAnalysis, kill-switch, 15:15 IST square-off, retries
│   │   ├── models/              # SQLAlchemy ORM models (portfolios, positions, orders, trades, candles)
│   │   ├── repositories/        # Database access layer
│   │   └── services/
│   │       └── gdrive_backup.py # Two-stream Google Drive + local backups/ archival service
│   └── requirements.txt
├── shared/
│   └── constants/
│       ├── keys.py              # Canonical EnvKey enum & local vault loader (keys.txt / .env)
│       ├── indexes.py           # VALID_NSE_INDEXES + Yahoo Finance ^NSE* symbol mappings
│       ├── crypto.py            # SUPPORTED_CRYPTO pairs
│       └── timeframes.py        # Supported timeframes (15m, 30m, 1h, 4h, 1d, 2d, 3d)
├── backups/                     # Gitignored local staging (market_data/*.csv.gz, user_ledger/*.json.gz)
├── render.yaml                  # Render Free Web Service deployment blueprint (--workers 1)
├── auto_paper_project_plan.md   # Master architecture specification
├── GUIDE.md                     # Account registration, URLs, API keys & deployment walkthrough
├── ARCHITECTURE_AND_DEPLOYMENT.md # Concise production stack & environment reference
├── README.md                    # Project overview & quick start
└── keys.txt                     # Gitignored local credentials vault
```

---

## 3. Technology Stack & $0/Month Infrastructure

| Layer | Technology / Provider | Free Allowance & Operational Role |
| :--- | :--- | :--- |
| **Frontend (`ui/`)** | React, Vite, TypeScript, Recharts on **Cloudflare Pages** | Unlimited static requests, unmetered edge bandwidth, automatic GitHub builds. |
| **Backend (`backend/`)** | Python 3.11+, FastAPI, SQLAlchemy 2.0 Async, Pandas, NumPy on **Render Free** | 750 free instance hrs/mo (`--workers 1`), no credit card required; wakes cleanly on external cron ticks. |
| **Scheduler** | **cron-job.org** (`POST /api/cron/tick`) | Free forever (down to 1-min intervals); pings `:00:08, :15:08, :30:08, :45:08` with `X-Cron-Secret`. |
| **Hot Operational DB** | **Turso Free Tier** (`libsql://` via `sqlalchemy-libsql`) | 5 GB storage, 500M row reads/mo, 10M row writes/mo, zero idle pause; holds state + rolling 90-day candles. |
| **Cold 10-Yr Archive** | **Cloudflare R2 Free Tier** | 10 GB/mo storage, $0 egress; stores immutable `>90-day` Parquet partitions for long backtests. |
| **Off-Site Backups** | **Google Drive API** (`gdrive_backup.py`) | Daily `16:00 IST` dual-stream snapshots (`market_candles_*.csv.gz` + `user_papertrade_*.json.gz`). |
| **Market Data Feeds** | `yfinance` / `nselib` / `ccxt` (Public OHLCV) | Authentic historical and intraday bars (`15m`–`3d`) with zero paid data subscriptions. |

---

## 4. Relational Database Schema (Turso libSQL / SQLite / Postgres Compatible)

### 4.1 `system_config` (Market-Isolated Risk Guardrails & Kill-Switch)
- `id`: Integer PK
- `market_context`: `VARCHAR(20)` Unique (`NSE_BSE` or `CRYPTO`)
- `algo_active`: `BOOLEAN` (Default `True` — Global Kill-Switch per market)
- `max_trades_per_day`: `INTEGER` (Default `5` for `NSE_BSE`, `8` for `CRYPTO`)
- `max_capital_per_trade_pct`: `FLOAT` (Default `5.0` -> 5% per-trade allocation ceiling)
- `base_capital_limit`: `FLOAT` (Default `100000.0` INR for `NSE_BSE`, `10000.0` USD for `CRYPTO`)
- `updated_at`: `TIMESTAMP` (UTC)

### 4.2 `trade_analysis` (Post-Trade Attribution & Audit Log)
- `id`: Integer PK
- `trade_id`: Integer Indexed (FK reference to closed trade)
- `symbol`: `VARCHAR(50)`
- `market_context`: `VARCHAR(20)` (`NSE_BSE` or `CRYPTO`)
- `signal_type`: `VARCHAR(100)`
- `error_category`: `VARCHAR(50)` (`Profitable_Execution`, `Slippage`, `Tight_SL`, `Logic_Flaw`, `Volatility`)
- `why_taken`: `TEXT`
- `failure_reason`: `TEXT`
- `lessons_learned`: `TEXT`
- `created_at`: `TIMESTAMP` (UTC)

### 4.3 Core Trading & Market Tables
- **`portfolios`:** Multi-currency paper accounts (INR for NSE, USD for Crypto), cash balances, and equity tracking.
- **`positions`:** Open holdings per symbol, average entry price, quantity, stop-loss, and take-profit levels (auto-flattened at `15:15–15:29 IST` for intraday NSE).
- **`orders` & `trades`:** Simulated fills with `0.1%` slippage, market-specific fees, realized PnL, and strategy tags.
- **`candles`:** Normalized OHLCV bars (`15m`, `30m`, `1h`, `4h`, `1d`, `2d`, `3d`) with unique composite key `(symbol, timeframe, timestamp)` to guarantee idempotent upserts across closed-market hours.
- **`strategy_configs` & `backtest_runs`:** Active bot parameters, `last_evaluated_bar_ts` monotonic watermarks, and 13-metric historical backtest results.

---

## 5. Production Guardrails, Cron Execution & Backup Endpoints

- **Health & Scheduler Telemetry:**
  - `GET /health` -> Returns service status and `LAST_TICK_STATE` (`last_tick_at`, `status`, `last_summary`).
- **Kill-Switch & Risk Controls:**
  - `GET /api/admin/system-config` -> Inspect `NSE_BSE` and `CRYPTO` limits + scheduler state.
  - `PATCH /api/admin/system-config/{market_context}` -> Toggle `algo_active` (`true`/`false`) or update `max_trades_per_day`, `max_capital_per_trade_pct`, and `base_capital_limit`.
- **Bar-Aligned Cron Execution:**
  - `POST /api/cron/tick` (Header: `X-Cron-Secret`) -> Verifies secret, checks `algo_active`, gates NSE execution to `09:15–15:35 IST (Mon–Fri)` while running Crypto `24/7`, executes `15:15–15:29 IST` intraday NSE square-off, and triggers daily `16:00 IST` backups.
- **Two-Stream Google Drive Backups:**
  - `POST /api/admin/backup-drive` -> Manually triggers both backup streams immediately (`market_candles_YYYYMMDD_HHMM.csv.gz` and `user_papertrade_YYYYMMDD_HHMM.json.gz`).