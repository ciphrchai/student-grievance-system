"""
Database Initialization & Seeding CLI.

Usage:
  python init_db.py                   # Initializes/resets SQLite database
  python init_db.py --engine mysql    # Initializes/resets MySQL 8.0 grievance_db
"""

import argparse
from pathlib import Path

from config import BASE_DIR, Config
from db import init_sqlite_database


def _split_mysql_script(sql_text: str):
    """Split a MySQL script containing DELIMITER // blocks into executable statements."""
    statements = []
    delimiter = ";"
    buffer = []

    for line in sql_text.splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("--"):
            continue
        if stripped.upper().startswith("DELIMITER "):
            delimiter = stripped.split(None, 1)[1].strip()
            continue

        buffer.append(line)
        joined = "\n".join(buffer).strip()
        if joined.endswith(delimiter):
            stmt = joined[: -len(delimiter)].strip()
            if stmt:
                statements.append(stmt)
            buffer = []

    leftover = "\n".join(buffer).strip()
    if leftover:
        statements.append(leftover)
    return statements


def init_mysql_database():
    import mysql.connector

    schema_sql = (BASE_DIR / "database" / "mysql_schema.sql").read_text(encoding="utf-8")
    seed_sql = (BASE_DIR / "database" / "mysql_seed.sql").read_text(encoding="utf-8")

    conn = mysql.connector.connect(
        host=Config.MYSQL_HOST,
        port=Config.MYSQL_PORT,
        user=Config.MYSQL_USER,
        password=Config.MYSQL_PASSWORD,
        autocommit=True,
    )
    try:
        cur = conn.cursor()
        for stmt in _split_mysql_script(schema_sql):
            cur.execute(stmt)
        for stmt in _split_mysql_script(seed_sql):
            cur.execute(stmt)
        cur.close()
        print(f"[OK] MySQL database '{Config.MYSQL_DATABASE}' initialized and seeded successfully.")
    finally:
        conn.close()


def main():
    parser = argparse.ArgumentParser(description="Initialize Student Grievance DBMS database.")
    parser.add_argument(
        "--engine",
        choices=["sqlite", "mysql"],
        default=Config.DB_ENGINE,
        help="Target database engine (default from .env / config.py).",
    )
    args = parser.parse_args()

    if args.engine == "mysql":
        init_mysql_database()
    else:
        init_sqlite_database(Config.SQLITE_PATH, force=True)
        print(f"[OK] SQLite database initialized and seeded at: {Config.SQLITE_PATH}")


if __name__ == "__main__":
    main()
