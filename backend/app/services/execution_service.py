from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.config import get_settings
from app.models.portfolio import Position
from app.models.trading import Order, Trade
from app.repositories.market_repo import MarketRepository
from app.repositories.portfolio_repo import PortfolioRepository

class ExecutionService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.settings = get_settings()
        self.market_repo = MarketRepository(db)
        self.portfolio_repo = PortfolioRepository(db)

    async def place_order(self, portfolio_id: int, symbol: str, side: str, quantity: float, order_type: str = 'MARKET', limit_price: float | None = None, strategy_id: int | None = None) -> tuple[Order, Trade]:
        portfolio = await self.portfolio_repo.get_portfolio(portfolio_id)
        if not portfolio:
            raise ValueError(f'Portfolio {portfolio_id} not found')
        ref_price = limit_price if (order_type.upper() == 'LIMIT' and limit_price) else await self.market_repo.get_latest_price(symbol)
        if not ref_price or ref_price <= 0:
            raise ValueError(f'No market price available for {symbol}. Sync market data first.')
        side_u = side.upper()
        slip_rate = self.settings.DEFAULT_SLIPPAGE_BPS / 10000.0
        brok_rate = self.settings.DEFAULT_BROKERAGE_BPS / 10000.0
        exec_price = round(ref_price * (1 + slip_rate) if side_u == 'BUY' else ref_price * (1 - slip_rate), 4)
        notional = exec_price * quantity
        slippage_cost = round(abs(exec_price - ref_price) * quantity, 4)
        brokerage_cost = round(notional * brok_rate, 4)
        total_fees = round(slippage_cost + brokerage_cost, 4)
        pos_stmt = select(Position).where(Position.portfolio_id == portfolio_id, Position.symbol == symbol)
        position = (await self.db.execute(pos_stmt)).scalar_one_or_none()
        realized_pnl = 0.0
        if side_u == 'BUY':
            total_debit = notional + brokerage_cost
            if portfolio.cash_balance < total_debit:
                raise ValueError(f'Insufficient cash: need {total_debit:.2f}, available {portfolio.cash_balance:.2f}')
            portfolio.cash_balance = round(portfolio.cash_balance - total_debit, 4)
            if position:
                new_qty = position.quantity + quantity
                position.avg_entry_price = round(((position.quantity * position.avg_entry_price) + notional) / new_qty, 4)
                position.quantity = round(new_qty, 6)
                position.last_price = exec_price
                position.unrealized_pnl = round((exec_price - position.avg_entry_price) * position.quantity, 4)
            else:
                position = Position(portfolio_id=portfolio_id, symbol=symbol, quantity=round(quantity, 6), avg_entry_price=exec_price, last_price=exec_price, unrealized_pnl=0.0)
                self.db.add(position)
        elif side_u == 'SELL':
            if not position or position.quantity < quantity:
                avail = position.quantity if position else 0.0
                raise ValueError(f'Insufficient position for {symbol}: need {quantity}, available {avail}')
            net_credit = notional - brokerage_cost
            realized_pnl = round((exec_price - position.avg_entry_price) * quantity - brokerage_cost, 4)
            portfolio.cash_balance = round(portfolio.cash_balance + net_credit, 4)
            portfolio.realized_pnl = round(portfolio.realized_pnl + realized_pnl, 4)
            rem_qty = round(position.quantity - quantity, 6)
            if rem_qty <= 1e-8:
                await self.db.delete(position)
            else:
                position.quantity = rem_qty
                position.last_price = exec_price
                position.unrealized_pnl = round((exec_price - position.avg_entry_price) * rem_qty, 4)
        else:
            raise ValueError(f'Unsupported side: {side}')
        order = Order(portfolio_id=portfolio_id, strategy_id=strategy_id, symbol=symbol, side=side_u, order_type=order_type.upper(), quantity=quantity, limit_price=limit_price, filled_price=exec_price, status='FILLED', fees=total_fees)
        self.db.add(order)
        await self.db.flush()
        trade = Trade(order_id=order.id, portfolio_id=portfolio_id, symbol=symbol, side=side_u, quantity=quantity, execution_price=exec_price, slippage_cost=slippage_cost, brokerage_cost=brokerage_cost, realized_pnl=realized_pnl)
        self.db.add(trade)
        await self.db.commit()
        await self.db.refresh(order)
        await self.db.refresh(trade)
        return order, trade

    async def mark_to_market(self, portfolio_id: int) -> None:
        portfolio = await self.portfolio_repo.get_portfolio(portfolio_id)
        if not portfolio:
            return
        for pos in portfolio.positions:
            latest = await self.market_repo.get_latest_price(pos.symbol)
            if latest:
                pos.last_price = latest
                pos.unrealized_pnl = round((latest - pos.avg_entry_price) * pos.quantity, 4)
        await self.db.commit()
