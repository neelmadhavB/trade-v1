import pandas as pd
from app.strategies.base import BaseStrategy

class EMACrossoverStrategy(BaseStrategy):
    name = 'ema_crossover'
    default_params = {'fast_period': 9, 'slow_period': 21}

    def generate_signals(self, df: pd.DataFrame) -> pd.Series:
        fast = int(self.params['fast_period'])
        slow = int(self.params['slow_period'])
        ema_fast = df['close'].ewm(span=fast, adjust=False).mean()
        ema_slow = df['close'].ewm(span=slow, adjust=False).mean()
        signals = pd.Series(0, index=df.index, dtype=int)
        cross_up = (ema_fast > ema_slow) & (ema_fast.shift(1) <= ema_slow.shift(1))
        cross_dn = (ema_fast < ema_slow) & (ema_fast.shift(1) >= ema_slow.shift(1))
        signals[cross_up] = 1
        signals[cross_dn] = -1
        return signals
