# Auto Paper Trader - Complete System Prompt

## API Key
```text
AQ.Ab8RN6LwR3XuYuNTwSUkyGJM738XxTI5hGBtJ7z43Kb1E06YKA
```

---

## Objective
Build a production-ready algorithmic paper trading platform named **Auto Paper Trader**.

The platform must support:
- NSE stocks
- NSE indexes
- Crypto assets
- Multiple trading strategies
- Signal generation
- Paper trading
- Backtesting
- Performance analytics
- Strategy management
- Daily Excel reporting

> **Note:** The platform is for learning, experimentation, and paper trading only. **No real order execution.**

---

## Architecture
Create a monorepo structure:

```text
auto-paper-trader/
├── ui/
├── backend/
├── jobs/
├── shared/
├── data/
├── docs/
├── docker/
├── scripts/
└── infra/
```

---

## Technology Stack

### Frontend
- React
- Vite
- TypeScript
- Material UI
- TanStack Query
- React Router
- Axios
- Recharts
- React Hook Form
- Zod
- Vite Environment Config

### Backend
- FastAPI
- SQLAlchemy
- Alembic
- Pydantic
- APScheduler
- Pandas
- NumPy
- OpenPyXL
- PostgreSQL
- Redis (optional future)
- Loguru
- Pytest

---

## Jobs
Python-based scheduled jobs for:
- Market Data Collection
- Signal Generation
- Paper Trading
- Performance Calculation
- Daily Excel Export

---

## Database
- Use **PostgreSQL** as the source of truth.
- **Never** use Excel as primary storage.
- Excel is only for reporting.

### Database Tables

#### `assets`
- `id`
- `symbol`
- `name`
- `asset_type` (`stock`, `index`, `crypto`)
- `exchange` (`nse`, `crypto`)
- `is_active`
- `created_at`

#### `candles`
- `id`
- `asset_id`
- `timeframe`
- `timestamp`
- `open`
- `high`
- `low`
- `close`
- `volume`
- `created_at`
- **Indexes:** `asset_id`, `timestamp`, `timeframe`

#### `strategies`
- `id`
- `name`
- `description`
- `minimum_timeframe`
- `ideal_timeframe`
- `enabled`
- `created_at`

#### `signals`
- `id`
- `strategy_id`
- `asset_id`
- `generated_at`
- `signal_type` (`BUY`, `SELL`, `EXIT`)
- `price`
- `confidence_score`
- `timeframe`
- `notes`

#### `paper_trades`
- `id`
- `asset_id`
- `strategy_id`
- `entry_time`
- `entry_price`
- `exit_time`
- `exit_price`
- `quantity`
- `stop_loss`
- `target`
- `trailing_stop`
- `status` (`OPEN`, `CLOSED`)
- `pnl`
- `pnl_percent`

#### `strategy_performance`
- `id`
- `strategy_id`
- `trades`
- `wins`
- `losses`
- `win_rate`
- `profit_factor`
- `sharpe_ratio`
- `max_drawdown`
- `average_return`

---

## Asset Support

### NSE Indexes
Store in `shared/constants/indexes.py`:

```python
VALID_NSE_INDEXES = [
    "NIFTY 50",
    "NIFTY NEXT 50",
    "NIFTY BANK",
    "NIFTY FINANCIAL SERVICES",
    "NIFTY MIDCAP 100",
    "NIFTY SMALLCAP 100",
    "NIFTY IT",
    "NIFTY FMCG",
    "NIFTY AUTO",
    "NIFTY PHARMA",
    "NIFTY ENERGY",
    "NIFTY PSU BANK",
    "NIFTY METAL",
    "NIFTY REALTY",
    "NIFTY INFRA"
]
```

### Crypto Assets
Store in `shared/constants/crypto.py`:

```python
SUPPORTED_CRYPTO = [
    "BTCUSDT",
    "ETHUSDT",
    "BNBUSDT",
    "SOLUSDT",
    "XRPUSDT",
    "DOGEUSDT",
    "ADAUSDT",
    "AVAXUSDT",
    "LINKUSDT",
    "MATICUSDT"
]
```

---

## Essential Market Data
Only fetch fields required for strategy generation and backtesting:
- `timestamp`
- `open`
- `high`
- `low`
- `close`
- `volume`

**Optional:**
- `vwap`
- `open_interest`

Avoid fetching unnecessary market metadata.

---

## Data Providers

### NSE
Preferred order:
1. `nselib`
2. `nsepython`
3. `yfinance` (fallback)

### Crypto
- `ccxt`

---

## Supported Timeframes
- `15m`
- `30m`
- `1h`
- `4h`
- `1d`
- `2d`
- `3d`

Strategies must validate supported timeframes.

---

## Trading Strategies
Implement all strategies initially enabled (`ENABLED_BY_DEFAULT = True`).

### Trend Following
1. EMA Crossover
2. SMA Crossover
3. SuperTrend
4. MACD Trend
5. ADX Trend

### Momentum
6. RSI Momentum
7. Stochastic RSI
8. Rate of Change
9. Momentum Breakout
10. VWAP Trend

### Breakout
11. Opening Range Breakout
12. Donchian Channel
13. Bollinger Breakout
14. Volume Breakout
15. NR7 Breakout

### Mean Reversion
16. RSI Reversal
17. Bollinger Mean Reversion
18. VWAP Reversion

### Hybrid
19. EMA + RSI
20. MACD + SuperTrend

---

## Timeframe Recommendation Engine
Each strategy must provide:
- `minimum_supported_timeframe`
- `ideal_timeframe`
- `recommended_timeframes`

**Example:**
```json
{
  "strategy": "MACD",
  "minimum": "30m",
  "ideal": "1h",
  "recommended": ["1h", "4h"]
}
```

