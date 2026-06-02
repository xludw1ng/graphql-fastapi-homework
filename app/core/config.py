import os
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parents[2]
DATABASE_PATH = Path(os.getenv("DATABASE_PATH", BASE_DIR / "articles.sqlite3"))

SECRET_KEY = os.getenv(
    "SECRET_KEY",
    "change-me-in-production-8c17e7f4b6624a85a84fa2e6e9d9a2fd",
)
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "60"))
