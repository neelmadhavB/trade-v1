# Auto Paper Trader — CodeGPT VS Code Step-by-Step Execution Playbook

> **How to use this guide in VS Code with CodeGPT:**
> 1. Ensure `auto_paper_project plan.md` is placed in the root of your `auto-paper-trader/` workspace.
> 2. Open CodeGPT in VS Code (Agent / Composer mode recommended so it can create files and run terminal commands).
> 3. Execute **one Step (chunk) at a time** in strict sequential order.
> 4. **Do not proceed to the next step** until CodeGPT finishes the **Verification Gate** at the bottom of the current step and all checks pass with zero errors.

---

## Step 1: Monorepo Skeleton, Shared Constants & Docker Infrastructure

**Paste this entire prompt into CodeGPT:**

```text
@auto_paper_project plan.md
We are building the "Auto Paper Trader" platform step-by-step. Follow @auto_paper_project plan.md strictly for all naming, tech stack, and architectural standards (Clean Architecture, Repository Pattern, Dependency Injection, SOLID, strict typing).

### TASK FOR STEP 1: Project Skeleton, Shared Constants & Docker Setup
1. Create the complete monorepo folder structure at the workspace root:
   - `ui/`, `backend/`, `jobs/`, `shared/constants/`, `data/reports/`, `docs/`, `docker/`, `scripts/`, `infra/`
   - Inside `backend/`, scaffold: `app/api/`, `app/core/`, `app/models/`, `app/schemas/`, `app/repositories/`, `app/services/`, `app/strategies/`, `alembic/`, and `tests/`.
   - Add `__init__.py` files to all Python packages.
2. Create `shared/constants/indexes.py` containing `VALID_NSE_INDEXES` exactly as specified in @auto_paper_project plan.md.
3. Create `shared/constants/crypto.py` containing `SUPPORTED_CRYPTO` exactly as specified in @auto_paper_project plan.md.
4. Create `shared/constants/timeframes.py` containing supported timeframes (`15m`, `30m`, `1h`, `4h`, `1d`, `2d`, `3d`), timeframe ordering/minutes mapping, and `ENABLED_BY_DEFAULT = True`.
5. Create `.env.example` and `.gitignore` (ignore `.env`, `__pycache__`, `node_modules`, `.venv`, `data/reports/*.xlsx`). Include the `EXTERNAL_DATA_API_KEY` placeholder in `.env.example` (never hardcode secrets in Python/TS files).
6. Create `backend/requirements.txt` (or `pyproject.toml`) with: `fastapi`, `uvicorn[standard]`, `sqlalchemy[asyncio]`, `asyncpg`, `psycopg2-binary`, `alembic`, `pydantic`, `pydantic-settings`, `apscheduler`, `pandas`, `numpy`, `openpyxl`, `loguru`, `pytest`, `pytest-asyncio`, `pytest-cov`, `httpx`, `python-jose[cryptography]`, `passlib[bcrypt]`, `nselib`, `nsepython`, `yfinance`, `ccxt`, `slowapi`.
7. Create `docker/backend.Dockerfile`, `docker/frontend.Dockerfile`, and root `docker-compose.yml` defining `frontend`, `backend`, `postgres`, and `pgadmin` services with proper healthchecks, volume mounts (`./data:/app/data`, `./shared:/app/shared`), and network configuration.

### MANDATORY VERIFICATION GATE (Run & Fix Before Finishing):
1. Run `docker compose config` in the terminal to verify `docker-compose.yml` syntax is valid.
2. Run a Python one-liner verifying `from shared.constants.indexes import VALID_NSE_INDEXES` and `from shared.constants.crypto import SUPPORTED_CRYPTO` import cleanly and match the exact counts (15 indexes, 10 crypto pairs).
3. Confirm every directory from @auto_paper_project plan.md exists and report the verification results.
```

---

## Step 2: Backend Core, Security (JWT/RBAC), Database Models & Alembic Migrations

**Paste this entire prompt into CodeGPT:**

```text
@auto_paper_project plan.md
Proceeding to Step 2 of Auto Paper Trader. Keep all conventions from Step 1 intact.

### TASK FOR STEP 2: Backend Core Config, Security, SQLAlchemy Models & Alembic
1. **`backend/app/core/config.py`**: Implement Pydantic `BaseSettings` loading `DATABASE_URL`, `SECRET_KEY`, `ALGORITHM`, `ACCESS_TOKEN_EXPIRE_MINUTES`, `EXTERNAL_DATA_API_KEY`, `REDIS_URL`, and Risk Defaults (`DEFAULT_RISK_PER_TRADE=0.01`, `DEFAULT_MAX_OPEN_TRADES=5`, `DEFAULT_DAILY_LOSS_LIMIT=0.03`, `DEFAULT_REWARD_RISK_RATIO=2.0`).
2. **`backend/app/core/logging.py`**: Configure **Loguru** structured logging with rotation and interceptors for standard logging/Uvicorn.
3. **`backend/app/core/security.py`**: Implement JWT token creation/verification, password hashing, rate limiting setup (`slowapi`), and Role-Based Access Control (RBAC) dependencies supporting roles: `ADMIN`, `TRADER`, and `VIEWER`. Include a `User` model/auth dependency stub ready for multi-user support.
4. **`backend/app/core/database.py`**: Configure async SQLAlchemy 2.0 engine, `AsyncSessionLocal`, `Base`, and `get_db` FastAPI dependency.
5. **`backend/app/models/`**: Create strongly typed SQLAlchemy ORM models matching every column, enum, foreign key, and index in @auto_paper_project plan.md:
   - `user.py` (`users` table with `ADMIN`, `TRADER`, `VIEWER` roles)
   - `asset.py` (`assets`: `id`, `symbol`, `name`, `asset_type` [`stock`, `index`, `crypto`], `exchange` [`nse`, `crypto`], `is_active`, `created_at`)
   - `candle.py` (`candles`: `id`, `asset_id`, `timeframe`, `timestamp`, `open`, `high`, `low`, `close`, `volume`, `vwap`, `open_interest`, `created_at` + indexes on `asset_id`, `timestamp`, `timeframe` and unique constraint on `(asset_id, timeframe, timestamp)`)
   - `strategy.py` (`strategies`: `id`, `name`, `description`, `minimum_timeframe`, `ideal_timeframe`, `recommended_timeframes`, `enabled`, `created_at`)
   - `signal.py` (`signals`: `id`, `strategy_id`, `asset_id`, `generated_at`, `signal_type` [`BUY`, `SELL`, `EXIT`], `price`, `confidence_score`, `timeframe`, `notes`)
   - `paper_trade.py` (`paper_trades`: `id`, `asset_id`, `strategy_id`, `entry_time`, `entry_price`, `exit_time`, `exit_price`, `quantity`, `stop_loss`, `target`, `trailing_stop`, `status` [`OPEN`, `CLOSED`], `pnl`, `pnl_percent`)
   - `strategy_performance.py` (`strategy_performance`: `id`, `strategy_id`, `trades`, `wins`, `losses`, `win_rate`, `profit_factor`, `sharpe_ratio`, `max_drawdown`, `average_return`)
6. **Alembic Setup (`backend/alembic/`)**: Initialize Alembic configured to read `DATABASE_URL` from `app.core.config.settings` and import all models in `env.py`. Generate the initial migration script.
7. **`scripts/seed.py`**: Create an idempotent async seed script that populates `VALID_NSE_INDEXES`, `SUPPORTED_CRYPTO`, sample NSE stocks (e.g., `RELIANCE`, `TCS`, `HDFCBANK`, `INFY`), all 20 strategies (`ENABLED_BY_DEFAULT = True`), and a default `ADMIN` user.

### MANDATORY VERIFICATION GATE (Run & Fix Before Finishing):
1. Write unit tests in `backend/tests/test_models_and_security.py` testing model instantiation, enum constraints, JWT creation/decoding, and RBAC role enforcement (`ADMIN`, `TRADER`, `VIEWER`).
2. Run `pytest backend/tests/test_models_and_security.py -v` and ensure 100% pass.
3. Verify Alembic offline SQL generation (`alembic upgrade head --sql`) runs cleanly with zero import or metadata errors.
```

---

## Step 3: Pydantic Schemas (DTOs), Repositories & Market Data Provider Service

**Paste this entire prompt into CodeGPT:**

```text
@auto_paper_project plan.md
Proceeding to Step 3 of Auto Paper Trader. Build the data access layer and market data ingestion engine.

### TASK FOR STEP 3: DTOs, Repositories & Market Data Providers
1. **`backend/app/schemas/`**: Create Pydantic v2 request/response schemas (DTOs) with strict input validation for:
   - `asset.py`, `candle.py`, `strategy.py` (including Timeframe Recommendation schema), `signal.py`, `paper_trade.py`, `performance.py`, `backtest.py`, `auth.py`.
2. **`backend/app/repositories/`**: Implement clean, async Repository classes with full CRUD, filtering, and upsert support:
   - `base.py` (Generic typed `BaseRepository[ModelType]`)
   - `asset_repository.py` (get by symbol, filter by type `stock`/`index`/`crypto`, active assets)
   - `candle_repository.py` (bulk upsert deduplicating `(asset_id, timeframe, timestamp)`, fetch latest N candles ordered by timestamp)
   - `strategy_repository.py` (list all, get enabled, toggle `enabled`)
   - `signal_repository.py` (create signal, filter by date/asset/strategy/type, get today's signals)
   - `trade_repository.py` (create trade, get open trades, get closed trades, update stops/exit, calculate daily realized/unrealized loss)
   - `performance_repository.py` (upsert strategy performance metrics)
3. **`backend/app/services/market_data_service.py`**:
   - Implement provider adapters extracting **only** `timestamp`, `open`, `high`, `low`, `close`, `volume` (and optional `vwap`, `open_interest`):
     - **NSE Provider** with automatic fallback order: `nselib` -> `nsepython` -> `yfinance` (handling `.NS` suffix and index mappings cleanly).
     - **Crypto Provider** using `ccxt` (Binance/public OHLCV).
   - Validate requested timeframes against supported timeframes (`15m`, `30m`, `1h`, `4h`, `1d`, `2d`, `3d`).
   - Implement exponential backoff retry logic and Loguru logging on failures and completions.
   - Design provider interfaces cleanly (`BaseMarketDataProvider`) so future broker data feeds can plug in easily.

### MANDATORY VERIFICATION GATE (Run & Fix Before Finishing):
1. Write `backend/tests/test_repositories_and_market_data.py` using mocked provider responses and an in-memory SQLite async session (or test DB) to verify:
   - Candle bulk upsert prevents duplicates on identical `(asset_id, timeframe, timestamp)`.
   - NSE fallback order executes `nselib` -> `nsepython` -> `yfinance` when earlier providers raise exceptions.
   - Only required OHLCV fields are stored.
2. Run `pytest backend/tests/test_repositories_and_market_data.py -v` and confirm all tests pass.
```

---

## Step 4: Strategy Framework, All 20 Trading Strategies & Timeframe Recommendation Engine

**Paste this entire prompt into CodeGPT:**

```text
@auto_paper_project plan.md
Proceeding to Step 4 of Auto Paper Trader. Implement the complete strategy framework, timeframe recommendation engine, and all 20 trading strategies with real quantitative math (Pandas/NumPy).

### TASK FOR STEP 4: Strategy Engine & 20 Strategies
1. **`backend/app/strategies/base.py`**:
   - Define `StrategySignalOutput` dataclass/Pydantic model (`signal_type`: `BUY`/`SELL`/`EXIT`, `price`, `confidence_score` [0.0–1.0], `stop_loss`, `target`, `notes`).
   - Define abstract `BaseStrategy` class requiring:
     - `name`, `category`, `description`
     - `minimum_supported_timeframe`, `ideal_timeframe`, `recommended_timeframes`
     - `enabled_by_default = True`
     - `validate_timeframe(timeframe: str) -> bool`
     - `get_timeframe_recommendation(selected_timeframe: str) -> dict` returning status (`RECOMMENDED`, `SUBOPTIMAL`, `NOT_RECOMMENDED`) and UI message matching @auto_paper_project plan.md (e.g., `✅ SuperTrend Recommended`, `⚠ MACD Performs Better On 30m+`, `❌ Donchian Channel Not Recommended`).
     - `generate_signal(df: pd.DataFrame, timeframe: str) -> Optional[StrategySignalOutput]`
2. **`backend/app/strategies/indicators.py`**: Implement clean, vectorized Pandas/NumPy technical indicator helpers (EMA, SMA, ATR, SuperTrend, MACD, ADX, RSI, Stochastic RSI, ROC, VWAP, Donchian Channels, Bollinger Bands, NR7).
3. **Implement ALL 20 Strategies** (no `TODO` or dummy stubs; each must compute real indicators on OHLCV DataFrames and return valid signals with confidence scores and ATR/swing-based stop-loss & 2:1 target):
   - **Trend Following (`backend/app/strategies/trend.py`):**
     1. `EMA Crossover`
     2. `SMA Crossover`
     3. `SuperTrend`
     4. `MACD Trend`
     5. `ADX Trend`
   - **Momentum (`backend/app/strategies/momentum.py`):**
     6. `RSI Momentum`
     7. `Stochastic RSI`
     8. `Rate of Change`
     9. `Momentum Breakout`
     10. `VWAP Trend`
   - **Breakout (`backend/app/strategies/breakout.py`):**
     11. `Opening Range Breakout`
     12. `Donchian Channel`
     13. `Bollinger Breakout`
     14. `Volume Breakout`
     15. `NR7 Breakout`
   - **Mean Reversion (`backend/app/strategies/mean_reversion.py`):**
     16. `RSI Reversal`
     17. `Bollinger Mean Reversion`
     18. `VWAP Reversion`
   - **Hybrid (`backend/app/strategies/hybrid.py`):**
     19. `EMA + RSI`
     20. `MACD + SuperTrend`
4. **`backend/app/strategies/registry.py`**: Create `StrategyRegistry` auto-registering all 20 strategies, exposing lookup by name, timeframe compatibility evaluation across all strategies, and bulk execution.

### MANDATORY VERIFICATION GATE (Run & Fix Before Finishing):
1. Write `backend/tests/test_strategies.py` that:
   - Asserts `len(StrategyRegistry.get_all()) == 20` and all have `enabled_by_default == True`.
   - Feeds synthetic trending, ranging, and breakout OHLCV DataFrames (100+ candles) into **every single one of the 20 strategies** and verifies they execute without runtime/NaN errors and produce valid `StrategySignalOutput` objects when triggered.
   - Verifies the Timeframe Recommendation Engine outputs the exact expected statuses for `15m` (`SuperTrend` -> Recommended, `MACD Trend` -> Warning `30m+`, `Donchian Channel` -> Not Recommended).
2. Run `pytest backend/tests/test_strategies.py -v` and fix any indicator edge cases until 100% pass.
```

---

## Step 5: Risk Management, Paper Trading Engine, Backtesting Engine & Excel Reporter

**Paste this entire prompt into CodeGPT:**

```text
@auto_paper_project plan.md
Proceeding to Step 5 of Auto Paper Trader. Build the core simulation, risk, backtesting, and Excel reporting services.

### TASK FOR STEP 5: Paper Trader, Risk Engine, Backtester & Excel Export
1. **`backend/app/services/risk_manager.py`**:
   - Enforce per-strategy and portfolio risk controls:
     - Position Size calculation based on `risk_per_trade` (default `1%`) and stop-loss distance.
     - `max_open_trades` check (default `5`).
     - `daily_loss_limit` circuit breaker (default `3%`).
     - `stop_loss`, `target` (default `2:1` Reward:Risk), and dynamic `trailing_stop` calculation.
   - Define `BaseBrokerAdapter` and `BaseNotifier` abstract interfaces in `backend/app/services/extensibility.py` (with `PaperBrokerAdapter` and `LogNotifier` default implementations) so real brokers (Zerodha Kite, Angel One, Upstox, Binance) and alerts (Telegram, Email, WhatsApp) can be added later without touching engine logic.
2. **`backend/app/services/paper_trading_service.py`**:
   - Process unprocessed `BUY` / `SELL` / `EXIT` signals.
   - Open paper trades (enforcing RiskManager rules).
   - Evaluate open trades on latest candle prices: update trailing stops, close trades hitting `stop_loss`, `trailing_stop`, `target`, or `EXIT` signals, and compute `pnl` and `pnl_percent`.
   - Log all trade creations and closures via Loguru.
3. **`backend/app/services/performance_service.py`**:
   - Aggregate closed `paper_trades` per strategy and update `strategy_performance` (`trades`, `wins`, `losses`, `win_rate`, `profit_factor`, `sharpe_ratio`, `max_drawdown`, `average_return`).
4. **`backend/app/services/backtest_engine.py`**:
   - Support: Single Asset Backtest, Portfolio Backtest, Strategy Comparison, Historical Replay, and Walk Forward Analysis.
   - Compute and return all 13 required metrics: `Net Profit`, `ROI`, `CAGR`, `Win Rate`, `Profit Factor`, `Sharpe Ratio`, `Sortino Ratio`, `Maximum Drawdown`, `Average Trade`, `Largest Win`, `Largest Loss`, `Consecutive Wins`, `Consecutive Losses`, plus equity curve, drawdown curve, and trade list.
5. **`backend/app/services/excel_report_service.py`**:
   - Use `OpenPyXL` to generate `data/reports/YYYY-MM-DD.xlsx` with styled headers and auto-fitted column widths across the exact 3 worksheets defined in @auto_paper_project plan.md:
     - Worksheet 1 (`Signals`): `Time`, `Asset`, `Strategy`, `Signal`, `Price`, `Confidence`, `Timeframe`
     - Worksheet 2 (`Paper Trades`): `Entry Time`, `Exit Time`, `Asset`, `Strategy`, `Entry`, `Exit`, `Quantity`, `PnL`, `PnL %`
     - Worksheet 3 (`Strategy Performance`): `Strategy`, `Trades`, `Wins`, `Losses`, `Win Rate`, `Profit Factor`, `Drawdown`, `Sharpe Ratio`

### MANDATORY VERIFICATION GATE (Run & Fix Before Finishing):
1. Write `backend/tests/test_engines.py` testing:
   - Risk Manager blocking a 6th trade when `max_open_trades=5` and halting trading when `daily_loss_limit=3%` is breached.
   - Paper Trading lifecycle: opening a trade, ratcheting trailing stop on favorable price movement, closing on target/stop hit, and accurate PnL calculation.
   - Backtesting Engine returning all 13 metrics and valid equity/drawdown series on sample OHLCV data.
   - Excel Report Service generating a temporary `.xlsx` workbook and verifying all 3 worksheet names and exact column headers using `openpyxl.load_workbook`.
2. Run `pytest backend/tests/test_engines.py -v` and ensure all tests pass.
```

---

## Step 6: FastAPI REST Endpoints & APScheduler Automated Jobs

**Paste this entire prompt into CodeGPT:**

```text
@auto_paper_project plan.md
Proceeding to Step 6 of Auto Paper Trader. Wire up the FastAPI REST API layer and scheduled background jobs.

### TASK FOR STEP 6: REST API Endpoints & Scheduled Jobs
1. **`backend/app/api/routes/`**: Create modular FastAPI routers with JWT/RBAC protection, dependency injection, rate limiting, and Loguru API call logging:
   - `auth.py`: `POST /api/auth/login`, `GET /api/auth/me`
   - `assets.py`:
     - `GET /api/assets`
     - `GET /api/assets/indexes`
     - `GET /api/assets/crypto`
   - `candles.py`:
     - `GET /api/candles` (query params: `symbol` or `asset_id`, `timeframe`, `limit`, `start`, `end`)
     - `GET /api/candles/latest`
   - `strategies.py`:
     - `GET /api/strategies` (include timeframe recommendation helper query param `timeframe`)
     - `PUT /api/strategies/{id}/enable` (`TRADER` or `ADMIN`)
     - `PUT /api/strategies/{id}/disable` (`TRADER` or `ADMIN`)
   - `signals.py`:
     - `GET /api/signals` (filter, sort, search pagination)
     - `POST /api/signals/run` (`TRADER` or `ADMIN` — triggers signal generation cycle)
     - `GET /api/signals/today`
   - `trades.py`:
     - `GET /api/trades`
     - `GET /api/trades/open`
     - `GET /api/trades/closed`
     - `POST /api/trades/run` (`TRADER` or `ADMIN` — triggers paper trading cycle)
   - `analytics.py`:
     - `GET /api/performance`
     - `GET /api/dashboard` (Today's Signals count, Open Trades count, Win Rate, Daily PnL, Top Performing Strategy, Recent Trades, Asset Heatmap data)
     - `GET /api/backtest` (and `POST /api/backtest` supporting full backtest/walk-forward/comparison params)
2. **`backend/app/main.py`**: Assemble the FastAPI app, CORS middleware, global exception handlers, lifespan startup/shutdown hooks, and healthcheck endpoint `GET /api/health`.
3. **`jobs/scheduler.py` & `jobs/tasks.py`**:
   - Implement APScheduler jobs with Loguru logging (`Job Start`, `Job Completion`, `Exceptions`):
     - `fetch_market_data_job`: Runs every `15 minutes`.
     - `generate_signals_job`: Runs every `15 minutes` (after data ingestion).
     - `paper_trading_job`: Runs every signal cycle.
     - `performance_calculation_job`: Updates `strategy_performance`.
     - `daily_excel_export_job`: Runs daily to export `data/reports/YYYY-MM-DD.xlsx`.
   - Ensure jobs can run both inside the backend lifespan (configurable via env flag) and as a standalone worker (`python -m jobs.scheduler`).

### MANDATORY VERIFICATION GATE (Run & Fix Before Finishing):
1. Write `backend/tests/test_api.py` using FastAPI `TestClient` / `AsyncClient` testing all endpoints listed in @auto_paper_project plan.md (`/api/assets`, `/api/assets/indexes`, `/api/assets/crypto`, `/api/candles`, `/api/candles/latest`, `/api/strategies`, `/api/strategies/{id}/enable`, `/api/strategies/{id}/disable`, `/api/signals`, `/api/signals/run`, `/api/signals/today`, `/api/trades`, `/api/trades/open`, `/api/trades/closed`, `/api/trades/run`, `/api/performance`, `/api/dashboard`, `/api/backtest`), including RBAC rejection for `VIEWER` on `PUT`/`POST` mutation routes.
2. Run the full backend test suite with coverage:
   `pytest backend/tests --cov=backend/app --cov-report=term-missing`
3. Verify total test coverage is **>= 80%** and all tests pass.
```

---

## Step 7: React + Vite + TypeScript + Material UI Frontend (`ui/`)

**Paste this entire prompt into CodeGPT:**

```text
@auto_paper_project plan.md
Proceeding to Step 7 of Auto Paper Trader. Build the complete frontend application inside `ui/`.

### TASK FOR STEP 7: Frontend Application (`ui/`)
1. **Project Setup (`ui/`):**
   - Initialize Vite + React + TypeScript (`strict: true`).
   - Install `@mui/material`, `@mui/icons-material`, `@emotion/react`, `@emotion/styled`, `@tanstack/react-query`, `react-router-dom`, `axios`, `recharts`, `react-hook-form`, `zod`, `@hookform/resolvers`.
   - Configure `ui/src/config/env.ts` (Vite env config for `VITE_API_BASE_URL`) and `ui/src/api/client.ts` (Axios instance with JWT interceptor and typed API service modules).
   - Create a sleek, responsive dark/light trading theme (`ui/src/theme.ts`) and persistent navigation layout (`Sidebar` + `Topbar` with manual "Run Signals" & "Run Paper Trades" action triggers and role badge).
2. **Reusable Recharts Components (`ui/src/components/charts/`):**
   - `CandlestickChart.tsx` (OHLC Candlestick visualization)
   - `EquityCurveChart.tsx`
   - `PnlCurveChart.tsx`
   - `DrawdownCurveChart.tsx`
   - `StrategyComparisonChart.tsx`
   - `WinLossDistributionChart.tsx`
3. **Pages (`ui/src/pages/`):**
   - **`LoginPage.tsx`**: JWT authentication form validated with React Hook Form + Zod.
   - **`DashboardPage.tsx`**: Displays Today's Signals, Open Trades, Win Rate, Daily PnL, Top Performing Strategy KPI cards, Recent Trades table, and Asset Heatmap.
   - **`SignalsPage.tsx`**: Filterable (asset, strategy, signal type, timeframe), sortable, searchable table with CSV/Excel download export.
   - **`MarketDataPage.tsx`**: Tabs for Indexes, Stocks, and Crypto, timeframe selector (`15m`–`3d`), interactive `CandlestickChart`, and OHLC data table.
   - **`StrategiesPage.tsx`**: Interactive Timeframe Selector at the top that dynamically updates every strategy's recommendation badge (`✅ Recommended`, `⚠ Performs Better On X+`, `❌ Not Recommended`), plus Enabled toggle switch, Ideal/Supported Timeframes, Win Rate, and Performance metrics.
   - **`PaperTradingPage.tsx`**: Open Positions table (with live PnL, stop-loss, trailing stop, target), Closed Positions table, PnL Summary cards, and `PnlCurveChart`.
   - **`BacktestingPage.tsx`**: Form validated with React Hook Form + Zod (`Strategy`, `Asset`, `Date Range`, `Timeframe`, mode) rendering `EquityCurveChart`, `DrawdownCurveChart`, all 13 metrics (Maximum Drawdown, Sharpe Ratio, Sortino, CAGR, Net Profit, etc.), `WinLossDistributionChart`, and Trade List.

### MANDATORY VERIFICATION GATE (Run & Fix Before Finishing):
1. Run `npm install` inside `ui/`.
2. Run `npm run typecheck` (or `npx tsc --noEmit`) inside `ui/` and fix any TypeScript type errors.
3. Run `npm run build` inside `ui/` to verify the Vite production bundle compiles cleanly with zero errors.
```

---

## Step 8: End-to-End Integration, Docker Verification & Final Audit

**Paste this entire prompt into CodeGPT:**

```text
@auto_paper_project plan.md
Proceeding to Step 8 (Final Verification & Integration Audit) of Auto Paper Trader.

### TASK FOR STEP 8: End-to-End Integration & Documentation
1. Update `docs/architecture.md` with system data-flow diagrams (Ingestion -> Strategy Engine -> Signal Store -> Risk & Paper Trader -> Analytics & Excel Report) and API reference notes.
2. Verify `docker-compose.yml` wires `frontend` (`ui/`), `backend` (`backend/` + `jobs/` + `shared/`), `postgres`, and `pgadmin` seamlessly, including running Alembic migrations and `scripts/seed.py` automatically on backend container startup.
3. Perform a complete audit against every checklist item in @auto_paper_project plan.md:
   - Confirm no live broker order execution exists anywhere in the codebase.
   - Confirm PostgreSQL is the sole primary data store and Excel is only written to `data/reports/YYYY-MM-DD.xlsx`.
   - Confirm all 15 NSE Indexes, 10 Crypto pairs, 7 Timeframes, 20 Strategies, 13 Backtest Metrics, 3 Excel Worksheets, and 3 RBAC Roles (`ADMIN`, `TRADER`, `VIEWER`) are implemented and wired end-to-end.

### MANDATORY VERIFICATION GATE (Run & Fix Before Finishing):
1. Run full backend test suite with coverage report:
   `pytest backend/tests --cov=backend/app --cov-report=term-missing`
   Confirm all tests pass and coverage is **>= 80%**.
2. Run frontend production build (`cd ui && npm run build`) and confirm exit code `0`.
3. Validate `docker compose config` and provide a concise final summary of how to launch the stack with `docker compose up --build`.
```