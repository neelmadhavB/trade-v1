import pandas as pd
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.models.strategy import Strategy
from app.repositories.market_repo import MarketRepository
from app.repositories.strategy_repo import StrategyRepository
from app.schemas.strategy import BacktestRequest, BacktestRead, StrategyCreate, StrategyRead
from app.services.backtest_service import BacktestService
from app.services.market_data_service import MarketDataService
from app.services.strategy_runner import StrategyRunnerService
from app.strategies.registry import STRATEGY_REGISTRY, get_strategy
from shared.constants import CRYPTO_PAIRS, NSE_INDEXES

router = APIRouter(prefix='/api/strategies', tags=['strategies'])

class DetailedBacktestReq(BacktestRequest):
    params: dict | None = None
    stop_loss_pct: float = 0.0
    take_profit_pct: float = 0.0

@router.get('/catalog')
async def strategy_catalog():
    return [{'id': k, 'default_params': cls.default_params} for k, cls in STRATEGY_REGISTRY.items()]

@router.get('', response_model=list[StrategyRead])
async def list_strategies(db: AsyncSession = Depends(get_db)):
    return await StrategyRepository(db).list_strategies()

@router.post('', response_model=StrategyRead)
async def create_strategy(payload: StrategyCreate, db: AsyncSession = Depends(get_db)):
    get_strategy(payload.strategy_type, payload.params)
    strat = Strategy(**payload.model_dump())
    return await StrategyRepository(db).create_strategy(strat)

@router.patch('/{strategy_id}/toggle', response_model=StrategyRead)
async def toggle_strategy(strategy_id: int, db: AsyncSession = Depends(get_db)):
    repo = StrategyRepository(db)
    strat = await repo.get_strategy(strategy_id)
    if not strat:
        raise HTTPException(status_code=404, detail='Strategy not found')
    strat.is_active = not strat.is_active
    await db.commit()
    await db.refresh(strat)
    return strat

@router.post('/run-active')
async def run_active_strategies(db: AsyncSession = Depends(get_db)):
    return await StrategyRunnerService(db).run_all_active()

@router.post('/backtest', response_model=BacktestRead)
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
    m_repo = MarketRepository(db)
    m_svc = MarketDataService(db)
    strat = get_strategy(strategy_type)
    syms = list(NSE_INDEXES.keys()) if market == 'NSE' else list(CRYPTO_PAIRS.keys())
    hits = []
    for sym in syms:
        candles = await m_repo.get_candles(sym, timeframe, limit=250)
        if len(candles) < 30 and auto_sync:
            await m_svc.sync_candles(sym, market, timeframe, '5d')
            candles = await m_repo.get_candles(sym, timeframe, limit=250)
        if len(candles) < 30:
            hits.append({'symbol': sym, 'signal': 0, 'label': 'NO DATA', 'close': None})
            continue
        df = pd.DataFrame([{'timestamp': c.timestamp, 'open': c.open, 'high': c.high, 'low': c.low, 'close': c.close, 'volume': c.volume} for c in candles])
        sig = int(strat.generate_signals(df).iloc[-1])
        hits.append({'symbol': sym, 'signal': sig, 'label': 'BUY' if sig == 1 else ('SELL' if sig == -1 else 'NEUTRAL'), 'close': round(float(df['close'].iloc[-1]), 2)})
    return hits

@router.get('/backtests', response_model=list[BacktestRead])
async def list_backtests(db: AsyncSession = Depends(get_db)):
    return await StrategyRepository(db).list_backtests()
