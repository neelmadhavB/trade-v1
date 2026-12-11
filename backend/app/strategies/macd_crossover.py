import pandas as pd
from app.strategies.base import BaseStrategy

class MACDCrossoverStrategy(BaseStrategy):
    name = 'macd_crossover'
    default_params = {'fast_period': 12, 'slow_period': 26, 'signal_period': 9}

    def generate_signals(self, df: pd.DataFrame) -> pd.Series:
        fast = df['close'].ewm(span=int(self.params['fast_period']), adjust=False).mean()
        slow = df['close'].ewm(span=int(self.params['slow_period']), adjust=False).mean()
        macd = fast - slow
        sig_line = macd.ewm(span=int(self.params['signal_period']), adjust=False).mean()
        signals = pd.Series(0, index=df.index, dtype=int)
        signals[(macd > sig_line) & (macd.shift(1) <= sig_line.shift(1))] = 1
        signals[(macd < sig_line) & (macd.shift(1) >= sig_line.shift(1))] = -1
        return signals
