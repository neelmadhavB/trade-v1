import pandas as pd
from app.strategies.base import BaseStrategy

class BollingerBreakoutStrategy(BaseStrategy):
    name = 'bollinger_breakout'
    default_params = {'period': 20, 'std_dev': 2.0}

    def generate_signals(self, df: pd.DataFrame) -> pd.Series:
        period = int(self.params['period'])
        mult = float(self.params['std_dev'])
        mid = df['close'].rolling(window=period).mean()
        std = df['close'].rolling(window=period).std(ddof=0)
        upper = mid + mult * std
        lower = mid - mult * std
        signals = pd.Series(0, index=df.index, dtype=int)
        signals[(df['close'] > upper) & (df['close'].shift(1) <= upper.shift(1))] = 1
        signals[(df['close'] < lower) & (df['close'].shift(1) >= lower.shift(1))] = -1
        return signals
