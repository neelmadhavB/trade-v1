import asyncio
import functools
import logging
from datetime import datetime, timezone, timedelta
from typing import Any, Callable
from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, Text, select
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import Base

logger = logging.getLogger(__name__)
IST = timezone(timedelta(hours=5, minutes=30))


class SystemConfig(Base):
    """Isolated runtime risk guardrails per market context (NSE_BSE vs CRYPTO) + global kill-switch."""
    __tablename__ = "system_config"

    id = Column(Integer, primary_key=True, index=True)
    market_context = Column(String(20), unique=True, nullable=False)
    max_trades_per_day = Column(Integer, default=5, nullable=False)
    max_capital_per_trade_pct = Column(Float, default=5.0, nullable=False)
    base_capital_limit = Column(Float, default=10000.0, nullable=False)
    algo_active = Column(Boolean, default=True, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))


class TradeAnalysis(Base):
    """Post-trade attribution & failure taxonomy for continuous strategy auditing."""
    __tablename__ = "trade_analysis"

    id = Column(Integer, primary_key=True, index=True)
    trade_id = Column(Integer, index=True, nullable=False)
    symbol = Column(String(50), nullable=False)
    market_context = Column(String(20), nullable=False)
    signal_type = Column(String(100), nullable=False)
    error_category = Column(String(50), nullable=True)
    why_taken = Column(Text, nullable=True)
    failure_reason = Column(Text, nullable=True)
    lessons_learned = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))


def with_db_retry(max_attempts: int = 4, base_delay: float = 0.4):
    """Exponential backoff circuit breaker for remote Turso/libSQL transient timeouts."""
    def decorator(func: Callable[..., Any]) -> Callable[..., Any]:
        @functools.wraps(func)
        async def wrapper(*args: Any, **kwargs: Any) -> Any:
            delay = base_delay
            for attempt in range(1, max_attempts + 1):
                try:
                    return await func(*args, **kwargs)
                except Exception as exc:
                    if attempt == max_attempts:
                        logger.error("DB operation %s failed after %d attempts: %s", func.__name__, max_attempts, exc)
                        raise
                    logger.warning("Transient DB error in %s (%d/%d): %s - retrying in %.2fs",
                                   func.__name__, attempt, max_attempts, exc, delay)
                    await asyncio.sleep(delay)
                    delay *= 2
        return wrapper
    return decorator


def resolve_market_context(symbol: str) -> str:
    s = symbol.upper()
    return "CRYPTO" if ("-USD" in s or "USDT" in s or "BTC" in s or "ETH" in s) else "NSE_BSE"


def is_nse_market_open(now_utc: datetime | None = None) -> bool:
    now_ist = (now_utc or datetime.now(timezone.utc)).astimezone(IST)
    if now_ist.weekday() >= 5:
        return False
    m = now_ist.hour * 60 + now_ist.minute
    return (9 * 60 + 15) <= m <= (15 * 60 + 35)


def is_nse_intraday_squareoff_window(now_utc: datetime | None = None) -> bool:
    now_ist = (now_utc or datetime.now(timezone.utc)).astimezone(IST)
    if now_ist.weekday() >= 5:
        return False
    m = now_ist.hour * 60 + now_ist.minute
    return (15 * 60 + 15) <= m <= (15 * 60 + 29)


@with_db_retry()
async def get_or_seed_system_config(db: AsyncSession, market_context: str) -> SystemConfig:
    res = await db.execute(select(SystemConfig).where(SystemConfig.market_context == market_context))
    cfg = res.scalar_one_or_none()
    if cfg is None:
        cfg = SystemConfig(
            market_context=market_context,
            max_trades_per_day=5 if market_context == "NSE_BSE" else 8,
            max_capital_per_trade_pct=5.0,
            base_capital_limit=100000.0 if market_context == "NSE_BSE" else 10000.0,
            algo_active=True,
        )
        db.add(cfg)
        await db.commit()
        await db.refresh(cfg)
    return cfg


def classify_trade_outcome(pnl: float, slippage_bps: float = 0.0, hit_sl: bool = False) -> str:
    if pnl >= 0:
        return "Profitable_Execution"
    if slippage_bps > 25.0:
        return "Slippage"
    if hit_sl:
        return "Tight_SL"
    return "Logic_Flaw"
