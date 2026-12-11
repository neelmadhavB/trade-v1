import pandas as pd
from app.strategies.base import BaseStrategy

class StochasticRSIStrategy(BaseStrategy):
    name = 'stochastic_rsi'
    default_params = {'rsi_period': 14, 'stoch_period': 14, 'k_smooth': 3, 'd_smooth': 3, 'oversold': 20.0, 'overbought': 80.0}

    def generate_signals(self, df: pd.DataFrame) -> pd.Series:
        rp = int(self.params['rsi_period'])
        sp = int(self.params['stoch_period'])
        delta = df['close'].diff()
        gain = delta.clip(lower=0).ewm(alpha=1 / rp, adjust=False).mean()
        loss = (-delta.clip(upper=0)).ewm(alpha=1 / rp, adjust=False).mean()
        rsi = 100 - (100 / (1 + gain / loss.replace(0, 1e-9)))
        min_r = rsi.rolling(sp).min()
        max_r = rsi.rolling(sp).max()
        stoch = ((rsi - min_r) / (max_r - min_r).replace(0, 1e-9)) * 100.0
        k = stoch.rolling(int(self.params['k_smooth'])).mean()
        d = k.rolling(int(self.params['d_smooth'])).mean()
        os_lvl = float(self.params['oversold'])
        ob_lvl = float(self.params['overbought'])
        signals = pd.Series(0, index=df.index, dtype=int)
        signals[(k > d) & (k.shift(1) <= d.shift(1)) & (k < os_lvl)] = 1
        signals[(k < d) & (k.shift(1) >= d.shift(1)) & (k > ob_lvl)] = -1
        return signals
