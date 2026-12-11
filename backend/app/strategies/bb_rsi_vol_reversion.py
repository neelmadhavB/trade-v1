import pandas as pd
from app.strategies.base import BaseStrategy

class BBRSIVolReversionStrategy(BaseStrategy):
    name = 'bb_rsi_vol_reversion'
    default_params = {'bb_period': 20, 'bb_std': 2.0, 'rsi_period': 14, 'rsi_buy': 35.0, 'rsi_sell': 65.0}

    def generate_signals(self, df: pd.DataFrame) -> pd.Series:
        p = int(self.params['bb_period'])
        mid = df['close'].rolling(p).mean()
        std = df['close'].rolling(p).std(ddof=0)
        lower, upper = mid - float(self.params['bb_std']) * std, mid + float(self.params['bb_std']) * std
        delta = df['close'].diff()
        gain = delta.clip(lower=0).ewm(alpha=1 / int(self.params['rsi_period']), adjust=False).mean()
        loss = (-delta.clip(upper=0)).ewm(alpha=1 / int(self.params['rsi_period']), adjust=False).mean()
        rsi = 100 - (100 / (1 + gain / loss.replace(0, 1e-9)))
        vol_ok = df['volume'] >= df['volume'].rolling(p).mean().fillna(0)
        signals = pd.Series(0, index=df.index, dtype=int)
        signals[(df['close'] <= lower) & (rsi < float(self.params['rsi_buy'])) & vol_ok] = 1
        signals[(df['close'] >= upper) & (rsi > float(self.params['rsi_sell']))] = -1
        return signals
