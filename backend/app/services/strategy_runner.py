import pandas as pd
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.portfolio import Portfolio, Position
from app.repositories.market_repo import MarketRepository
from app.repositories.strategy_repo import StrategyRepository
from app.services.execution_service import ExecutionService
from app.strategies.registry import get_strategy

class StrategyRunnerService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.strat_repo = StrategyRepository(db)
        self.market_repo = MarketRepository(db)
        self.exec_svc = ExecutionService(db)

    async def run_all_active(self) -> list[dict]:
        active = await self.strat_repo.list_strategies(active_only=True)
        results = []
        for s in active:
            candles = await self.market_repo.get_candles(s.symbol, s.timeframe, limit=300)
            if len(candles) < 30:
                results.append({'strategy_id': s.id, 'name': s.name, 'status': 'skipped_insufficient_candles'})
                continue
            df = pd.DataFrame([{'timestamp': c.timestamp, 'open': c.open, 'high': c.high, 'low': c.low, 'close': c.close, 'volume': c.volume} for c in candles])
            latest_px = float(df['close'].iloc[-1])
            p_res = await self.db.execute(select(Portfolio).where(Portfolio.id == s.portfolio_id))
            portfolio = p_res.scalar_one_or_none()
            pos_res = await self.db.execute(select(Position).where(Position.portfolio_id == s.portfolio_id, Position.symbol == s.symbol))
            pos = pos_res.scalar_one_or_none()
            sl_pct = float((s.params or {}).get('stop_loss_pct', 0.0))
            tp_pct = float((s.params or {}).get('take_profit_pct', 0.0))
            if pos and pos.quantity > 0 and pos.avg_entry_price > 0:
                chg_pct = ((latest_px - pos.avg_entry_price) / pos.avg_entry_price) * 100.0
                if (sl_pct > 0 and chg_pct <= -sl_pct) or (tp_pct > 0 and chg_pct >= tp_pct):
                    reason = 'stop_loss_hit' if chg_pct <= -sl_pct else 'take_profit_hit'
                    trade = await self.exec_svc.execute_order(s.portfolio_id, s.symbol, 'SELL', pos.quantity)
                    results.append({'strategy_id': s.id, 'name': s.name, 'status': reason, 'trade_id': trade.id})
                    continue
            clean_params = {k: v for k, v in (s.params or {}).items() if k not in ('stop_loss_pct', 'take_profit_pct')}
            algo = get_strategy(s.strategy_type, params=clean_params)
            sig = int(algo.generate_signals(df).iloc[-1])
            if sig == 1 and portfolio and portfolio.cash_balance > 0:
                qty = round((portfolio.cash_balance * 0.20) / latest_px, 4)
                if qty > 0:
                    trade = await self.exec_svc.execute_order(s.portfolio_id, s.symbol, 'BUY', qty)
                    results.append({'strategy_id': s.id, 'name': s.name, 'status': 'executed_buy', 'trade_id': trade.id})
                    continue
            elif sig == -1 and pos and pos.quantity > 0:
                trade = await self.exec_svc.execute_order(s.portfolio_id, s.symbol, 'SELL', pos.quantity)
                results.append({'strategy_id': s.id, 'name': s.name, 'status': 'executed_sell', 'trade_id': trade.id})
                continue
            results.append({'strategy_id': s.id, 'name': s.name, 'status': 'hold'})
        return results
