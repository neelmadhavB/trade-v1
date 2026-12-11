from abc import ABC, abstractmethod
import pandas as pd

class BaseStrategy(ABC):
    name: str = 'base'
    default_params: dict = {}

    def __init__(self, params: dict | None = None):
        self.params = {**self.default_params, **(params or {})}

    @abstractmethod
    def generate_signals(self, df: pd.DataFrame) -> pd.Series:
        '''Returns Series of 1 (BUY), -1 (SELL), or 0 (HOLD) indexed like df.'''
        raise NotImplementedError
