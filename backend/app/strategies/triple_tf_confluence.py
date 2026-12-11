import pandas as pd
from app.strategies.base import BaseStrategy

class TripleTFConfluenceStrategy(BaseStrategy):
    name = 'triple_tf_confluence'
    default_params = {'hourly_ema': 8, 'daily_ema': 34, 'weekly_ema': 89}

    def generate_signals(self, df: pd.DataFrame) -> pd.Series:
        h_ema = df['close'].ewm(span=int(self.params['hourly_ema']), adjust=False).mean()
        d_ema = df['close'].ewm(span=int(self.params['daily_ema']), adjust=False).mean()
        w_ema = df['close'].ewm(span=int(self.params['weekly_ema']), adjust=False).mean()
        bull_engulf = (df['close'] > df['open']) & (df['close'].shift(1) < df['open'].shift(1)) & (df['close'] >= df['open'].shift(1))
        bear_engulf = (df['close'] < df['open']) & (df['close'].shift(1) > df['open'].shift(1)) & (df['close'] <= df['open'].shift(1))
        signals = pd.Series(0, index=df.index, dtype=int)
        signals[(d_ema > w_ema) & (df['close'] > h_ema) & bull_engulf] = 1
        signals[(d_ema < w_ema) & (df['close'] < h_ema) & bear_engulf] = -1
        return signals
