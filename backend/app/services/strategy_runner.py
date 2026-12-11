import pandas as pd
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.portfolio import Position
from app.models.strategy import StrategyConfig
from app.repositories.market_repo import MarketRepository
from app.repositories.portfolio_repo import PortfolioRepository
from app.services.execution_service import ExecutionService
from app.services.market_data_service import MarketDataService
from app.strategies.registry import get_strategy

class StrategyRunnerService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.market_repo = MarketRepository(db)
        self.portfolio_repo = PortfolioRepository(db)
        self.executor = ExecutionService(db)

    async def run_active_strategies(self) -> list[dict]:
        stmt = select(StrategyConfig).where(StrategyConfig.is_active.is_(True))
        configs = list((await self.db.execute(stmt)).scalars().all())
        results = []
        for cfg in configs:
            await MarketDataService(self.db).sync_ohlcv(cfg.symbol, cfg.market, cfg.timeframe, period='5d')
            candles = await self.market_repo.get_candles(cfg.symbol, cfg.timeframe, limit=120)
            if len(candles) < 25:
                results.append({'strategy_id': cfg.id, 'symbol': cfg.symbol, 'action': 'SKIP_INSUFFICIENT_DATA'})
                continue
            df = pd.DataFrame([{'close': c.close, 'open': c.open, 'high': c.high, 'low': c.low, 'volume': c.volume} for c in candles])
            sig = int(get_strategy(cfg.strategy_type, cfg.params).generate_signals(df).iloc[-1])
            pos = (await self.db.execute(select(Position).where(Position.portfolio_id == cfg.portfolio_id, Position.symbol == cfg.symbol))).scalar_one_or_none()
            if sig == 1 and (not pos or pos.quantity == 0):
                portfolio = await self.portfolio_repo.get_portfolio(cfg.portfolio_id)
                alloc = min(portfolio.cash_balance * 0.2, portfolio.initial_capital * 0.2)
                price = float(df.iloc[-1]['close'])
                qty = round(alloc / price, 4) if cfg.market.upper() == 'CRYPTO' else float(int(alloc // price))
                if qty > 0:
                    order, _ = await self.executor.place_order(cfg.portfolio_id, cfg.symbol, 'BUY', qty, strategy_id=cfg.id)
                    results.append({'strategy_id': cfg.id, 'symbol': cfg.symbol, 'action': 'BUY', 'qty': qty, 'price': order.filled_price})
                else:
                    results.append({'strategy_id': cfg.id, 'symbol': cfg.symbol, 'action': 'HOLD_LOW_ALLOC'})
            elif sig == -1 and pos and pos.quantity > 0:
                order, trade = await self.executor.place_order(cfg.portfolio_id, cfg.symbol, 'SELL', pos.quantity, strategy_id=cfg.id)
                results.append({'strategy_id': cfg.id, 'symbol': cfg.symbol, 'action': 'SELL', 'qty': pos.quantity, 'pnl': trade.realized_pnl})
            else:
                results.append({'strategy_id': cfg.id, 'symbol': cfg.symbol, 'action': 'HOLD'})
        return results
