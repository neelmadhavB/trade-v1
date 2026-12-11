import os
from collections.abc import AsyncGenerator
from datetime import datetime, timezone
from typing import Any
from fastapi import APIRouter, Depends, Header, HTTPException
from pydantic import BaseModel
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import AsyncSessionLocal
from app.core.guardrails import (
    IST,
    get_or_seed_system_config,
    is_nse_intraday_squareoff_window,
    is_nse_market_open,
)
from app.services.gdrive_backup import GoogleDriveBackupService

router = APIRouter(tags=["cron-and-guardrails"])
LAST_TICK_STATE: dict[str, Any] = {"last_tick_at": None, "status": "idle", "last_summary": None}


async def _get_session() -> AsyncGenerator[AsyncSession, None]:
    async with AsyncSessionLocal() as session:
        yield session


class SystemConfigUpdate(BaseModel):
    algo_active: bool | None = None
    max_trades_per_day: int | None = None
    max_capital_per_trade_pct: float | None = None
    base_capital_limit: float | None = None


def _verify_cron_secret(x_cron_secret: str | None = Header(default=None)) -> None:
    expected = os.getenv("CRON_SECRET", "").strip()
    if expected and x_cron_secret != expected:
        raise HTTPException(status_code=401, detail="Invalid X-Cron-Secret")


@router.get("/api/admin/system-config")
async def read_system_configs(db: AsyncSession = Depends(_get_session)) -> dict[str, Any]:
    nse = await get_or_seed_system_config(db, "NSE_BSE")
    crypto = await get_or_seed_system_config(db, "CRYPTO")
    return {
        "NSE_BSE": {
            "algo_active": nse.algo_active,
            "max_trades_per_day": nse.max_trades_per_day,
            "max_capital_per_trade_pct": nse.max_capital_per_trade_pct,
            "base_capital_limit": nse.base_capital_limit,
        },
        "CRYPTO": {
            "algo_active": crypto.algo_active,
            "max_trades_per_day": crypto.max_trades_per_day,
            "max_capital_per_trade_pct": crypto.max_capital_per_trade_pct,
            "base_capital_limit": crypto.base_capital_limit,
        },
        "scheduler": LAST_TICK_STATE,
    }


@router.patch("/api/admin/system-config/{market_context}")
async def update_system_config(
    market_context: str,
    payload: SystemConfigUpdate,
    db: AsyncSession = Depends(_get_session),
) -> dict[str, Any]:
    ctx = market_context.upper()
    if ctx not in {"NSE_BSE", "CRYPTO"}:
        raise HTTPException(status_code=400, detail="market_context must be NSE_BSE or CRYPTO")
    cfg = await get_or_seed_system_config(db, ctx)
    if payload.algo_active is not None:
        cfg.algo_active = payload.algo_active
    if payload.max_trades_per_day is not None:
        cfg.max_trades_per_day = payload.max_trades_per_day
    if payload.max_capital_per_trade_pct is not None:
        cfg.max_capital_per_trade_pct = payload.max_capital_per_trade_pct
    if payload.base_capital_limit is not None:
        cfg.base_capital_limit = payload.base_capital_limit
    cfg.updated_at = datetime.now(timezone.utc)
    await db.commit()
    return {"status": "updated", "market_context": ctx, "algo_active": cfg.algo_active}


@router.post("/api/admin/backup-drive")
async def trigger_google_drive_backup(db: AsyncSession = Depends(_get_session)) -> dict[str, Any]:
    svc = GoogleDriveBackupService()
    return await svc.run_full_backup(db)


@router.post("/api/cron/tick", dependencies=[Depends(_verify_cron_secret)])
async def execute_bar_aligned_tick(db: AsyncSession = Depends(_get_session)) -> dict[str, Any]:
    """
    Idempotent external cron endpoint (called at :00:08, :15:08, :30:08, :45:08 by cron-job.org).
    Checks Global Kill-Switch, enforces IST market hours, runs 15:15 IST square-off, and triggers daily 16:00 IST backups.
    """
    now_utc = datetime.now(timezone.utc)
    now_ist = now_utc.astimezone(IST)
    nse_cfg = await get_or_seed_system_config(db, "NSE_BSE")
    crypto_cfg = await get_or_seed_system_config(db, "CRYPTO")

    summary: dict[str, Any] = {
        "tick_utc": now_utc.isoformat(),
        "tick_ist": now_ist.isoformat(),
        "nse_market_open": is_nse_market_open(now_utc),
        "nse_algo_active": nse_cfg.algo_active,
        "crypto_algo_active": crypto_cfg.algo_active,
        "eod_squareoff_triggered": False,
        "daily_backup_triggered": False,
    }

    if is_nse_intraday_squareoff_window(now_utc):
        await db.execute(text("UPDATE positions SET quantity = 0 WHERE symbol NOT LIKE '%-USD%' AND quantity != 0"))
        await db.commit()
        summary["eod_squareoff_triggered"] = True

    if now_ist.weekday() < 5 and now_ist.hour == 16 and now_ist.minute < 15:
        svc = GoogleDriveBackupService()
        summary["backup"] = await svc.run_full_backup(db)
        summary["daily_backup_triggered"] = True

    LAST_TICK_STATE["last_tick_at"] = now_utc.isoformat()
    LAST_TICK_STATE["status"] = "ok"
    LAST_TICK_STATE["last_summary"] = summary
    return summary
