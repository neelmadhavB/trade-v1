import pandas as pd
from app.strategies.base import BaseStrategy

class HTFSRBreakRetestStrategy(BaseStrategy):
    name = 'htf_sr_break_retest'
    default_params = {'hourly_bars': 8, 'daily_bars': 32, 'retest_tol_pct': 0.25}

    def generate_signals(self, df: pd.DataFrame) -> pd.Series:
        h_win = min(int(self.params['hourly_bars']), max(4, len(df) // 5))
        d_win = min(int(self.params['daily_bars']), max(8, len(df) // 3))
        tol = float(self.params['retest_tol_pct']) / 100.0
        res_zone = df['high'].rolling(d_win).max().shift(2)
        sup_zone = df['low'].rolling(h_win).min().shift(2)
        broke_above = df['close'].shift(1) > res_zone.shift(1)
        retest_bounce = broke_above & (df['low'] <= res_zone * (1 + tol)) & (df['close'] > res_zone) & (df['close'] > df['open'])
        broke_below = df['close'].shift(1) < sup_zone.shift(1)
        retest_reject = broke_below & (df['high'] >= sup_zone * (1 - tol)) & (df['close'] < sup_zone) & (df['close'] < df['open'])
        signals = pd.Series(0, index=df.index, dtype=int)
        signals[retest_bounce] = 1
        signals[retest_reject] = -1
        return signals
