import os
from pathlib import Path
def get_key(k: str, d: str | None = None) -> str | None: return os.getenv(k, d)
