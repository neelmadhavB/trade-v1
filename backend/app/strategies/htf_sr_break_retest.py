import pandas as pd
from app.strategies.base import BaseStrategy
from app.strategies.mtf_pivot_price_action import _htf_levels

class HTFSRBreakRetestStrategy(BaseStrategy):
    name = 'htf_sr_break_retest'
    default_params = {'retest_tol_pct': 0.25}

    def generate_signals(self, df: pd.DataFrame) -> pd.Series:
        tol = float(self.params['retest_tol_pct']) / 100.0
        res_zone, _ = _htf_levels(df, '1D', 32)
        _, sup_zone = _htf_levels(df, '1h', 8)
        broke_above = df['close'].shift(1) > res_zone.shift(1)
        retest_bounce = broke_above & (df['low'] <= res_zone * (1 + tol)) & (df['close'] > res_zone) & (df['close'] > df['open'])
        broke_below = df['close'].shift(1) < sup_zone.shift(1)
        retest_reject = broke_below & (df['high'] >= sup_zone * (1 - tol)) & (df['close'] < sup_zone) & (df['close'] < df['open'])
        signals = pd.Series(0, index=df.index, dtype=int)
        signals[retest_bounce] = 1
        signals[retest_reject] = -1
        return signals
