import pandas as pd
from app.strategies.base import BaseStrategy
from app.strategies.ema_crossover import EMACrossoverStrategy
from app.strategies.rsi_reversion import RSIReversionStrategy
from app.strategies.supertrend import SupertrendStrategy

class SupertrendRSIEMAQuorumStrategy(BaseStrategy):
    name = 'supertrend_rsi_ema'
    default_params = {'st_period': 10, 'st_mult': 3.0, 'rsi_period': 14, 'fast_ema': 9, 'slow_ema': 21}

    def generate_signals(self, df: pd.DataFrame) -> pd.Series:
        s_st = SupertrendStrategy({'period': self.params['st_period'], 'multiplier': self.params['st_mult']}).generate_signals(df)
        s_rsi = RSIReversionStrategy({'period': self.params['rsi_period'], 'oversold': 35.0, 'overbought': 65.0}).generate_signals(df)
        s_ema = EMACrossoverStrategy({'fast_period': self.params['fast_ema'], 'slow_period': self.params['slow_ema']}).generate_signals(df)
        votes = s_st.replace(0, pd.NA).ffill().fillna(0) + s_ema.replace(0, pd.NA).ffill().fillna(0) + s_rsi
        sig = pd.Series(0, index=df.index, dtype=int)
        sig[(votes >= 2) & (votes.shift(1) < 2)] = 1; sig[(votes <= -2) & (votes.shift(1) > -2)] = -1
        return sig