### UI Behavior
If user selects `15m`, show:
- ✅ SuperTrend Recommended
- ✅ EMA Crossover Recommended
- ⚠ MACD Performs Better On 30m+
- ❌ Donchian Channel Not Recommended

---

## Market Data Jobs

### Fetch Market Data
- **Schedule:** Every 15 minutes
- **Responsibilities:**
  - Fetch OHLCV
  - Store candles
  - Validate duplicates
  - Retry failures

### Generate Signals
- **Schedule:** Every 15 minutes
- **Responsibilities:**
  - Read recent candles
  - Execute enabled strategies
  - Generate `BUY` / `SELL` / `EXIT` signals
  - Calculate confidence score
  - Store signals

### Paper Trading Engine
- **Schedule:** Every signal cycle
- **Responsibilities:**
  - Open trades
  - Close trades
  - Update stop loss
  - Update trailing stop
  - Calculate PnL

---

## Risk Management
Every strategy must support:
- Position Size
- Risk Per Trade
- Maximum Open Trades
- Trailing Stop
- Stop Loss
- Target
- Daily Loss Limit

### Defaults
- **Risk per trade:** `1%`
- **Max open trades:** `5`
- **Daily loss limit:** `3%`
- **Reward Risk:** `2:1`

---

## Backtesting Engine
Create a dedicated engine.

### Features
- Historical Replay
- Walk Forward Analysis
- Strategy Comparison
- Portfolio Backtest
- Single Asset Backtest

### Metrics
- Net Profit
- ROI
- CAGR
- Win Rate
- Profit Factor
- Sharpe Ratio
- Sortino Ratio
- Maximum Drawdown
- Average Trade
- Largest Win
- Largest Loss
- Consecutive Wins
- Consecutive Losses

---

## Daily Excel Reporting
Generate one workbook per day.
- **Path:** `data/reports/YYYY-MM-DD.xlsx`

### Worksheet 1: `Signals`
- Time
- Asset
- Strategy
- Signal
- Price
- Confidence
- Timeframe

### Worksheet 2: `Paper Trades`
- Entry Time
- Exit Time
- Asset
- Strategy
- Entry
- Exit
- Quantity
- PnL
- PnL %

### Worksheet 3: `Strategy Performance`
- Strategy
- Trades
- Wins
- Losses
- Win Rate
- Profit Factor
- Drawdown
- Sharpe Ratio

---

## API Endpoints

### Assets
- `GET /api/assets`
- `GET /api/assets/indexes`
- `GET /api/assets/crypto`

### Market Data
- `GET /api/candles`
- `GET /api/candles/latest`

### Strategies
- `GET /api/strategies`
- `PUT /api/strategies/{id}/enable`
- `PUT /api/strategies/{id}/disable`

### Signals
- `GET /api/signals`
- `POST /api/signals/run`
- `GET /api/signals/today`

### Paper Trading
- `GET /api/trades`
- `GET /api/trades/open`
- `GET /api/trades/closed`
- `POST /api/trades/run`

### Analytics
- `GET /api/performance`
- `GET /api/dashboard`
- `GET /api/backtest`

---

## Frontend Pages

### Dashboard
Show:
- Today's Signals
- Open Trades
- Win Rate
- Daily PnL
- Top Performing Strategy
- Recent Trades
- Asset Heatmap

### Signals
Features:
- Filter
- Sort
- Search
- Export

### Market Data
Display:
- Indexes
- Stocks
- Crypto
- OHLC Data

### Strategies
Display:
- Enabled Status
- Performance
- Ideal Timeframe
- Supported Timeframes
- Win Rate

Allow:
- Enable
- Disable

### Paper Trading
Display:
- Open Positions
- Closed Positions
- PnL Summary
- Trade History

### Backtesting
Inputs:
- Strategy
- Asset
- Date Range
- Timeframe

Outputs:
- Equity Curve
- Maximum Drawdown
- Sharpe Ratio
- PnL
- Trade List

### Charts
Use **Recharts**. Support:
- Candlestick
- Equity Curve
- PnL Curve
- Drawdown Curve
- Strategy Comparison
- Win/Loss Distribution

---

## Security
Implement:
- JWT Authentication
- Role Based Access
- Environment Variables
- Secrets Management
- Input Validation
- Rate Limiting

### Roles
- `ADMIN`
- `TRADER`
- `VIEWER`

---

## Logging
Use **Loguru**. Log:
- Job Start
- Job Completion
- Signal Creation
- Trade Creation
- Trade Closure
- Exceptions
- API Calls

---

## Testing
Create:
- Unit Tests
- Integration Tests
- Backtesting Tests
- API Tests
- Strategy Tests
- **Minimum Coverage:** `80%`

---

## Docker
Provide `docker-compose.yml` with services:
- `frontend`
- `backend`
- `postgres`
- `pgadmin`

---

## Future Ready Features
Design architecture so that future additions are easy:
- **Real Broker Integration:** Zerodha Kite, Angel One, Upstox, Binance
- **Notifications:** Telegram Alerts, Email Alerts, WhatsApp Notifications
- **Advanced Intelligence:** AI Strategy Ranking, Portfolio Optimizer
- **Scale:** Multi User Support, Cloud Deployment

---

## Development Standards
Use:
- Clean Architecture
- Repository Pattern
- Dependency Injection
- SOLID Principles
- Type Safety
- Linting
- Formatting
- Centralized Configuration
- Reusable Components
- Separation Of Concerns

Generate the complete project skeleton, folder structure, database models, API contracts, strategy framework, scheduler framework, frontend screens, DTOs, services, repository classes, Docker configuration, and initial implementation with example strategies. The code should be production-ready, extensible, strongly typed, and suitable for long-term maintenance.