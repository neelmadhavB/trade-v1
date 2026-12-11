from app.strategies.base import BaseStrategy
from app.strategies.bollinger_breakout import BollingerBreakoutStrategy
from app.strategies.ema_crossover import EMACrossoverStrategy
from app.strategies.rsi_reversion import RSIReversionStrategy

STRATEGY_REGISTRY: dict[str, type[BaseStrategy]] = {
    EMACrossoverStrategy.name: EMACrossoverStrategy,
    RSIReversionStrategy.name: RSIReversionStrategy,
    BollingerBreakoutStrategy.name: BollingerBreakoutStrategy,
}

def get_strategy(strategy_type: str, params: dict | None = None) -> BaseStrategy:
    cls = STRATEGY_REGISTRY.get(strategy_type)
    if cls is None:
        raise ValueError(f'Unknown strategy_type: {strategy_type}. Available: {list(STRATEGY_REGISTRY)}')
    return cls(params=params)
