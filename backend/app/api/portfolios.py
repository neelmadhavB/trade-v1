from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.models.trading import Order, Trade
from app.repositories.portfolio_repo import PortfolioRepository
from app.schemas.portfolio import PortfolioOut
from app.schemas.trading import OrderCreate, OrderOut, TradeOut
from app.services.execution_service import ExecutionService

router = APIRouter(prefix='/api/portfolios', tags=['Portfolios & Orders'])

@router.get('', response_model=list[PortfolioOut])
async def list_portfolios(db: AsyncSession = Depends(get_db)):
    return await PortfolioRepository(db).list_portfolios()

@router.post('/{portfolio_id}/mark-to-market', response_model=PortfolioOut)
async def refresh_mark_to_market(portfolio_id: int, db: AsyncSession = Depends(get_db)):
    exec_svc = ExecutionService(db)
    await exec_svc.mark_to_market(portfolio_id)
    portfolio = await PortfolioRepository(db).get_portfolio(portfolio_id)
    if not portfolio:
        raise HTTPException(status_code=404, detail='Portfolio not found')
    return portfolio

@router.post('/orders', response_model=OrderOut)
async def submit_order(payload: OrderCreate, db: AsyncSession = Depends(get_db)):
    try:
        order, _ = await ExecutionService(db).place_order(payload.portfolio_id, payload.symbol, payload.side, payload.quantity, payload.order_type, payload.limit_price, payload.strategy_id)
        return order
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))

@router.get('/{portfolio_id}/orders', response_model=list[OrderOut])
async def list_orders(portfolio_id: int, db: AsyncSession = Depends(get_db)):
    stmt = select(Order).where(Order.portfolio_id == portfolio_id).order_by(Order.created_at.desc()).limit(100)
    return list((await db.execute(stmt)).scalars().all())

@router.get('/{portfolio_id}/trades', response_model=list[TradeOut])
async def list_trades(portfolio_id: int, db: AsyncSession = Depends(get_db)):
    stmt = select(Trade).where(Trade.portfolio_id == portfolio_id).order_by(Trade.executed_at.desc()).limit(100)
    return list((await db.execute(stmt)).scalars().all())
