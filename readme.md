# Auto Paper Trader — System Architecture & CodeGPT Baseline Instructions

> **Notice:** This platform is strictly for educational, analytical, and simulated paper-trading purposes. **No live broker order execution is permitted in the core execution engine.**

---
git config --global user.name "neelmadhavB"
git config --global user.email "NEELMADHAV.BHARDWAJ@GMAIL.COM"

## 1. Project Overview

**Auto Paper Trader** is a full-stack algorithmic paper-trading, signal-generation, and backtesting platform supporting **NSE Stocks**, **NSE Indexes**, and **Cryptocurrency pairs**.

### Core Capabilities
- Automated OHLCV market data ingestion
- Multi-strategy signal generation (20 built-in technical strategies)
- Risk-managed simulated order execution (Paper Trading Engine)
- Historical replay and walk-forward backtesting
- Strategy performance analytics & timeframe compatibility recommendations
- Automated daily multi-sheet Excel reporting

---rpopd neelishappy@a1

## 2. Repository Structure (Monorepo)

Adhere strictly to this directory layout when generating files or scaffolding modules:

```text
auto-paper-trader/
├── ui/                     # React + Vite + TypeScript frontend
├── backend/                # FastAPI + SQLAlchemy + Alembic REST API & core engines
│   ├── app/
│   │   ├── api/            # Route controllers & dependencies
│   │   ├── core/           # Config, security, JWT, logging, exceptions
│   │   ├── models/         # SQLAlchemy ORM models
│   │   ├── schemas/        # Pydantic request/response DTOs
│   │   ├── repositories/   # Database access layer (Repository Pattern)
│   │   ├── services/       # Business logic, Paper Trader, Risk & Backtest engines
│   │   └── strategies/     # Strategy base class & 20 strategy implementations
│   ├── alembic/            # Database migrations
│   └── tests/              # Pytest unit, API, strategy & backtest suites
├── jobs/                   # APScheduler / Python cron workers
├── shared/                 # Cross-service constants, enums & schemas
│   └── constants/
│       ├── indexes.py      # VALID_NSE_INDEXES
│       └── crypto.py       # SUPPORTED_CRYPTO
├── data/
│   └── reports/            # Daily generated Excel workbooks (YYYY-MM-DD.xlsx)
├── docs/                   # Architecture diagrams & API specs
├── docker/                 # Dockerfiles & container entrypoints
├── scripts/                # Seed scripts, DB init & CLI utilities
├── infra/                  # Deployment & cloud IaC templates
└── docker-compose.yml