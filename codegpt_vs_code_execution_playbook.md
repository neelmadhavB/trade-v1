# Auto Paper Trader — CodeGPT VS Code Execution Playbook

> **How to use this guide in VS Code with CodeGPT:**
> 1. Ensure `auto_paper_project_plan.md`, `README.md`, `GUIDE.md`, `keys.txt` (gitignored), and `shared/constants/keys.py` are placed in your `auto-paper-trader/` workspace.
> 2. Open CodeGPT in VS Code (Agent / Composer mode recommended so it can create files and run terminal commands).
> 3. Execute **one Step (chunk) at a time** in strict sequential order.
> 4. **Do not proceed to the next step** until CodeGPT finishes the **Verification Gate** at the bottom of the current step and all checks pass with zero errors.

---

## Safe & Free Ways to Store Credentials and Keys

Before running CodeGPT, follow these free, zero-cost practices to protect `keys.txt` and `.env`:

1. **Local Gitignored Files (`.env` + `keys.txt`):**
   - Keep `keys.txt` and `.env` strictly in your local workspace root and ensure both are listed in `.gitignore`. CodeGPT and Python load keys indirectly via `shared/constants/keys.py` (`EnvKey` + `load_keys_from_vault`) so no secret string ever enters source code or Git history.
2. **Free Cloud Secret Managers (for Deployment & CI/CD):**
   - **GitHub Repository Secrets (Free):** Go to your private GitHub repo → **Settings → Secrets and variables → Actions** to store `DATABASE_URL`, `JWT_SECRET_KEY`, and `EXTERNAL_DATA_API_KEY` encrypted at rest for automated tests/deployments.
   - **Infisical or Doppler Free Tier (Free Secret Sync):** Both offer free developer tiers that store `.env` secrets encrypted in the cloud and inject them directly into your local terminal (`doppler run -- uvicorn ...`) or cloud VM without storing plaintext files on disk.
   - **Hugging Face Space Secrets / Oracle Cloud `.env`:** When deploying to Hugging Face Spaces, paste keys into **Settings → Variables and secrets**; on an Oracle Cloud VM, restrict file permissions via `chmod 600 .env`.
3. **Free Personal Password Manager Backup:**
   - Save a backup copy of `keys.txt` inside **Bitwarden** (free tier, unlimited Secure Notes, end-to-end encrypted) so you never lose your Neon/Supabase DB password or SSH keys if your PC resets.

---

## Step 1: Monorepo Skeleton, Shared Constants & Docker Infrastructure

**Paste this entire prompt into CodeGPT:**

