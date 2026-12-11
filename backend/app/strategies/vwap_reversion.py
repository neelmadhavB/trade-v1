import pandas as pd
from app.strategies.base import BaseStrategy

class VWAPReversionStrategy(BaseStrategy):
    name = 'vwap_reversion'
    default_params = {'window': 20, 'band_mult': 1.5}

    def generate_signals(self, df: pd.DataFrame) -> pd.Series:
        w = int(self.params['window'])
        mult = float(self.params['band_mult'])
        tp = (df['high'] + df['low'] + df['close']) / 3.0
        vol = df['volume'].replace(0, 1.0)
        vwap = (tp * vol).rolling(w).sum() / vol.rolling(w).sum()
        std = tp.rolling(w).std(ddof=0)
        lower = vwap - mult * std
        upper = vwap + mult * std
        signals = pd.Series(0, index=df.index, dtype=int)
        signals[(df['close'] < lower) & (df['close'].shift(1) >= lower.shift(1))] = 1
        signals[(df['close'] > upper) & (df['close'].shift(1) <= upper.shift(1))] = -1
        return signals
