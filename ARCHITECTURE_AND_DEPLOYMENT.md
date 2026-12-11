# Neel Auto Paper Trader — Production Architecture & Deployment Blueprint

## 1. $0/Month Permanent Stack Overview
- **Frontend (React / Vite):** Cloudflare Pages (unmetered static bandwidth, global edge CDN).
- **Backend (FastAPI):** Render Free Web Service (`uvicorn app.main:app --workers 1`, 750 hrs/mo).
- **External Bar-Aligned Scheduler:** `cron-job.org` triggering `POST /api/cron/tick` at `:00:08, :15:08, :30:08, :45:08` with `X-Cron-Secret`.
- **Operational Database:** Turso Free Tier (5 GB libSQL, stateless/restart-safe watermarks & rolling 90-day hot candles).
- **10-Year Cold Archive:** Cloudflare R2 (10 GB Free) for immutable >90-day Parquet history.
- **Off-Site Backups:** Google Drive API (two-stream daily snapshots: Market/Tick Data + User Paper-Trade Ledger).

## 2. Adopted Production Guardrails (`backend/app/core/guardrails.py`)
- **Global Kill-Switch (`algo_active`):** Master boolean toggle per market context that halts new entries while preserving protective exits.
- **Isolated Market Contexts (`NSE_BSE` vs. `CRYPTO`):** Separate daily trade ceilings (`max_trades_per_day`: 5 NSE / 8 Crypto) and per-trade capital caps (`max_capital_per_trade_pct`: 5.0%).
- **15:15 IST Intraday Auto-Square-Off:** Automatically flattens intraday NSE exposure between 15:15 and 15:29 IST.
- **Database Circuit Breaker (`with_db_retry`):** Exponential backoff retries for remote Turso transient timeouts.
- **Post-Trade Attribution (`trade_analysis`):** Classifies closed trades into `Profitable_Execution`, `Slippage`, `Tight_SL`, or `Logic_Flaw`.

## 3. Two-Stream Google Drive Backup (`backend/app/services/gdrive_backup.py`)
- **Stream 1 (Market & Tick Data):** Exports closed OHLCV candles to `market_candles_YYYYMMDD_HHMM.csv.gz` (uploaded to `GOOGLE_DRIVE_MARKET_FOLDER_ID` and staged locally in `backups/market_data/`).
- **Stream 2 (User Paper-Trade Ledger):** Exports `system_config`, `portfolios`, `positions`, `orders`, `trades`, `trade_analysis`, `strategy_configs`, and `backtest_runs` to `user_papertrade_YYYYMMDD_HHMM.json.gz` (uploaded to `GOOGLE_DRIVE_LEDGER_FOLDER_ID` and staged locally in `backups/user_ledger/`).
- **Schedule:** Runs automatically daily at `16:00 IST` via `POST /api/cron/tick` or on-demand via `POST /api/admin/backup-drive`.

## 4. Required Environment Variables (Render & Cron)
| Variable | Purpose |
| :--- | :--- |
| `DATABASE_URL` | Turso libSQL connection URL (`libsql://...`) |
| `TURSO_AUTH_TOKEN` | Turso database auth token |
| `CRON_SECRET` | Secret header (`X-Cron-Secret`) verified by `/api/cron/tick` |
| `GOOGLE_DRIVE_CREDENTIALS_JSON` | Google Service Account JSON string with Drive API access |
| `GOOGLE_DRIVE_MARKET_FOLDER_ID` | Google Drive folder ID for Stream 1 (Market Data) |
| `GOOGLE_DRIVE_LEDGER_FOLDER_ID` | Google Drive folder ID for Stream 2 (User Ledger) |