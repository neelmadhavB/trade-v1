import gzip
import io
import json
import logging
import os
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
import pandas as pd
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

logger = logging.getLogger(__name__)

BACKUP_ROOT = Path("backups")
MARKET_DIR = BACKUP_ROOT / "market_data"
LEDGER_DIR = BACKUP_ROOT / "user_ledger"


class GoogleDriveBackupService:
    """
    Two-stream backup pipeline:
      Stream 1 (Market/Tick Data): Immutable OHLCV candles exported as compressed CSV.gz.
      Stream 2 (User Paper-Trade Data): Portfolios, positions, orders, trades, system_config & trade_analysis as JSON.gz.
    """

    def __init__(self) -> None:
        MARKET_DIR.mkdir(parents=True, exist_ok=True)
        LEDGER_DIR.mkdir(parents=True, exist_ok=True)
        self.creds_json = os.getenv("GOOGLE_DRIVE_CREDENTIALS_JSON", "").strip()
        self.market_folder_id = os.getenv("GOOGLE_DRIVE_MARKET_FOLDER_ID", "").strip()
        self.ledger_folder_id = os.getenv("GOOGLE_DRIVE_LEDGER_FOLDER_ID", "").strip()

    def _upload_to_drive(self, filename: str, payload: bytes, mime_type: str, folder_id: str) -> dict[str, Any]:
        if not self.creds_json or not folder_id:
            return {"uploaded": False, "reason": "Google Drive env vars not set; staged locally"}
        try:
            from google.oauth2 import service_account
            from googleapiclient.discovery import build
            from googleapiclient.http import MediaIoBaseUpload

            info = json.loads(self.creds_json)
            creds = service_account.Credentials.from_service_account_info(
                info, scopes=["https://www.googleapis.com/auth/drive.file"]
            )
            service = build("drive", "v3", credentials=creds, cache_discovery=False)
            metadata = {"name": filename, "parents": [folder_id]}
            media = MediaIoBaseUpload(io.BytesIO(payload), mimetype=mime_type, resumable=True)
            created = service.files().create(body=metadata, media_body=media, fields="id,name").execute()
            return {"uploaded": True, "file_id": created.get("id"), "name": created.get("name")}
        except Exception as exc:
            logger.exception("Google Drive upload failed for %s: %s", filename, exc)
            return {"uploaded": False, "reason": str(exc)}

    async def backup_market_tick_data(self, db: AsyncSession) -> dict[str, Any]:
        """Stream 1: Export OHLCV market candle history to compressed CSV.gz."""
        stamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M")
        result = await db.execute(text("SELECT * FROM candles ORDER BY symbol, timeframe, timestamp"))
        rows = [dict(r._mapping) for r in result.fetchall()]
        df = pd.DataFrame(rows)

        filename = f"market_candles_{stamp}.csv.gz"
        local_path = MARKET_DIR / filename
        buf = io.BytesIO()
        with gzip.GzipFile(fileobj=buf, mode="wb") as gz:
            gz.write(df.to_csv(index=False).encode("utf-8"))
        raw_bytes = buf.getvalue()
        local_path.write_bytes(raw_bytes)

        drive_res = self._upload_to_drive(filename, raw_bytes, "application/gzip", self.market_folder_id)
        return {
            "stream": "market_tick_data",
            "rows": len(df),
            "local_path": str(local_path),
            "bytes": len(raw_bytes),
            "google_drive": drive_res,
        }

    async def backup_user_papertrade_data(self, db: AsyncSession) -> dict[str, Any]:
        """Stream 2: Export user-level paper trading state, configs, orders, trades & post-trade attribution."""
        stamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M")
        tables = [
            "system_config",
            "portfolios",
            "positions",
            "orders",
            "trades",
            "trade_analysis",
            "strategy_configs",
            "backtest_runs",
        ]
        snapshot: dict[str, list[dict[str, Any]]] = {}
        total_rows = 0
        for tbl in tables:
            try:
                res = await db.execute(text(f"SELECT * FROM {tbl}"))
                items = [dict(r._mapping) for r in res.fetchall()]
                snapshot[tbl] = items
                total_rows += len(items)
            except Exception:
                snapshot[tbl] = []

        filename = f"user_papertrade_{stamp}.json.gz"
        local_path = LEDGER_DIR / filename
        payload_json = json.dumps(
            {"exported_at_utc": datetime.now(timezone.utc).isoformat(), "tables": snapshot},
            default=str,
        ).encode("utf-8")
        raw_bytes = gzip.compress(payload_json)
        local_path.write_bytes(raw_bytes)

        drive_res = self._upload_to_drive(filename, raw_bytes, "application/gzip", self.ledger_folder_id)
        return {
            "stream": "user_papertrade_data",
            "rows": total_rows,
            "local_path": str(local_path),
            "bytes": len(raw_bytes),
            "google_drive": drive_res,
        }

    async def run_full_backup(self, db: AsyncSession) -> dict[str, Any]:
        market_res = await self.backup_market_tick_data(db)
        ledger_res = await self.backup_user_papertrade_data(db)
        return {"market_backup": market_res, "ledger_backup": ledger_res}
