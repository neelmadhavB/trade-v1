"""
Centralized key identifiers, environment variable constants, and safe credential lookup
for Auto Paper Trader.

All actual secret values MUST live in `.env` or `keys.txt` (gitignored) and NEVER be
hardcoded inside this module.
"""

from __future__ import annotations

import os
from enum import StrEnum
from pathlib import Path
from typing import Final


class EnvKey(StrEnum):
    """Canonical environment variable names across backend, jobs, and scripts."""

    # Core App & Security
    APP_ENV = "APP_ENV"
    JWT_SECRET_KEY = "JWT_SECRET_KEY"
    JWT_ALGORITHM = "JWT_ALGORITHM"
    ACCESS_TOKEN_EXPIRE_MINUTES = "ACCESS_TOKEN_EXPIRE_MINUTES"

    # External Data & AI Keys
    EXTERNAL_DATA_API_KEY = "EXTERNAL_DATA_API_KEY"
    CODEGPT_LLM_API_KEY = "CODEGPT_LLM_API_KEY"

    # Database Connections
    DATABASE_URL = "DATABASE_URL"
    FALLBACK_SQLITE_URL = "FALLBACK_SQLITE_URL"
    REDIS_URL = "REDIS_URL"

    # Default Admin Seed Credentials
    DEFAULT_ADMIN_EMAIL = "DEFAULT_ADMIN_EMAIL"
    DEFAULT_ADMIN_PASSWORD = "DEFAULT_ADMIN_PASSWORD"

    # Optional Future Notifiers
    TELEGRAM_BOT_TOKEN = "TELEGRAM_BOT_TOKEN"
    TELEGRAM_CHAT_ID = "TELEGRAM_CHAT_ID"
    SMTP_HOST = "SMTP_HOST"
    SMTP_PORT = "SMTP_PORT"
    SMTP_USER = "SMTP_USER"
    SMTP_PASSWORD = "SMTP_PASSWORD"

    # Optional Future Broker Adapters (Unused in Paper Trading Mode)
    ZERODHA_API_KEY = "ZERODHA_API_KEY"
    ZERODHA_API_SECRET = "ZERODHA_API_SECRET"
    ANGEL_ONE_API_KEY = "ANGEL_ONE_API_KEY"
    ANGEL_ONE_CLIENT_ID = "ANGEL_ONE_CLIENT_ID"
    UPSTOX_API_KEY = "UPSTOX_API_KEY"
    UPSTOX_API_SECRET = "UPSTOX_API_SECRET"
    BINANCE_API_KEY = "BINANCE_API_KEY"
    BINANCE_API_SECRET = "BINANCE_API_SECRET"


REQUIRED_PRODUCTION_KEYS: Final[tuple[EnvKey, ...]] = (
    EnvKey.DATABASE_URL,
    EnvKey.JWT_SECRET_KEY,
)

OPTIONAL_KEYS: Final[tuple[EnvKey, ...]] = (
    EnvKey.EXTERNAL_DATA_API_KEY,
    EnvKey.REDIS_URL,
    EnvKey.TELEGRAM_BOT_TOKEN,
    EnvKey.TELEGRAM_CHAT_ID,
)


def load_keys_from_vault(vault_path: str | Path = "keys.txt", override: bool = False) -> dict[str, str]:
    """
    Parse a local `KEY=VALUE` vault file (`keys.txt` or `.env`) and optionally populate
    `os.environ` without overwriting existing environment variables unless `override=True`.
    """
    path = Path(vault_path)
    loaded: dict[str, str] = {}

    if not path.exists():
        return loaded

    for raw_line in path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, value = line.partition("=")
        clean_key = key.strip()
        clean_value = value.strip().strip('"').strip("'")
        if clean_key and clean_value:
            loaded[clean_key] = clean_value
            if override or clean_key not in os.environ:
                os.environ[clean_key] = clean_value

    return loaded


def get_key(key: EnvKey | str, default: str | None = None, required: bool = False) -> str | None:
    """Retrieve a credential from the environment by canonical `EnvKey`."""
    key_name = key.value if isinstance(key, EnvKey) else key
    value = os.getenv(key_name, default)
    if required and not value:
        raise RuntimeError(f"Missing required environment key: {key_name}")
    return value