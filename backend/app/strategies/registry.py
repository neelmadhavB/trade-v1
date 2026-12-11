from app.strategies.adx_ema_rsi_pullback import ADXEMARSIPullbackStrategy
from app.strategies.base import BaseStrategy
from app.strategies.bb_rsi_vol_reversion import BBRSIVolReversionStrategy
from app.strategies.bollinger_breakout import BollingerBreakoutStrategy
from app.strategies.donchian_breakout import DonchianBreakoutStrategy
from app.strategies.ema_crossover import EMACrossoverStrategy
from app.strategies.emac_atv_psar import EMACATVPSARStrategy
from app.strategies.htf_sr_break_retest import HTFSRBreakRetestStrategy
from app.strategies.macd_crossover import MACDCrossoverStrategy
from app.strategies.mtf_pivot_price_action import MTFPivotPriceActionStrategy
from app.strategies.rsi_reversion import RSIReversionStrategy
from app.strategies.stochastic_rsi import StochasticRSIStrategy
from app.strategies.supertrend import SupertrendStrategy
from app.strategies.supertrend_rsi_ema import SupertrendRSIEMAQuorumStrategy
from app.strategies.triple_tf_confluence import TripleTFConfluenceStrategy
from app.strategies.vwap_reversion import VWAPReversionStrategy
from app.strategies.zscore_240ma_momentum import ZScore240MAMomentumStrategy

STRATEGY_REGISTRY: dict[str, type[BaseStrategy]] = {
    EMACrossoverStrategy.name: EMACrossoverStrategy,
    RSIReversionStrategy.name: RSIReversionStrategy,
    BollingerBreakoutStrategy.name: BollingerBreakoutStrategy,
    MACDCrossoverStrategy.name: MACDCrossoverStrategy,
    SupertrendStrategy.name: SupertrendStrategy,
    VWAPReversionStrategy.name: VWAPReversionStrategy,
    DonchianBreakoutStrategy.name: DonchianBreakoutStrategy,
    StochasticRSIStrategy.name: StochasticRSIStrategy,
    MTFPivotPriceActionStrategy.name: MTFPivotPriceActionStrategy,
    HTFSRBreakRetestStrategy.name: HTFSRBreakRetestStrategy,
    TripleTFConfluenceStrategy.name: TripleTFConfluenceStrategy,
    EMACATVPSARStrategy.name: EMACATVPSARStrategy,
    SupertrendRSIEMAQuorumStrategy.name: SupertrendRSIEMAQuorumStrategy,
    BBRSIVolReversionStrategy.name: BBRSIVolReversionStrategy,
    ZScore240MAMomentumStrategy.name: ZScore240MAMomentumStrategy,
    ADXEMARSIPullbackStrategy.name: ADXEMARSIPullbackStrategy,
}

def get_strategy(strategy_type: str, params: dict | None = None) -> BaseStrategy:
    cls = STRATEGY_REGISTRY.get(strategy_type)
    if cls is None:
        raise ValueError(f'Unknown strategy_type: {strategy_type}. Available: {list(STRATEGY_REGISTRY)}')
    return cls(params=params)
