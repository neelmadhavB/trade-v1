from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from app.core.config import get_settings
from app.models.portfolio import Portfolio

class PortfolioRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def ensure_default_portfolios(self) -> list[Portfolio]:
        settings = get_settings()
        defaults = [
            {'name': 'NSE Paper Fund', 'market': 'NSE', 'currency': 'INR', 'initial_capital': settings.INITIAL_PAPER_CAPITAL_INR, 'cash_balance': settings.INITIAL_PAPER_CAPITAL_INR},
            {'name': 'Crypto Paper Fund', 'market': 'CRYPTO', 'currency': 'USD', 'initial_capital': settings.INITIAL_PAPER_CAPITAL_USD, 'cash_balance': settings.INITIAL_PAPER_CAPITAL_USD},
        ]
        for d in defaults:
            exists = (await self.db.execute(select(Portfolio).where(Portfolio.name == d['name']))).scalar_one_or_none()
            if not exists:
                self.db.add(Portfolio(**d))
        await self.db.commit()
        return await self.list_portfolios()

    async def list_portfolios(self) -> list[Portfolio]:
        stmt = select(Portfolio).options(selectinload(Portfolio.positions)).execution_options(populate_existing=True).order_by(Portfolio.id)
        return list((await self.db.execute(stmt)).scalars().all())

    async def get_portfolio(self, portfolio_id: int) -> Portfolio | None:
        stmt = select(Portfolio).options(selectinload(Portfolio.positions)).execution_options(populate_existing=True).where(Portfolio.id == portfolio_id)
        return (await self.db.execute(stmt)).scalar_one_or_none()
