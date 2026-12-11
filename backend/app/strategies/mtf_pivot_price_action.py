import numpy as np
import pandas as pd
from app.strategies.base import BaseStrategy

class MTFPivotPriceActionStrategy(BaseStrategy):
    name = 'mtf_pivot_price_action'
    default_params = {'daily_bars': 26, 'weekly_bars': 130, 'wick_ratio': 2.0, 'body_ratio': 0.55}

    def generate_signals(self, df: pd.DataFrame) -> pd.Series:
        d_win = min(int(self.params['daily_bars']), max(5, len(df) // 3))
        w_win = min(int(self.params['weekly_bars']), max(10, len(df) // 2))
        d_res = df['high'].rolling(d_win).max().shift(1)
        w_res = df['high'].rolling(w_win).max().shift(1)
        d_sup = df['low'].rolling(d_win).min().shift(1)
        rng = (df['high'] - df['low']).replace(0, 1e-9)
        body = (df['close'] - df['open']).abs()
        upper_wick = df['high'] - df[['open', 'close']].max(axis=1)
        bull_candle = (df['close'] > df['open']) & ((body / rng) >= float(self.params['body_ratio']))
        bear_pin = (upper_wick >= float(self.params['wick_ratio']) * body.replace(0, 1e-9)) & (df['close'] < df['open'])
        signals = pd.Series(0, index=df.index, dtype=int)
        breakout = (df['close'] > d_res) & (df['close'].shift(1) <= d_res.shift(1)) & bull_candle
        rejection = ((df['high'] >= w_res * 0.998) & bear_pin) | ((df['close'] < d_sup) & (df['close'].shift(1) >= d_sup.shift(1)))
        signals[breakout] = 1
        signals[rejection] = -1
        return signals
