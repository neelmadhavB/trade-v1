from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.models.strategy import BacktestRun, StrategyConfig
from app.schemas.strategy import BacktestOut, BacktestRequest, StrategyCreate, StrategyOut
from app.services.backtest_service import BacktestService
from app.services.strategy_runner import StrategyRunnerService
from app.strategies.registry import STRATEGY_REGISTRY

router = APIRouter(prefix='/api/strategies', tags=['Strategies & Backtests'])

@router.get('/available')
async def available_strategies():
    return {k: v.default_params for k, v in STRATEGY_REGISTRY.items()}

@router.get('', response_model=list[StrategyOut])
async def list_strategies(db: AsyncSession = Depends(get_db)):
    return list((await db.execute(select(StrategyConfig).order_by(StrategyConfig.id.desc()))).scalars().all())

@router.post('', response_model=StrategyOut)
async def create_strategy(payload: StrategyCreate, db: AsyncSession = Depends(get_db)):
    if payload.strategy_type not in STRATEGY_REGISTRY:
        raise HTTPException(status_code=400, detail=f'Invalid strategy_type: {payload.strategy_type}')
    cfg = StrategyConfig(**payload.model_dump())
    db.add(cfg)
    await db.commit()
    await db.refresh(cfg)
    return cfg

@router.patch('/{strategy_id}/toggle', response_model=StrategyOut)
async def toggle_strategy(strategy_id: int, db: AsyncSession = Depends(get_db)):
    cfg = (await db.execute(select(StrategyConfig).where(StrategyConfig.id == strategy_id))).scalar_one_or_none()
    if not cfg:
        raise HTTPException(status_code=404, detail='Strategy not found')
    cfg.is_active = not cfg.is_active
    await db.commit()
    await db.refresh(cfg)
    return cfg

@router.post('/run-active')
async def trigger_active_strategies(db: AsyncSession = Depends(get_db)):
    return {'executions': await StrategyRunnerService(db).run_active_strategies()}

@router.post('/backtest', response_model=BacktestOut)
async def run_backtest(payload: BacktestRequest, db: AsyncSession = Depends(get_db)):
    try:
        return await BacktestService(db).run_backtest(payload.strategy_type, payload.symbol, payload.market, payload.timeframe, payload.initial_capital, payload.params)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))

@router.get('/backtests', response_model=list[BacktestOut])
async def list_backtests(db: AsyncSession = Depends(get_db)):
    return list((await db.execute(select(BacktestRun).order_by(BacktestRun.created_at.desc()).limit(50))).scalars().all())
