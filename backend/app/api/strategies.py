import pandas as pd
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.models.strategy import BacktestRun, StrategyConfig
from app.repositories.market_repo import MarketRepository
from app.schemas.strategy import BacktestOut, BacktestRequest, StrategyCreate, StrategyOut
from app.services.backtest_service import BacktestService
from app.services.market_data_service import MarketDataService
from app.services.strategy_runner import StrategyRunnerService
from app.strategies.registry import STRATEGY_REGISTRY, get_strategy
from shared.constants.crypto import SUPPORTED_CRYPTO_PAIRS
from shared.constants.indexes import VALID_NSE_INDEXES

router = APIRouter(prefix='/api/strategies', tags=['Strategies & Backtests'])

class DetailedBacktestReq(BacktestRequest):
    stop_loss_pct: float = 0.0
    take_profit_pct: float = 0.0

@router.get('/available')
async def available_strategies():
    return {k: v.default_params for k, v in STRATEGY_REGISTRY.items()}

@router.get('/catalog')
async def strategy_catalog():
    return [{'id': k, 'default_params': cls.default_params} for k, cls in STRATEGY_REGISTRY.items()]

@router.get('', response_model=list[StrategyOut])
async def list_strategies(db: AsyncSession = Depends(get_db)):
    return list((await db.execute(select(StrategyConfig).order_by(StrategyConfig.id.desc()))).scalars().all())

@router.post('', response_model=StrategyOut)
async def create_strategy(payload: StrategyCreate, db: AsyncSession = Depends(get_db)):
    if payload.strategy_type not in STRATEGY_REGISTRY:
        raise HTTPException(status_code=400, detail=f'Invalid strategy_type: {payload.strategy_type}')
    cfg = StrategyConfig(**payload.model_dump())
    db.add(cfg); await db.commit(); await db.refresh(cfg)
    return cfg

@router.patch('/{strategy_id}/toggle', response_model=StrategyOut)
async def toggle_strategy(strategy_id: int, db: AsyncSession = Depends(get_db)):
    cfg = (await db.execute(select(StrategyConfig).where(StrategyConfig.id == strategy_id))).scalar_one_or_none()
    if not cfg:
        raise HTTPException(status_code=404, detail='Strategy not found')
    cfg.is_active = not cfg.is_active
    await db.commit(); await db.refresh(cfg)
    return cfg

@router.post('/run-active')
async def trigger_active_strategies(db: AsyncSession = Depends(get_db)):
    return {'executions': await StrategyRunnerService(db).run_active_strategies()}

@router.post('/backtest', response_model=BacktestOut)
async def run_backtest(payload: DetailedBacktestReq, db: AsyncSession = Depends(get_db)):
    try:
        return await BacktestService(db).run_backtest(payload.strategy_type, payload.symbol, payload.market, payload.timeframe, payload.initial_capital, params=payload.params, stop_loss_pct=payload.stop_loss_pct, take_profit_pct=payload.take_profit_pct)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))

@router.post('/backtest/detailed')
async def run_detailed_backtest(payload: DetailedBacktestReq, db: AsyncSession = Depends(get_db)):
    try:
        svc = BacktestService(db)
        await svc.run_backtest(payload.strategy_type, payload.symbol, payload.market, payload.timeframe, payload.initial_capital, params=payload.params, stop_loss_pct=payload.stop_loss_pct, take_profit_pct=payload.take_profit_pct)
        return await svc.simulate_metrics(payload.strategy_type, payload.symbol, payload.market, payload.timeframe, payload.initial_capital, params=payload.params, stop_loss_pct=payload.stop_loss_pct, take_profit_pct=payload.take_profit_pct)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))

@router.post('/tournament')
async def run_tournament(payload: DetailedBacktestReq, db: AsyncSession = Depends(get_db)):
    svc = BacktestService(db)
    results = []
    for name in STRATEGY_REGISTRY:
        try:
            m = await svc.simulate_metrics(name, payload.symbol, payload.market, payload.timeframe, payload.initial_capital, stop_loss_pct=payload.stop_loss_pct, take_profit_pct=payload.take_profit_pct)
            results.append({k: v for k, v in m.items() if k not in ('equity_curve', 'markers')})
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc))
    results.sort(key=lambda x: (x['total_return_pct'], x['sharpe_ratio']), reverse=True)
    return results

@router.get('/scanner')
async def scan_market(market: str = 'NSE', timeframe: str = '15m', strategy_type: str = 'emac_atv_psar', auto_sync: bool = True, db: AsyncSession = Depends(get_db)):
    m_repo, m_svc, strat = MarketRepository(db), MarketDataService(db), get_strategy(strategy_type)
    syms = list(VALID_NSE_INDEXES.keys()) if market == 'NSE' else list(SUPPORTED_CRYPTO_PAIRS.keys())
    hits = []
    for sym in syms:
        candles = await m_repo.get_candles(sym, timeframe, limit=250)
        if len(candles) < 30 and auto_sync:
            await m_svc.sync_ohlcv(sym, market, timeframe, '5d')
            candles = await m_repo.get_candles(sym, timeframe, limit=250)
        if len(candles) < 30:
            hits.append({'symbol': sym, 'signal': 0, 'label': 'NO DATA', 'close': None}); continue
        df = pd.DataFrame([{'timestamp': c.timestamp, 'open': c.open, 'high': c.high, 'low': c.low, 'close': c.close, 'volume': c.volume} for c in candles])
        sig = int(strat.generate_signals(df).iloc[-1])
        hits.append({'symbol': sym, 'signal': sig, 'label': 'BUY' if sig == 1 else ('SELL' if sig == -1 else 'NEUTRAL'), 'close': round(float(df['close'].iloc[-1]), 2)})
    return hits

@router.get('/backtests', response_model=list[BacktestOut])
async def list_backtests(db: AsyncSession = Depends(get_db)):
    return list((await db.execute(select(BacktestRun).order_by(BacktestRun.created_at.desc()).limit(50))).scalars().all())
