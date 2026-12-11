import numpy as np
import pandas as pd
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.config import get_settings
from app.models.strategy import BacktestRun
from app.repositories.market_repo import MarketRepository
from app.services.market_data_service import MarketDataService
from app.strategies.registry import get_strategy

class BacktestService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.market_repo = MarketRepository(db)
        self.settings = get_settings()

    async def run_backtest(self, strategy_type: str, symbol: str, market: str = 'NSE', timeframe: str = '15m', initial_capital: float = 100000.0, params: dict | None = None) -> BacktestRun:
        candles = await self.market_repo.get_candles(symbol, timeframe, limit=500)
        if len(candles) < 30:
            await MarketDataService(self.db).sync_ohlcv(symbol, market, timeframe, period='1mo')
            candles = await self.market_repo.get_candles(symbol, timeframe, limit=500)
        df = pd.DataFrame([{'timestamp': c.timestamp.isoformat(), 'open': c.open, 'high': c.high, 'low': c.low, 'close': c.close, 'volume': c.volume} for c in candles])
        strategy = get_strategy(strategy_type, params)
        signals = strategy.generate_signals(df)
        fee_rate = (self.settings.DEFAULT_SLIPPAGE_BPS + self.settings.DEFAULT_BROKERAGE_BPS) / 10000.0
        cash = float(initial_capital)
        qty = 0.0
        entry_price = 0.0
        wins = 0
        closed_trades = 0
        equity_curve = []
        trade_log = []
        for i, row in df.iterrows():
            price = float(row['close'])
            sig = int(signals.iloc[i])
            if sig == 1 and qty == 0.0 and cash > 0:
                fill = price * (1 + fee_rate)
                qty = cash / fill
                entry_price = fill
                cash = 0.0
                trade_log.append({'timestamp': row['timestamp'], 'side': 'BUY', 'price': round(fill, 4), 'qty': round(qty, 6)})
            elif sig == -1 and qty > 0.0:
                fill = price * (1 - fee_rate)
                proceeds = qty * fill
                pnl = proceeds - (qty * entry_price)
                if pnl > 0:
                    wins += 1
                closed_trades += 1
                cash = proceeds
                trade_log.append({'timestamp': row['timestamp'], 'side': 'SELL', 'price': round(fill, 4), 'qty': round(qty, 6), 'pnl': round(pnl, 2)})
                qty = 0.0
            equity_curve.append({'timestamp': row['timestamp'], 'equity': round(cash + qty * price, 2)})
        final_capital = round(cash + qty * float(df.iloc[-1]['close']), 2)
        eq_vals = np.array([p['equity'] for p in equity_curve], dtype=float)
        peaks = np.maximum.accumulate(eq_vals)
        drawdowns = (eq_vals - peaks) / np.where(peaks == 0, 1, peaks)
        max_dd_pct = round(abs(float(drawdowns.min())) * 100.0, 2)
        total_ret_pct = round(((final_capital - initial_capital) / initial_capital) * 100.0, 2)
        win_rate = round((wins / closed_trades) * 100.0, 2) if closed_trades > 0 else 0.0
        run = BacktestRun(
            strategy_type=strategy_type, symbol=symbol, timeframe=timeframe,
            initial_capital=initial_capital, final_capital=final_capital,
            total_return_pct=total_ret_pct, max_drawdown_pct=max_dd_pct,
            win_rate_pct=win_rate, total_trades=len(trade_log),
            metrics={'equity_curve': equity_curve[-100:], 'trades': trade_log[-50:], 'params': strategy.params}
        )
        self.db.add(run)
        await self.db.commit()
        await self.db.refresh(run)
        return run
