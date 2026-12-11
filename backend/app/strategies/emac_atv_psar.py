import pandas as pd
from app.strategies.base import BaseStrategy

class EMACATVPSARStrategy(BaseStrategy):
    name = 'emac_atv_psar'
    default_params = {'fast_ema': 9, 'slow_ema': 21, 'vol_window': 20, 'af_start': 0.02, 'af_max': 0.2}

    def generate_signals(self, df: pd.DataFrame) -> pd.Series:
        ef = df['close'].ewm(span=int(self.params['fast_ema']), adjust=False).mean()
        es = df['close'].ewm(span=int(self.params['slow_ema']), adjust=False).mean()
        atv = df['volume'].rolling(int(self.params['vol_window'])).mean().fillna(0)
        high, low, close = df['high'].to_numpy(), df['low'].to_numpy(), df['close'].to_numpy()
        n = len(df)
        seed = min(5, n) - 1
        bull = bool(close[seed] >= close[0]) if seed > 0 else True
        psar = close.copy()
        psar[0] = float(low[:seed + 1].min()) if bull else float(high[:seed + 1].max())
        ep = float(high[:seed + 1].max()) if bull else float(low[:seed + 1].min())
        af = float(self.params['af_start'])
        for i in range(1, n):
            psar[i] = psar[i - 1] + af * (ep - psar[i - 1])
            if bull:
                if low[i] < psar[i]:
                    bull, psar[i], ep, af = False, ep, low[i], float(self.params['af_start'])
                elif high[i] > ep:
                    ep, af = high[i], min(af + float(self.params['af_start']), float(self.params['af_max']))
            else:
                if high[i] > psar[i]:
                    bull, psar[i], ep, af = True, ep, high[i], float(self.params['af_start'])
                elif low[i] < ep:
                    ep, af = low[i], min(af + float(self.params['af_start']), float(self.params['af_max']))
        psar_s = pd.Series(psar, index=df.index)
        signals = pd.Series(0, index=df.index, dtype=int)
        signals[(ef > es) & (df['close'] > psar_s) & (df['volume'] >= atv * 0.9) & ((ef.shift(1) <= es.shift(1)) | (df['close'].shift(1) <= psar_s.shift(1)))] = 1
        signals[(ef < es) & (df['close'] < psar_s) & ((ef.shift(1) >= es.shift(1)) | (df['close'].shift(1) >= psar_s.shift(1)))] = -1
        return signals
