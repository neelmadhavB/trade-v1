import asyncio
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.cron import LAST_TICK_STATE, router as cron_router
from app.api.market import router as market_router
from app.api.portfolios import router as portfolios_router
from app.api.strategies import router as strategies_router
from app.core.database import AsyncSessionLocal, Base, engine
from app.core.guardrails import SystemConfig, TradeAnalysis, get_or_seed_system_config
import app.models
from app.repositories.portfolio_repo import PortfolioRepository

@asynccontextmanager
async def lifespan(app: FastAPI):
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    async with AsyncSessionLocal() as db:
        await PortfolioRepository(db).ensure_default_portfolios()
        await get_or_seed_system_config(db, "NSE_BSE")
        await get_or_seed_system_config(db, "CRYPTO")
    try:
        yield
    except asyncio.CancelledError:
        pass

app = FastAPI(title='Neel Auto Paper Trader API', version='1.0.0', lifespan=lifespan)
app.add_middleware(CORSMiddleware, allow_origins=['*'], allow_credentials=True, allow_methods=['*'], allow_headers=['*'])
app.include_router(market_router)
app.include_router(portfolios_router)
app.include_router(strategies_router)
app.include_router(cron_router)

@app.get('/health')
async def health():
    return {
        'status': 'ok',
        'service': 'neel-auto-paper-trader',
        'scheduler': LAST_TICK_STATE,
    }
