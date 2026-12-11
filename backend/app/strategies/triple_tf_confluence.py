import pandas as pd
from app.strategies.base import BaseStrategy

def _htf_ema(df: pd.DataFrame, rule: str, span: int) -> pd.Series:
    if 'timestamp' in df.columns:
        ts = pd.to_datetime(df['timestamp'])
        ser = df.assign(_ts=ts).set_index('_ts')['close'].resample(rule).last().dropna()
        if len(ser) >= 3:
            ema = ser.ewm(span=span, adjust=False).mean().shift(1).reindex(ts, method='ffill').bfill()
            return pd.Series(ema.to_numpy(), index=df.index)
    return df['close'].ewm(span=span * 6, adjust=False).mean()

class TripleTFConfluenceStrategy(BaseStrategy):
    name = 'triple_tf_confluence'
    default_params = {'hourly_ema': 8, 'daily_ema': 10, 'weekly_ema': 6}

    def generate_signals(self, df: pd.DataFrame) -> pd.Series:
        h_ema = _htf_ema(df, '1h', int(self.params['hourly_ema']))
        d_ema = _htf_ema(df, '1D', int(self.params['daily_ema']))
        w_ema = _htf_ema(df, '1W', int(self.params['weekly_ema']))
        bull_engulf = (df['close'] > df['open']) & (df['close'].shift(1) < df['open'].shift(1)) & (df['close'] >= df['open'].shift(1))
        bear_engulf = (df['close'] < df['open']) & (df['close'].shift(1) > df['open'].shift(1)) & (df['close'] <= df['open'].shift(1))
        signals = pd.Series(0, index=df.index, dtype=int)
        signals[(d_ema > w_ema) & (df['close'] > h_ema) & bull_engulf] = 1
        signals[(d_ema < w_ema) & (df['close'] < h_ema) & bear_engulf] = -1
        return signals
