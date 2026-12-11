from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.repositories.market_repo import MarketRepository
from app.schemas.market import CandleOut, MarketSyncRequest, MarketSyncResponse
from app.services.market_data_service import MarketDataService
from shared.constants.crypto import SUPPORTED_CRYPTO_PAIRS
from shared.constants.indexes import VALID_NSE_INDEXES
from shared.constants.timeframes import VALID_TIMEFRAMES

router = APIRouter(prefix='/api/market', tags=['Market Data'])

@router.get('/symbols')
async def get_supported_symbols():
    return {'nse_indexes': VALID_NSE_INDEXES, 'crypto_pairs': SUPPORTED_CRYPTO_PAIRS, 'timeframes': VALID_TIMEFRAMES}

@router.post('/sync', response_model=MarketSyncResponse)
async def sync_market_data(payload: MarketSyncRequest, db: AsyncSession = Depends(get_db)):
    return await MarketDataService(db).sync_ohlcv(payload.symbol, payload.market, payload.timeframe, payload.period)

@router.get('/candles', response_model=list[CandleOut])
async def get_candles(symbol: str = Query(...), timeframe: str = Query('15m'), limit: int = Query(150, ge=10, le=1000), db: AsyncSession = Depends(get_db)):
    return await MarketRepository(db).get_candles(symbol, timeframe, limit)