```
@auto_paper_project_plan.md @GUIDE.md
We are building the "Auto Paper Trader" platform step-by-step. Follow @auto_paper_project_plan.md strictly for all naming, tech stack, and architectural standards (Clean Architecture, Repository Pattern, Dependency Injection, SOLID, strict typing).

### TASK FOR STEP 1: Project Skeleton, Shared Constants & Docker Setup
1. Verify and populate the monorepo folder structure at the workspace root:
   - `ui/`, `backend/`, `jobs/`, `shared/constants/`, `data/reports/`, `docs/`, `docker/`, `scripts/`, `infra/`
   - Inside `backend/`, scaffold: `app/api/`, `app/core/`, `app/models/`, `app/schemas/`, `app/repositories/`, `app/services/`, `app/strategies/`, `alembic/`, and `tests/`.
   - Add `__init__.py` files to all Python packages (`shared/`, `shared/constants/`, `jobs/`, and all `backend/app/` subpackages).
2. Verify `shared/constants/keys.py` exists (do not overwrite it if already present; ensure it exports `EnvKey`, `REQUIRED_PRODUCTION_KEYS`, `load_keys_from_vault`, and `get_key`).
3. Create `shared/constants/indexes.py` containing `VALID_NSE_INDEXES` (all 15 indexes from @auto_paper_project_plan.md) AND `NSE_INDEX_YAHOO_MAP` mapping each index name to its Yahoo Finance ticker (e.g., `"NIFTY 50": "^NSEI"`, `"NIFTY BANK": "^NSEBANK"`, etc.).
4. Create `shared/constants/crypto.py` containing `SUPPORTED_CRYPTO` (all 10 pairs from @auto_paper_project_plan.md).
5. Create `shared/constants/timeframes.py` containing supported timeframes (`15m`, `30m`, `1h`, `4h`, `1d`, `2d`, `3d`), timeframe ordering/minutes mapping, and `ENABLED_BY_DEFAULT = True`.
6. Create `.env.example` and update `.gitignore` (must ignore `.env`, `keys.txt`, `__pycache__`, `node_modules`, `.venv`, `data/reports/*.xlsx`, `data/*.db`). Reference canonical key names from `shared/constants/keys.py` (`EnvKey`) in `.env.example`. **Never read, print, or hardcode actual secret values from `keys.txt` into source files or `.env.example`.**
7. Create `backend/requirements.txt` with: `fastapi`, `uvicorn[standard]`, `sqlalchemy[asyncio]`, `asyncpg`, `aiosqlite`, `psycopg2-binary`, `alembic`, `pydantic`, `pydantic-settings`, `apscheduler`, `pandas`, `numpy`, `openpyxl`, `tenacity`, `loguru`, `pytest`, `pytest-asyncio`, `pytest-cov`, `httpx`, `python-jose[cryptography]`, `passlib[bcrypt]`, `nselib`, `nsepython`, `yfinance`, `ccxt`, `slowapi`.
8. Create `docker/backend.Dockerfile`, `docker/frontend.Dockerfile`, and root `docker-compose.yml` defining `frontend`, `backend`, `postgres`, and `pgadmin` services with proper healthchecks, named volume for Postgres (`postgres_data:/var/lib/postgresql/data`), bind mounts (`./data:/app/data`, `./shared:/app/shared`), and network configuration.

### MANDATORY VERIFICATION GATE (Run & Fix Before Finishing):
1. Run `docker compose config` in the terminal (or validate YAML structure if Docker CLI isn't installed yet) to verify `docker-compose.yml` syntax is valid.
2. Run a Python one-liner verifying `from shared.constants.keys import EnvKey, get_key`, `from shared.constants.indexes import VALID_NSE_INDEXES, NSE_INDEX_YAHOO_MAP`, and `from shared.constants.crypto import SUPPORTED_CRYPTO` import cleanly and match exact counts (15 indexes, 10 crypto pairs).
3. Verify `.gitignore` includes both `.env` and `keys.txt`, and confirm every directory from @auto_paper_project_plan.md exists.
```

---

## Step 2: Backend Core, DB Circuit Breaker, Security (JWT/RBAC), Models & Alembic

**Paste this entire prompt into CodeGPT:**

```
@auto_paper_project_plan.md @GUIDE.md
Proceeding to Step 2 of Auto Paper Trader. Keep all conventions from Step 1 intact.

### TASK FOR STEP 2: Backend Core Config, DB Resilience, Security, SQLAlchemy Models & Alembic
1. **`backend/app/core/config.py`**:
   - Import `EnvKey`, `load_keys_from_vault` from `shared.constants.keys`.
   - Call `load_keys_from_vault("keys.txt", override=False)` prior to instantiating Pydantic `BaseSettings` so local development seamlessly picks up `.env` or `keys.txt` without exposing secrets in code.
   - Map `DATABASE_URL` (supporting Neon/Supabase `postgresql+asyncpg://...?ssl=require` and local SQLite), `FALLBACK_SQLITE_URL` (`sqlite+aiosqlite:///./data/fallback_cache.db`), `JWT_SECRET_KEY`, `JWT_ALGORITHM`, `ACCESS_TOKEN_EXPIRE_MINUTES`, `EXTERNAL_DATA_API_KEY`, `REDIS_URL`, `SCHEDULER_TIMEZONE="Asia/Kolkata"`, and Risk Defaults (`DEFAULT_RISK_PER_TRADE=0.01`, `DEFAULT_MAX_OPEN_TRADES=5`, `DEFAULT_DAILY_LOSS_LIMIT=0.03`, `DEFAULT_REWARD_RISK_RATIO=2.0`, `DEFAULT_SLIPPAGE_PCT=0.001`).
2. **`backend/app/core/logging.py`**: Configure **Loguru** structured logging with rotation and interceptors for standard logging/Uvicorn (masking sensitive credentials in logs).
3. **`backend/app/core/security.py`**: Implement JWT token creation/verification, password hashing, rate limiting setup (`slowapi`), and Role-Based Access Control (RBAC) dependencies supporting roles: `ADMIN`, `TRADER`, and `VIEWER`.
4. **`backend/app/core/database.py`**: Configure async SQLAlchemy 2.0 engine (handling SSL query parameters cleanly for Neon/Supabase `asyncpg` as well as `aiosqlite`), `AsyncSessionLocal`, `Base`, `get_db` dependency, and a **Tenacity** retry decorator (`@db_retry`) with exponential backoff to handle transient cloud PostgreSQL timeouts gracefully.
5. **`backend/app/models/`**: Create strongly typed SQLAlchemy ORM models matching every column, enum, foreign key, and index in @auto_paper_project_plan.md:
   - `system_config.py` (`system_config`: `id`, `market_context` [`NSE`, `CRYPTO`], `algo_active` [Global Kill-Switch, default `True`], `max_open_trades`, `risk_per_trade_pct`, `daily_loss_limit_pct`, `reward_risk_ratio`, `base_capital`, `slippage_pct`, `updated_at`)
   - `user.py` (`users` table with `ADMIN`, `TRADER`, `VIEWER` roles)
   - `asset.py` (`assets`: `id`, `symbol`, `name`, `asset_type` [`stock`, `index`, `crypto`], `exchange` [`nse`, `crypto`], `is_active`, `created_at`)
   - `candle.py` (`candles`: `id`, `asset_id`, `timeframe`, `timestamp`, `open`, `high`, `low`, `close`, `volume`, `vwap`, `open_interest`, `created_at` + indexes on `asset_id`, `timestamp`, `timeframe` and unique constraint on `(asset_id, timeframe, timestamp)`)
   - `strategy.py` (`strategies`: `id`, `name`, `category`, `description`, `minimum_timeframe`, `ideal_timeframe`, `recommended_timeframes`, `enabled`, `created_at`)
   - `signal.py` (`signals`: `id`, `strategy_id`, `asset_id`, `generated_at`, `signal_type` [`BUY`, `SELL`, `EXIT`], `price`, `confidence_score`, `timeframe`, `notes`)
   - `paper_trade.py` (`paper_trades`: `id`, `asset_id`, `strategy_id`, `market_context`, `timeframe`, `entry_time`, `entry_price`, `exit_time`, `exit_price`, `quantity`, `stop_loss`, `target`, `trailing_stop`, `commission`, `status` [`OPEN`, `CLOSED`], `pnl`, `pnl_percent`, `error_category`)
   - `strategy_performance.py` (`strategy_performance`: `id`, `strategy_id`, `trades`, `wins`, `losses`, `win_rate`, `profit_factor`, `sharpe_ratio`, `max_drawdown`, `average_return`)
6. **Alembic Setup (`backend/alembic/`)**: Initialize Alembic configured to read `DATABASE_URL` from `app.core.config.settings` and import all models in `env.py`. Generate the initial migration script.
7. **`scripts/seed.py`**: Create an idempotent async seed script that populates `system_config` rows for `NSE` and `CRYPTO` (`algo_active=True`), `VALID_NSE_INDEXES`, `SUPPORTED_CRYPTO`, sample NSE stocks (`RELIANCE`, `TCS`, `HDFCBANK`, `INFY`), all 20 strategies (`ENABLED_BY_DEFAULT = True`), and a default `ADMIN` user reading `DEFAULT_ADMIN_EMAIL` and `DEFAULT_ADMIN_PASSWORD` via `shared.constants.keys.get_key`.

### MANDATORY VERIFICATION GATE (Run & Fix Before Finishing):
1. Write unit tests in `backend/tests/test_models_and_security.py` testing model instantiation (including `system_config` kill-switch), enum constraints, JWT creation/decoding, `EnvKey` config loading, and RBAC role enforcement (`ADMIN`, `TRADER`, `VIEWER`).
2. Run `pytest backend/tests/test_models_and_security.py -v` and ensure 100% pass.
3. Verify Alembic offline SQL generation (`cd backend && alembic upgrade head --sql`) runs cleanly with zero import or metadata errors.
```

---

## Step 3: Pydantic Schemas (DTOs), Repositories & Authentic Market Data Providers

**Paste this entire prompt into CodeGPT:**

```
@auto_paper_project_plan.md
Proceeding to Step 3 of Auto Paper Trader. Build the data access layer and authentic live market data ingestion engine.

### TASK FOR STEP 3: DTOs, Repositories & Real Market Data Providers
1. **`backend/app/schemas/`**: Create Pydantic v2 request/response schemas (DTOs) with strict input validation for:
   - `config.py` (SystemConfig & Kill-Switch toggle DTOs), `asset.py`, `candle.py`, `strategy.py` (including Timeframe Recommendation schema), `signal.py`, `paper_trade.py`, `performance.py`, `backtest.py`, `auth.py`.
2. **`backend/app/repositories/`**: Implement clean, async Repository classes wrapped with `@db_retry` resilience, full CRUD, filtering, and upsert support:
   - `base.py` (Generic typed `BaseRepository[ModelType]`)
   - `config_repository.py` (get config by `market_context`, toggle `algo_active` global kill-switch)
   - `asset_repository.py` (get by symbol, filter by type `stock`/`index`/`crypto`, active assets)
   - `candle_repository.py` (bulk upsert deduplicating `(asset_id, timeframe, timestamp)`, fetch latest N candles ordered by timestamp)
   - `strategy_repository.py` (list all, get enabled, toggle `enabled`)
   - `signal_repository.py` (create signal, filter by date/asset/strategy/type, get today's signals)
   - `trade_repository.py` (create trade, get open trades by market_context, get closed trades, update stops/exit, calculate daily realized/unrealized loss per market context)
   - `performance_repository.py` (upsert strategy performance metrics)
3. **`backend/app/services/market_data_service.py`**:
   - **CRITICAL RULE:** Strictly forbid synthetic, mock, or `np.random` candle generation anywhere in production services. All candles must come from authentic market providers.
   - Extract **only** `timestamp`, `open`, `high`, `low`, `close`, `volume` (and optional `vwap`, `open_interest`). Discard extraneous metadata.
   - **NSE Provider:**
     - For daily timeframes (`1d`, `2d`, `3d`): Enforce fallback order `nselib` -> `nsepython` -> `yfinance`.
     - For intraday timeframes (`15m`, `30m`, `1h`, `4h`): Route directly to `yfinance` using `.NS` suffix for NSE stocks (e.g., `RELIANCE.NS`) and `NSE_INDEX_YAHOO_MAP` (`^NSEI`, `^NSEBANK`, etc.) for NSE indexes.
   - **Crypto Provider:** Use `ccxt` (`binance` public OHLCV endpoint—no API key required for public market data; optionally read `EnvKey.BINANCE_API_KEY` if present) across all supported timeframes.
   - Validate requested timeframes against `15m`, `30m`, `1h`, `4h`, `1d`, `2d`, `3d`.
   - Implement exponential backoff retry logic and Loguru logging on failures and completions.

### MANDATORY VERIFICATION GATE (Run & Fix Before Finishing):
1. Write `backend/tests/test_repositories_and_market_data.py` using mocked HTTP/library responses (only inside `tests/`) and an in-memory SQLite async session to verify:
   - Candle bulk upsert prevents duplicates on identical `(asset_id, timeframe, timestamp)`.
   - NSE daily fallback order executes `nselib` -> `nsepython` -> `yfinance` when earlier providers raise exceptions.
   - NSE intraday routes properly map `"NIFTY 50"` to `"^NSEI"` and `"RELIANCE"` to `"RELIANCE.NS"`.
   - Only required OHLCV fields are stored.
2. Run `pytest backend/tests/test_repositories_and_market_data.py -v` and confirm all tests pass.
```

---

## Step 4: Strategy Framework, All 20 Trading Strategies & Timeframe Recommendation Engine

**Paste this entire prompt into CodeGPT:**

```
@auto_paper_project_plan.md
Proceeding to Step 4 of Auto Paper Trader. Implement the complete strategy framework, timeframe recommendation engine, and all 20 trading strategies with real quantitative math (Pandas/NumPy).

### TASK FOR STEP 4: Strategy Engine & 20 Strategies
1. **`backend/app/strategies/base.py`**:
   - Define `StrategySignalOutput` Pydantic model (`signal_type`: `BUY`/`SELL`/`EXIT`, `price`, `confidence_score` [0.0–1.0], `stop_loss`, `target`, `notes`).
   - Define abstract `BaseStrategy` class requiring:
     - `name`, `category`, `description`
     - `minimum_supported_timeframe`, `ideal_timeframe`, `recommended_timeframes`
     - `enabled_by_default = True`
     - `validate_timeframe(timeframe: str) -> bool`
     - `get_timeframe_recommendation(selected_timeframe: str) -> dict` returning status (`RECOMMENDED`, `SUBOPTIMAL`, `NOT_RECOMMENDED`) and UI message matching @auto_paper_project_plan.md (e.g., `✅ SuperTrend Recommended`, `⚠ MACD Performs Better On 30m+`, `❌ Donchian Channel Not Recommended`).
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
   - Feeds test OHLCV DataFrames (100+ candles) into **every single one of the 20 strategies** and verifies they execute without runtime/NaN errors and produce valid `StrategySignalOutput` objects when triggered.
   - Verifies the Timeframe Recommendation Engine outputs the exact expected statuses for `15m` (`SuperTrend` -> Recommended, `MACD Trend` -> Warning `30m+`, `Donchian Channel` -> Not Recommended).
2. Run `pytest backend/tests/test_strategies.py -v` and fix any indicator edge cases until 100% pass.
```

---

## Step 5: Atomic Risk Manager, Paper Trading Engine, Backtester & Excel Reporter

**Paste this entire prompt into CodeGPT:**

```
@auto_paper_project_plan.md
Proceeding to Step 5 of Auto Paper Trader. Build the core simulation, atomic risk gatekeeper, backtesting, and Excel reporting services.

### TASK FOR STEP 5: Paper Trader, Atomic Risk Engine, Backtester & Excel Export
1. **`backend/app/services/risk_manager.py`**:
   - Maintain market-isolated `asyncio.Lock()` mutexes (`{"NSE": asyncio.Lock(), "CRYPTO": asyncio.Lock()}`) so concurrent signals from 20 strategies never cause race conditions on trade limits.
   - Enforce per-market (`NSE` vs. `CRYPTO`) and per-strategy risk controls:
     - Global Kill-Switch check (`algo_active == True`); reject immediately if `False`.
     - Position Size calculation based on `risk_per_trade` (default `1%`) and stop-loss distance.
     - `max_open_trades` check (default `5` per market context).
     - `daily_loss_limit` circuit breaker (default `3%` per market context).
     - `stop_loss`, `target` (default `2:1` Reward:Risk), and dynamic `trailing_stop` calculation.
   - Define `BaseBrokerAdapter` and `BaseNotifier` abstract interfaces in `backend/app/services/extensibility.py` (with `PaperBrokerAdapter` and `LogNotifier` default implementations, reading optional notifier credentials via `shared.constants.keys.EnvKey`) so real brokers (Zerodha Kite, Angel One, Upstox, Binance) and alerts (Telegram, Email, WhatsApp) can be plugged in later without touching engine logic.
2. **`backend/app/services/paper_trading_service.py`**:
   - Process unprocessed `BUY` / `SELL` / `EXIT` signals through `RiskManager` atomic locks.
   - Apply realistic simulated slippage (`0.1%`: `price * 1.001` on `BUY`, `price * 0.999` on `SELL`) and commission calculation on fills.
   - Evaluate open trades on latest candle prices: update trailing stops, close trades hitting `stop_loss`, `trailing_stop`, `target`, or `EXIT` signals, and compute `pnl` and `pnl_percent`.
   - Include `square_off_intraday_nse()` method to close all open intraday `NSE` positions (`15m`, `30m`, `1h`) at `15:15 IST`.
   - Log all trade creations and closures via Loguru.
3. **`backend/app/services/performance_service.py`**:
   - Aggregate closed `paper_trades` per strategy and update `strategy_performance` (`trades`, `wins`, `losses`, `win_rate`, `profit_factor`, `sharpe_ratio`, `max_drawdown`, `average_return`).
4. **`backend/app/services/backtest_engine.py`**:
   - Support: Single Asset Backtest, Portfolio Backtest, Strategy Comparison, Historical Replay, and Walk Forward Analysis (factoring in `0.1%` slippage).
   - Compute and return all 13 required metrics: `Net Profit`, `ROI`, `CAGR`, `Win Rate`, `Profit Factor`, `Sharpe Ratio`, `Sortino Ratio`, `Maximum Drawdown`, `Average Trade`, `Largest Win`, `Largest Loss`, `Consecutive Wins`, `Consecutive Losses`, plus equity curve, drawdown curve, and trade list.
5. **`backend/app/services/excel_report_service.py`**:
   - Use `OpenPyXL` to generate `data/reports/YYYY-MM-DD.xlsx` with styled headers and auto-fitted column widths across the exact 3 worksheets defined in @auto_paper_project_plan.md:
     - Worksheet 1 (`Signals`): `Time`, `Asset`, `Strategy`, `Signal`, `Price`, `Confidence`, `Timeframe`
     - Worksheet 2 (`Paper Trades`): `Entry Time`, `Exit Time`, `Asset`, `Strategy`, `Entry`, `Exit`, `Quantity`, `PnL`, `PnL %`
     - Worksheet 3 (`Strategy Performance`): `Strategy`, `Trades`, `Wins`, `Losses`, `Win Rate`, `Profit Factor`, `Drawdown`, `Sharpe Ratio`

### MANDATORY VERIFICATION GATE (Run & Fix Before Finishing):
1. Write `backend/tests/test_engines.py` testing:
   - Concurrency test (`asyncio.gather` with 20 simultaneous trade requests) proving `asyncio.Lock` allows strictly `5` trades and rejects `15`.
   - Global kill-switch (`algo_active=False`) blocking all trade creations, and `NSE` trades not blocking `CRYPTO` trade limits.
   - Paper Trading lifecycle: `0.1%` slippage fill, ratcheting trailing stop, closing on target/stop hit, 15:15 IST intraday NSE square-off, and accurate PnL.
   - Backtesting Engine returning all 13 metrics and valid equity/drawdown series.
   - Excel Report Service generating a temporary `.xlsx` workbook and verifying all 3 worksheet names and exact column headers using `openpyxl.load_workbook`.
2. Run `pytest backend/tests/test_engines.py -v` and ensure all tests pass.
```

---

## Step 6: FastAPI REST Endpoints & APScheduler Automated Jobs (IST)

**Paste this entire prompt into CodeGPT:**

```
@auto_paper_project_plan.md
Proceeding to Step 6 of Auto Paper Trader. Wire up the FastAPI REST API layer and scheduled background jobs.

### TASK FOR STEP 6: REST API Endpoints & Scheduled Jobs
1. **`backend/app/api/routes/`**: Create modular FastAPI routers with JWT/RBAC protection, dependency injection, rate limiting, and Loguru API call logging:
   - `auth.py`: `POST /api/auth/login`, `GET /api/auth/me`
   - `config.py`:
     - `GET /api/config` (returns `NSE` and `CRYPTO` configs + `algo_active` kill-switch state)
     - `PATCH /api/config/kill-switch` (`TRADER` or `ADMIN` — toggles `algo_active`)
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
   - Configure `AsyncIOScheduler(timezone="Asia/Kolkata")` with Loguru logging (`Job Start`, `Job Completion`, `Exceptions`):
     - `fetch_market_data_job`: Runs every `15 minutes`.
     - `generate_signals_job`: Runs every `15 minutes` (checks `algo_active` kill-switch first).
     - `paper_trading_job`: Runs every signal cycle.
     - `intraday_nse_square_off_job`: Runs Mon–Fri at `15:15 IST` to close open intraday NSE trades.
     - `performance_calculation_job`: Updates `strategy_performance`.
     - `daily_excel_export_job`: Runs daily at `15:35 IST` (and `23:55 IST` for crypto summary) to export `data/reports/YYYY-MM-DD.xlsx`.
   - Ensure jobs can run both inside the backend lifespan (configurable via env flag) and as a standalone worker (`python -m jobs.scheduler`).

### MANDATORY VERIFICATION GATE (Run & Fix Before Finishing):
1. Write `backend/tests/test_api.py` using FastAPI `TestClient` / `AsyncClient` testing all endpoints listed in @auto_paper_project_plan.md (including `/api/config/kill-switch`), plus RBAC rejection for `VIEWER` on `PUT`/`PATCH`/`POST` mutation routes.
2. Run the full backend test suite with coverage:
   `pytest backend/tests --cov=backend/app --cov-report=term-missing`
3. Verify total test coverage is **>= 80%** and all tests pass.
```

---

## Step 7: React + Vite + TypeScript + Material UI Frontend (`ui/`)

**Paste this entire prompt into CodeGPT:**

```
@auto_paper_project_plan.md
Proceeding to Step 7 of Auto Paper Trader. Build the complete frontend application inside `ui/`.

### TASK FOR STEP 7: Frontend Application (`ui/`)
1. **Project Setup (`ui/`):**
   - Initialize Vite + React + TypeScript (`strict: true`).
   - Install `@mui/material`, `@mui/icons-material`, `@emotion/react`, `@emotion/styled`, `@tanstack/react-query`, `react-router-dom`, `axios`, `recharts`, `react-hook-form`, `zod`, `@hookform/resolvers`.
   - Configure `ui/src/config/env.ts` (Vite env config for `VITE_API_BASE_URL`) and `ui/src/api/client.ts` (Axios instance with JWT interceptor and typed API service modules).
   - Create a sleek, responsive dark/light trading theme (`ui/src/theme.ts`) and persistent navigation layout (`Sidebar` + `Topbar` featuring the **Global Algo Kill-Switch toggle**, manual "Run Signals" & "Run Paper Trades" action buttons, and user role badge).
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
   - **`PaperTradingPage.tsx`**: Open Positions table (with live unrealized PnL, stop-loss, trailing stop, target), Closed Positions table (showing slippage/commission & optional `error_category`), PnL Summary cards (`NSE` vs `CRYPTO`), and `PnlCurveChart`.
   - **`BacktestingPage.tsx`**: Form validated with React Hook Form + Zod (`Strategy`, `Asset`, `Date Range`, `Timeframe`, mode) rendering `EquityCurveChart`, `DrawdownCurveChart`, all 13 metrics (Maximum Drawdown, Sharpe Ratio, Sortino, CAGR, Net Profit, etc.), `WinLossDistributionChart`, and Trade List.

### MANDATORY VERIFICATION GATE (Run & Fix Before Finishing):
1. Run `npm install` inside `ui/`.
2. Run `npx tsc --noEmit` inside `ui/` and fix any TypeScript type errors.
3. Run `npm run build` inside `ui/` to verify the Vite production bundle compiles cleanly with zero errors.
```

---

## Step 8: End-to-End Integration, Docker Verification & Final Audit

**Paste this entire prompt into CodeGPT:**

```
@auto_paper_project_plan.md @GUIDE.md
Proceeding to Step 8 (Final Verification & Integration Audit) of Auto Paper Trader.

### TASK FOR STEP 8: End-to-End Integration & Documentation
1. Create `docs/architecture.md` with system data-flow diagrams (Ingestion -> Strategy Engine -> Signal Store -> Atomic Risk & Paper Trader -> Analytics & Excel Report) and API reference notes.
2. Verify `docker-compose.yml` wires `frontend` (`ui/`), `backend` (`backend/` + `jobs/` + `shared/`), `postgres`, and `pgadmin` seamlessly, including running Alembic migrations and `scripts/seed.py` automatically on backend container startup.
3. Perform a complete audit against every checklist item in @auto_paper_project_plan.md and @GUIDE.md:
   - Confirm no live broker order execution or synthetic data generators exist anywhere in the codebase.
   - Confirm no hardcoded API keys or passwords exist in source files (all loaded via `shared/constants/keys.py` and `.env`/`keys.txt`, and both `.env` and `keys.txt` are gitignored).
   - Confirm PostgreSQL is the sole primary data store (with Tenacity retry resilience) and Excel is only written to `data/reports/YYYY-MM-DD.xlsx`.
   - Confirm all 15 NSE Indexes, 10 Crypto pairs, 7 Timeframes, 20 Strategies, 13 Backtest Metrics, 3 Excel Worksheets, Global Kill-Switch, 15:15 IST Auto-Square Off, and 3 RBAC Roles (`ADMIN`, `TRADER`, `VIEWER`) are implemented and wired end-to-end.

### MANDATORY VERIFICATION GATE (Run & Fix Before Finishing):
1. Run full backend test suite with coverage report:
   `pytest backend/tests --cov=backend/app --cov-report=term-missing`
   Confirm all tests pass and coverage is **>= 80%**.
2. Run frontend production build (`cd ui && npm run build`) and confirm exit code `0`.
3. Validate `docker compose config` and provide a concise final summary of how to launch the stack locally or on a cloud VM following @GUIDE.md.
```