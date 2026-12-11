from datetime import datetime
from pydantic import BaseModel, ConfigDict

class StrategyCreate(BaseModel):
    name: str
    strategy_type: str
    symbol: str
    market: str = 'NSE'
    timeframe: str = '15m'
    params: dict = {}
    portfolio_id: int

class StrategyOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    strategy_type: str
    symbol: str
    market: str
    timeframe: str
    params: dict
    is_active: bool
    portfolio_id: int
    created_at: datetime

class BacktestRequest(BaseModel):
    strategy_type: str
    symbol: str
    market: str = 'NSE'
    timeframe: str = '15m'
    initial_capital: float = 100000.0
    params: dict = {}

class BacktestOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    strategy_type: str
    symbol: str
    timeframe: str
    initial_capital: float
    final_capital: float
    total_return_pct: float
    max_drawdown_pct: float
    win_rate_pct: float
    total_trades: int
    metrics: dict
    created_at: datetime
