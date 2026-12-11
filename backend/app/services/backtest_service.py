import math
import numpy as np
import pandas as pd
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.strategy import BacktestRun
from app.repositories.market_repo import MarketRepository
from app.strategies.registry import get_strategy

def _fee(market: str, side: str, notional: float) -> float:
    if market == 'NSE':
        brok = min(20.0, notional * 0.0003)
        txn = notional * 0.0000307
        sebi = notional * 0.000001
        stt = notional * 0.00025 if side == 'SELL' else 0.0
        stamp = notional * 0.00003 if side == 'BUY' else 0.0
        gst = 0.18 * (brok + txn + sebi)
        return brok + txn + sebi + stt + stamp + gst
    return notional * 0.001

class BacktestService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.market_repo = MarketRepository(db)

    async def simulate_metrics(self, strategy_type: str, symbol: str, market: str, timeframe: str, initial_capital: float, params: dict | None = None, stop_loss_pct: float = 0.0, take_profit_pct: float = 0.0) -> dict:
        candles = await self.market_repo.get_candles(symbol, timeframe, limit=1500)
        if len(candles) < 30:
            raise ValueError(f'Need at least 30 candles for {symbol} ({timeframe}); sync market data first.')
        df = pd.DataFrame([{'timestamp': c.timestamp, 'open': c.open, 'high': c.high, 'low': c.low, 'close': c.close, 'volume': c.volume} for c in candles])
        strat = get_strategy(strategy_type, params=params)
        raw_sig = strat.generate_signals(df).shift(1).fillna(0).astype(int)
        cash, qty, entry_px, wins, losses, gross_win, gross_loss, trades = initial_capital, 0.0, 0.0, 0, 0, 0.0, 0.0, 0
        equity_curve, markers = [], []
        for i in range(len(df)):
            o, h, l, c, sig = float(df.loc[i, 'open']), float(df.loc[i, 'high']), float(df.loc[i, 'low']), float(df.loc[i, 'close']), int(raw_sig.iloc[i])
            ts = df.loc[i, 'timestamp'].isoformat()
            if qty > 0:
                exit_px = None
                sl_px = entry_px * (1 - stop_loss_pct / 100.0)
                tp_px = entry_px * (1 + take_profit_pct / 100.0)
                if stop_loss_pct > 0 and l <= sl_px:
                    exit_px = min(o, sl_px)
                elif take_profit_pct > 0 and h >= tp_px:
                    exit_px = max(o, tp_px)
                elif sig == -1:
                    exit_px = o * 0.9995
                if exit_px is not None:
                    notional = qty * exit_px
                    fee = _fee(market, 'SELL', notional)
                    pnl = (exit_px - entry_px) * qty - fee
                    cash += notional - fee
                    if pnl >= 0: wins += 1; gross_win += pnl
                    else: losses += 1; gross_loss += abs(pnl)
                    qty, entry_px, trades = 0.0, 0.0, trades + 1
                    markers.append({'ts': ts, 'side': 'SELL', 'price': round(exit_px, 2)})
            elif sig == 1 and cash > 0:
                buy_px = o * 1.0005
                max_qty = (cash * 0.98) / buy_px
                if max_qty > 0:
                    notional = max_qty * buy_px
                    fee = _fee(market, 'BUY', notional)
                    cash -= notional + fee
                    qty, entry_px, trades = max_qty, buy_px, trades + 1
                    markers.append({'ts': ts, 'side': 'BUY', 'price': round(buy_px, 2)})
            equity_curve.append({'ts': ts, 'equity': round(cash + qty * c, 2), 'close': round(c, 2)})
        eq = np.array([e['equity'] for e in equity_curve], dtype=float)
        peak = np.maximum.accumulate(eq)
        max_dd = float(np.max((peak - eq) / np.where(peak == 0, 1, peak)) * 100.0)
        rets = np.diff(eq) / np.where(eq[:-1] == 0, 1, eq[:-1])
        sharpe = float((np.mean(rets) / np.std(rets)) * math.sqrt(252)) if len(rets) > 2 and np.std(rets) > 0 else 0.0
        closed = wins + losses
        win_rate = round((wins / closed) * 100.0, 1) if closed > 0 else 0.0
        pf = round(gross_win / gross_loss, 2) if gross_loss > 0 else (9.99 if gross_win > 0 else 0.0)
        final_eq = float(eq[-1])
        ret_pct = round(((final_eq - initial_capital) / initial_capital) * 100.0, 2)
        return {'strategy_type': strategy_type, 'symbol': symbol, 'market': market, 'timeframe': timeframe, 'initial_capital': initial_capital, 'final_capital': round(final_eq, 2), 'total_return_pct': ret_pct, 'max_drawdown_pct': round(max_dd, 2), 'total_trades': trades, 'win_rate_pct': win_rate, 'profit_factor': pf, 'sharpe_ratio': round(sharpe, 2), 'equity_curve': equity_curve[-80:], 'markers': markers[-40:]}

    async def run_backtest(self, strategy_type: str, symbol: str, market: str, timeframe: str, initial_capital: float, params: dict | None = None, stop_loss_pct: float = 0.0, take_profit_pct: float = 0.0) -> BacktestRun:
        m = await self.simulate_metrics(strategy_type, symbol, market, timeframe, initial_capital, params=params, stop_loss_pct=stop_loss_pct, take_profit_pct=take_profit_pct)
        run = BacktestRun(strategy_type=strategy_type, symbol=symbol, timeframe=timeframe, initial_capital=initial_capital, final_capital=m['final_capital'], total_return_pct=m['total_return_pct'], max_drawdown_pct=m['max_drawdown_pct'], win_rate_pct=m['win_rate_pct'], total_trades=m['total_trades'], metrics={'sharpe_ratio': m['sharpe_ratio'], 'profit_factor': m['profit_factor']})
        self.db.add(run); await self.db.commit(); await self.db.refresh(run)
        return run
