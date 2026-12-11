from datetime import datetime
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.market_data import Candle

class MarketRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def upsert_candles(self, rows: list[dict]) -> int:
        if not rows:
            return 0
        count = 0
        for r in rows:
            stmt = select(Candle).where(Candle.symbol == r['symbol'], Candle.timeframe == r['timeframe'], Candle.timestamp == r['timestamp'])
            existing = (await self.db.execute(stmt)).scalar_one_or_none()
            if existing:
                existing.open, existing.high, existing.low, existing.close, existing.volume = r['open'], r['high'], r['low'], r['close'], r['volume']
            else:
                self.db.add(Candle(**r))
            count += 1
        await self.db.commit()
        return count

    async def get_candles(self, symbol: str, timeframe: str, limit: int = 200) -> list[Candle]:
        stmt = select(Candle).where(Candle.symbol == symbol, Candle.timeframe == timeframe).order_by(Candle.timestamp.desc()).limit(limit)
        items = list((await self.db.execute(stmt)).scalars().all())
        items.reverse()
        return items

    async def get_latest_price(self, symbol: str) -> float | None:
        stmt = select(Candle.close).where(Candle.symbol == symbol).order_by(Candle.timestamp.desc()).limit(1)
        return (await self.db.execute(stmt)).scalar_one_or_none()
