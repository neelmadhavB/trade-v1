# Auto Paper Trader

Modular async paper trading & backtesting workbench for **NSE Indexes** and **Crypto pairs**.

## Architecture
- ackend/: FastAPI, SQLAlchemy 2.0 (Async SQLite dev / PostgreSQL prod), Alembic, Pandas/NumPy backtester & strategy engine (ema_crossover, si_reversion, ollinger_breakout).
- shared/: Canonical NSE index tickers, crypto exchange mappings, and timeframe definitions.
- ui/: Mobile-responsive React + Vite + Tailwind CSS trading dashboard.
- jobs/: APScheduler background worker (jobs/scheduler.py) for periodic bot execution.

## Quick Start (Windows PowerShell)
`powershell
.\.venv\Scripts\Activate.ps1
.\scripts\start-dev.ps1
`
- **Web / Mobile UI:** http://localhost:5173 (or your PC's LAN IP on port 5173 from a mobile browser)
- **API Docs (Swagger):** http://127.0.0.1:8000/docs`n