from datetime import datetime
from pydantic import BaseModel, ConfigDict

class CandleOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    symbol: str
    market: str
    timeframe: str
    timestamp: datetime
    open: float
    high: float
    low: float
    close: float
    volume: float

class MarketSyncRequest(BaseModel):
    symbol: str
    market: str = 'NSE'
    timeframe: str = '15m'
    period: str = '5d'

class MarketSyncResponse(BaseModel):
    symbol: str
    market: str
    timeframe: str
    candles_upserted: int
    latest_close: float | None = None
