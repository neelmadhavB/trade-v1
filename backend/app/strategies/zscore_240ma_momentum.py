import pandas as pd
from app.strategies.base import BaseStrategy

class ZScore240MAMomentumStrategy(BaseStrategy):
    name = 'zscore_240ma_momentum'
    default_params = {'z_window': 30, 'ma_period': 100, 'entry_z': -1.5, 'exit_z': 1.5}

    def generate_signals(self, df: pd.DataFrame) -> pd.Series:
        zw = min(int(self.params['z_window']), max(10, len(df) // 4))
        mp = min(int(self.params['ma_period']), max(20, len(df) // 2))
        ma = df['close'].rolling(mp).mean()
        mean_z = df['close'].rolling(zw).mean()
        std_z = df['close'].rolling(zw).std(ddof=0).replace(0, 1e-9)
        z = (df['close'] - mean_z) / std_z
        signals = pd.Series(0, index=df.index, dtype=int)
        signals[(df['close'] > ma) & (z <= float(self.params['entry_z'])) & (z.shift(1) > float(self.params['entry_z']))] = 1
        signals[(z >= float(self.params['exit_z'])) | (df['close'] < ma * 0.985)] = -1
        return signals
