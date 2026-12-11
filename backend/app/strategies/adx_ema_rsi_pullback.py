import pandas as pd
from app.strategies.base import BaseStrategy

class ADXEMARSIPullbackStrategy(BaseStrategy):
    name = 'adx_ema_rsi_pullback'
    default_params = {'adx_period': 14, 'adx_min': 20.0, 'ema_period': 50, 'rsi_period': 14}

    def generate_signals(self, df: pd.DataFrame) -> pd.Series:
        ap = int(self.params['adx_period'])
        prev_c = df['close'].shift(1)
        tr = pd.concat([df['high'] - df['low'], (df['high'] - prev_c).abs(), (df['low'] - prev_c).abs()], axis=1).max(axis=1)
        up_move = df['high'].diff()
        dn_move = -df['low'].diff()
        plus_dm = up_move.where((up_move > dn_move) & (up_move > 0), 0.0)
        minus_dm = dn_move.where((dn_move > up_move) & (dn_move > 0), 0.0)
        atr = tr.ewm(alpha=1 / ap, adjust=False).mean().replace(0, 1e-9)
        plus_di = 100 * (plus_dm.ewm(alpha=1 / ap, adjust=False).mean() / atr)
        minus_di = 100 * (minus_dm.ewm(alpha=1 / ap, adjust=False).mean() / atr)
        dx = (100 * (plus_di - minus_di).abs() / (plus_di + minus_di).replace(0, 1e-9))
        adx = dx.ewm(alpha=1 / ap, adjust=False).mean()
        ema = df['close'].ewm(span=min(int(self.params['ema_period']), max(15, len(df) // 3)), adjust=False).mean()
        delta = df['close'].diff()
        gain = delta.clip(lower=0).ewm(alpha=1 / int(self.params['rsi_period']), adjust=False).mean()
        loss = (-delta.clip(upper=0)).ewm(alpha=1 / int(self.params['rsi_period']), adjust=False).mean()
        rsi = 100 - (100 / (1 + gain / loss.replace(0, 1e-9)))
        signals = pd.Series(0, index=df.index, dtype=int)
        signals[(adx >= float(self.params['adx_min'])) & (df['close'] > ema) & (rsi >= 40) & (rsi <= 55) & (rsi.shift(1) < 40)] = 1
        signals[(df['close'] < ema) | (rsi > 72)] = -1
        return signals
