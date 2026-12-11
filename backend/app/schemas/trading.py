from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field

class OrderCreate(BaseModel):
    portfolio_id: int
    symbol: str
    side: str = Field(..., pattern='^(BUY|SELL)$')
    order_type: str = 'MARKET'
    quantity: float = Field(..., gt=0)
    limit_price: float | None = None
    strategy_id: int | None = None

class OrderOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    portfolio_id: int
    strategy_id: int | None
    symbol: str
    side: str
    order_type: str
    quantity: float
    limit_price: float | None
    filled_price: float | None
    status: str
    fees: float
    created_at: datetime

class TradeOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    order_id: int
    portfolio_id: int
    symbol: str
    side: str
    quantity: float
    execution_price: float
    slippage_cost: float
    brokerage_cost: float
    realized_pnl: float
    executed_at: datetime
