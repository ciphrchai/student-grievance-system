import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")


class Config:
    SECRET_KEY = os.getenv("SECRET_KEY", "bmsit-grievance-dbms-secret-key-2026")
    DB_ENGINE = os.getenv("DB_ENGINE", "sqlite").strip().lower()

    # SQLite settings (zero-config local prototype mode)
    _sqlite_rel = os.getenv("SQLITE_PATH", "database/grievance.db")
    SQLITE_PATH = (
        Path(_sqlite_rel)
        if Path(_sqlite_rel).is_absolute()
        else (BASE_DIR / _sqlite_rel)
    )

    # MySQL 8.0 settings (DBMS Lab / Workbench mode)
    MYSQL_HOST = os.getenv("MYSQL_HOST", "localhost")
    MYSQL_PORT = int(os.getenv("MYSQL_PORT", "3306"))
    MYSQL_USER = os.getenv("MYSQL_USER", "root")
    MYSQL_PASSWORD = os.getenv("MYSQL_PASSWORD", "")
    MYSQL_DATABASE = os.getenv("MYSQL_DATABASE", "grievance_db")
