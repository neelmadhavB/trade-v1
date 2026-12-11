import pandas as pd
from app.strategies.base import BaseStrategy

class RSIReversionStrategy(BaseStrategy):
    name = 'rsi_reversion'
    default_params = {'period': 14, 'oversold': 30.0, 'overbought': 70.0}

    def generate_signals(self, df: pd.DataFrame) -> pd.Series:
        period = int(self.params['period'])
        oversold = float(self.params['oversold'])
        overbought = float(self.params['overbought'])
        delta = df['close'].diff()
        gain = delta.clip(lower=0).ewm(alpha=1 / period, adjust=False).mean()
        loss = (-delta.clip(upper=0)).ewm(alpha=1 / period, adjust=False).mean()
        rs = gain / loss.replace(0, 1e-9)
        rsi = 100 - (100 / (1 + rs))
        signals = pd.Series(0, index=df.index, dtype=int)
        signals[(rsi < oversold) & (rsi.shift(1) >= oversold)] = 1
        signals[(rsi > overbought) & (rsi.shift(1) <= overbought)] = -1
        return signals
