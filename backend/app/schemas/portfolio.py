from datetime import datetime
from pydantic import BaseModel, ConfigDict

class PositionOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    symbol: str
    quantity: float
    avg_entry_price: float
    last_price: float
    unrealized_pnl: float
    updated_at: datetime

class PortfolioOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    market: str
    currency: str
    initial_capital: float
    cash_balance: float
    realized_pnl: float
    positions: list[PositionOut] = []
