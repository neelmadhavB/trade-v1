from functools import lru_cache
from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict

ROOT_DIR = Path(__file__).resolve().parents[3]
DEFAULT_DB_PATH = (ROOT_DIR / 'data' / 'autotrader.db').as_posix()

class Settings(BaseSettings):
    APP_ENV: str = 'development'
    LOG_LEVEL: str = 'INFO'
    DATABASE_URL: str = f'sqlite+aiosqlite:///{DEFAULT_DB_PATH}'
    SYNC_DATABASE_URL: str = f'sqlite:///{DEFAULT_DB_PATH}'
    REDIS_URL: str = 'redis://localhost:6379/0'
    INITIAL_PAPER_CAPITAL_INR: float = 1000000.0
    INITIAL_PAPER_CAPITAL_USD: float = 10000.0
    DEFAULT_SLIPPAGE_BPS: float = 5.0
    DEFAULT_BROKERAGE_BPS: float = 3.0
    model_config = SettingsConfigDict(env_file=str(ROOT_DIR / '.env'), env_file_encoding='utf-8', extra='ignore')

@lru_cache
def get_settings() -> Settings:
    return Settings()
