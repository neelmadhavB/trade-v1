import numpy as np
import pandas as pd
from app.strategies.base import BaseStrategy

class SupertrendStrategy(BaseStrategy):
    name = 'supertrend'
    default_params = {'period': 10, 'multiplier': 3.0}

    def generate_signals(self, df: pd.DataFrame) -> pd.Series:
        period = int(self.params['period'])
        mult = float(self.params['multiplier'])
        hl2 = (df['high'] + df['low']) / 2.0
        prev_close = df['close'].shift(1)
        tr = pd.concat([df['high'] - df['low'], (df['high'] - prev_close).abs(), (df['low'] - prev_close).abs()], axis=1).max(axis=1)
        atr = tr.ewm(alpha=1 / period, adjust=False).mean()
        upper = (hl2 + mult * atr).to_numpy()
        lower = (hl2 - mult * atr).to_numpy()
        close = df['close'].to_numpy()
        n = len(df)
        trend = np.ones(n, dtype=int)
        for i in range(1, n):
            if close[i] > upper[i - 1]:
                trend[i] = 1
            elif close[i] < lower[i - 1]:
                trend[i] = -1
            else:
                trend[i] = trend[i - 1]
                if trend[i] == 1 and lower[i] < lower[i - 1]:
                    lower[i] = lower[i - 1]
                if trend[i] == -1 and upper[i] > upper[i - 1]:
                    upper[i] = upper[i - 1]
        t_ser = pd.Series(trend, index=df.index)
        signals = pd.Series(0, index=df.index, dtype=int)
        signals[(t_ser == 1) & (t_ser.shift(1) == -1)] = 1
        signals[(t_ser == -1) & (t_ser.shift(1) == 1)] = -1
        return signals
