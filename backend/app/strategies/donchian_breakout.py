import pandas as pd
from app.strategies.base import BaseStrategy

class DonchianBreakoutStrategy(BaseStrategy):
    name = 'donchian_breakout'
    default_params = {'entry_period': 20, 'exit_period': 10}

    def generate_signals(self, df: pd.DataFrame) -> pd.Series:
        ep = int(self.params['entry_period'])
        xp = int(self.params['exit_period'])
        upper = df['high'].rolling(ep).max().shift(1)
        lower = df['low'].rolling(xp).min().shift(1)
        signals = pd.Series(0, index=df.index, dtype=int)
        signals[(df['close'] > upper) & (df['close'].shift(1) <= upper.shift(1))] = 1
        signals[(df['close'] < lower) & (df['close'].shift(1) >= lower.shift(1))] = -1
        return signals
