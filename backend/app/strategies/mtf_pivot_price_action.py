import pandas as pd
from app.strategies.base import BaseStrategy

def _htf_levels(df: pd.DataFrame, rule: str, fallback_bars: int) -> tuple[pd.Series, pd.Series]:
    if 'timestamp' in df.columns:
        ts = pd.to_datetime(df['timestamp'])
        tmp = df.assign(_ts=ts).set_index('_ts')
        agg = tmp.resample(rule).agg({'high': 'max', 'low': 'min'}).dropna().shift(1)
        if len(agg) >= 2:
            hi = agg['high'].reindex(ts, method='ffill').to_numpy()
            lo = agg['low'].reindex(ts, method='ffill').to_numpy()
            return pd.Series(hi, index=df.index), pd.Series(lo, index=df.index)
    w = min(fallback_bars, max(5, len(df) // 3))
    return df['high'].rolling(w).max().shift(1), df['low'].rolling(w).min().shift(1)

class MTFPivotPriceActionStrategy(BaseStrategy):
    name = 'mtf_pivot_price_action'
    default_params = {'wick_ratio': 2.0, 'body_ratio': 0.55}

    def generate_signals(self, df: pd.DataFrame) -> pd.Series:
        d_res, d_sup = _htf_levels(df, '1D', 26)
        w_res, _ = _htf_levels(df, '1W', 130)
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
