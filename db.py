"""
Unified Relational Database Layer for Student Grievance & Complaint Management System.

Supports:
  - MySQL 8.0 via mysql-connector-python (DB_ENGINE=mysql)
  - SQLite 3 via Python stdlib sqlite3 with PRAGMA foreign_keys = ON (DB_ENGINE=sqlite)

All queries use parameterized placeholders (%s normalized to ? for SQLite) to prevent
SQL injection, and constraint errors are mapped cleanly to domain exceptions.
"""

from contextlib import contextmanager
from datetime import datetime
from pathlib import Path
import sqlite3

from config import BASE_DIR, Config


class DatabaseError(Exception):
    """Base database exception with a user-friendly message."""


class DuplicateEntryError(DatabaseError):
    """Raised on UNIQUE constraint violation (MySQL Error 1062)."""


class ForeignKeyRestrictError(DatabaseError):
    """Raised on DELETE blocked by ON DELETE RESTRICT (MySQL Error 1451)."""


class ForeignKeyInvalidError(DatabaseError):
    """Raised when referencing a non-existent parent key (MySQL Error 1452)."""


class CheckConstraintError(DatabaseError):
    """Raised when a CHECK constraint fails (MySQL Error 3819)."""


class NotNullError(DatabaseError):
    """Raised when a NOT NULL column receives NULL (MySQL Error 1048)."""


def get_engine(app_config=None) -> str:
    if app_config and "DB_ENGINE" in app_config:
        return str(app_config["DB_ENGINE"]).strip().lower()
    return Config.DB_ENGINE


def get_sqlite_path(app_config=None) -> Path:
    if app_config and "SQLITE_PATH" in app_config:
        return Path(app_config["SQLITE_PATH"])
    return Config.SQLITE_PATH


def _convert_sql(sql: str, engine: str) -> str:
    if engine == "sqlite":
        return sql.replace("%s", "?")
    return sql


def _translate_error(exc: Exception, sql: str, engine: str) -> DatabaseError:
    msg = str(exc)
    is_delete = sql.lstrip().upper().startswith("DELETE")

    if engine == "mysql":
        errno = getattr(exc, "errno", None)
        if errno == 1062:
            return DuplicateEntryError(f"Duplicate entry violates UNIQUE constraint (MySQL 1062): {msg}")
        if errno == 1451:
            return ForeignKeyRestrictError(
                "Cannot delete record because it is referenced by existing records (MySQL Error 1451)."
            )
        if errno == 1452:
            return ForeignKeyInvalidError(
                "Referenced parent record does not exist (MySQL Foreign Key Error 1452)."
            )
        if errno == 3819:
            return CheckConstraintError(f"Value violates CHECK constraint (MySQL 3819): {msg}")
        if errno == 1048:
            return NotNullError(f"Mandatory field cannot be NULL (MySQL 1048): {msg}")
        return DatabaseError(msg)

    # SQLite IntegrityError classification
    upper = msg.upper()
    if "UNIQUE CONSTRAINT FAILED" in upper:
        return DuplicateEntryError(f"Duplicate entry violates UNIQUE constraint: {msg}")
    if "FOREIGN KEY CONSTRAINT FAILED" in upper:
        if is_delete:
            return ForeignKeyRestrictError(
                "Cannot delete record because it is referenced by existing records (FK RESTRICT)."
            )
        return ForeignKeyInvalidError(
            "Referenced parent record does not exist (Foreign Key constraint failed)."
        )
    if "CHECK CONSTRAINT FAILED" in upper:
        return CheckConstraintError(f"Value violates CHECK constraint: {msg}")
    if "NOT NULL CONSTRAINT FAILED" in upper:
        return NotNullError(f"Mandatory field cannot be NULL: {msg}")
    return DatabaseError(msg)


def _format_row_timestamps(row: dict) -> dict:
    cleaned = {}
    for k, v in row.items():
        if isinstance(v, datetime):
            cleaned[k] = v.strftime("%Y-%m-%d %H:%M:%S")
        else:
            cleaned[k] = v
    return cleaned


def get_connection(app_config=None):
    engine = get_engine(app_config)
    if engine == "mysql":
        import mysql.connector

        cfg = app_config or {}
        conn = mysql.connector.connect(
            host=cfg.get("MYSQL_HOST", Config.MYSQL_HOST),
            port=int(cfg.get("MYSQL_PORT", Config.MYSQL_PORT)),
            user=cfg.get("MYSQL_USER", Config.MYSQL_USER),
            password=cfg.get("MYSQL_PASSWORD", Config.MYSQL_PASSWORD),
            database=cfg.get("MYSQL_DATABASE", Config.MYSQL_DATABASE),
            autocommit=False,
        )
        return conn

    db_path = get_sqlite_path(app_config)
    db_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(db_path))
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


@contextmanager
def db_transaction(app_config=None):
    """Context manager providing an atomic database transaction with COMMIT/ROLLBACK."""
    engine = get_engine(app_config)
    conn = get_connection(app_config)
    try:
        yield conn, engine
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def execute_query(sql: str, params=(), fetch: str = "all", app_config=None):
    """Execute a read query ('all', 'one') using parameterized SQL."""
    engine = get_engine(app_config)
    conn = get_connection(app_config)
    try:
        q = _convert_sql(sql, engine)
        if engine == "mysql":
            cur = conn.cursor(dictionary=True)
            cur.execute(q, tuple(params))
            if fetch == "one":
                row = cur.fetchone()
                cur.close()
                return _format_row_timestamps(row) if row else None
            rows = cur.fetchall()
            cur.close()
            return [_format_row_timestamps(r) for r in rows]
        else:
            cur = conn.cursor()
            cur.execute(q, tuple(params))
            if fetch == "one":
                row = cur.fetchone()
                return dict(row) if row else None
            rows = cur.fetchall()
            return [dict(r) for r in rows]
    except Exception as exc:
        raise _translate_error(exc, sql, engine) from exc
    finally:
        conn.close()


def execute_write(sql: str, params=(), app_config=None):
    """Execute an INSERT / UPDATE / DELETE inside a committed transaction. Returns (lastrowid, rowcount)."""
    engine = get_engine(app_config)
    conn = get_connection(app_config)
    try:
        q = _convert_sql(sql, engine)
        cur = conn.cursor()
        cur.execute(q, tuple(params))
        last_id = cur.lastrowid
        rowcount = cur.rowcount
        conn.commit()
        cur.close()
        return last_id, rowcount
    except Exception as exc:
        conn.rollback()
        raise _translate_error(exc, sql, engine) from exc
    finally:
        conn.close()


def execute_in_conn(conn, engine: str, sql: str, params=()):
    """Execute a write statement inside an already-open atomic transaction."""
    try:
        q = _convert_sql(sql, engine)
        cur = conn.cursor()
        cur.execute(q, tuple(params))
        last_id = cur.lastrowid
        rowcount = cur.rowcount
        cur.close()
        return last_id, rowcount
    except Exception as exc:
        raise _translate_error(exc, sql, engine) from exc


def call_unresolved_by_dept(dept_id: int, app_config=None):
    """Invoke sp_get_unresolved_by_dept on MySQL or run its exact SQL on SQLite."""
    engine = get_engine(app_config)
    if engine == "mysql":
        conn = get_connection(app_config)
        try:
            cur = conn.cursor(dictionary=True)
            cur.callproc("sp_get_unresolved_by_dept", [int(dept_id)])
            results = []
            for res in cur.stored_results():
                results.extend([_format_row_timestamps(r) for r in res.fetchall()])
            cur.close()
            return results
        finally:
            conn.close()

    return execute_query(
        """
        SELECT c.complaint_id,
               s.usn,
               s.name AS student_name,
               cat.category_name,
               c.title,
               c.status,
               c.submitted_at
        FROM Complaint c
        INNER JOIN Student s    ON c.student_id  = s.student_id
        INNER JOIN Category cat ON c.category_id = cat.category_id
        WHERE s.dept_id = %s
          AND c.status NOT IN ('Resolved', 'Closed')
        ORDER BY c.submitted_at ASC
        """,
        (int(dept_id),),
        app_config=app_config,
    )


def get_avg_resolution_hours_overall(app_config=None):
    """Compute overall average resolution time in hours (safe when 0 resolutions exist)."""
    engine = get_engine(app_config)
    if engine == "mysql":
        sql = """
        SELECT ROUND(AVG(TIMESTAMPDIFF(MINUTE, c.submitted_at, r.resolved_at)) / 60.0, 2) AS avg_hours
        FROM Complaint c
        INNER JOIN Resolution r ON c.complaint_id = r.complaint_id
        """
    else:
        sql = """
        SELECT ROUND(AVG((julianday(r.resolved_at) - julianday(c.submitted_at)) * 24.0), 2) AS avg_hours
        FROM Complaint c
        INNER JOIN Resolution r ON c.complaint_id = r.complaint_id
        """
    row = execute_query(sql, fetch="one", app_config=app_config)
    return float(row["avg_hours"]) if row and row["avg_hours"] is not None else 0.0


def get_avg_resolution_by_category(app_config=None):
    """Query 5: Average resolution time (hours) per category, safely handling 0-resolution categories (EC-06)."""
    engine = get_engine(app_config)
    if engine == "mysql":
        sql = """
        SELECT cat.category_id,
               cat.category_name,
               cat.priority_level,
               cat.sla_hours,
               COUNT(r.resolution_id) AS resolved_count,
               ROUND(AVG(TIMESTAMPDIFF(MINUTE, c.submitted_at, r.resolved_at)) / 60.0, 2) AS avg_resolution_hours
        FROM Category cat
        LEFT JOIN Complaint c  ON cat.category_id = c.category_id
        LEFT JOIN Resolution r ON c.complaint_id  = r.complaint_id
        GROUP BY cat.category_id, cat.category_name, cat.priority_level, cat.sla_hours
        ORDER BY (avg_resolution_hours IS NULL), avg_resolution_hours ASC
        """
    else:
        sql = """
        SELECT cat.category_id,
               cat.category_name,
               cat.priority_level,
               cat.sla_hours,
               COUNT(r.resolution_id) AS resolved_count,
               ROUND(AVG((julianday(r.resolved_at) - julianday(c.submitted_at)) * 24.0), 2) AS avg_resolution_hours
        FROM Category cat
        LEFT JOIN Complaint c  ON cat.category_id = c.category_id
        LEFT JOIN Resolution r ON c.complaint_id  = r.complaint_id
        GROUP BY cat.category_id, cat.category_name, cat.priority_level, cat.sla_hours
        ORDER BY CASE WHEN avg_resolution_hours IS NULL THEN 1 ELSE 0 END, avg_resolution_hours ASC
        """
    return execute_query(sql, app_config=app_config)


def get_explain_plan(app_config=None):
    """Return query execution plan verifying idx_complaint_status usage (Section 5.4.5)."""
    engine = get_engine(app_config)
    if engine == "mysql":
        sql = """
        EXPLAIN SELECT c.complaint_id, c.title, c.status, s.usn
        FROM Complaint c
        INNER JOIN Student s ON c.student_id = s.student_id
        WHERE c.status = 'Pending'
        ORDER BY c.submitted_at ASC
        """
    else:
        sql = """
        EXPLAIN QUERY PLAN
        SELECT c.complaint_id, c.title, c.status, s.usn
        FROM Complaint c
        INNER JOIN Student s ON c.student_id = s.student_id
        WHERE c.status = 'Pending'
        ORDER BY c.submitted_at ASC
        """
    return execute_query(sql, app_config=app_config)


def now_sql_expr(engine: str) -> str:
    return "NOW()" if engine == "mysql" else "datetime('now', 'localtime')"


def init_sqlite_database(sqlite_path: Path = None, force: bool = False):
    """Initialize SQLite 3 database with 3NF schema, triggers, indexes, and seed data."""
    target = Path(sqlite_path) if sqlite_path else Config.SQLITE_PATH
    if target.exists() and not force:
        return

    target.parent.mkdir(parents=True, exist_ok=True)
    schema_file = BASE_DIR / "database" / "sqlite_schema.sql"
    seed_file = BASE_DIR / "database" / "mysql_seed.sql"

    schema_sql = schema_file.read_text(encoding="utf-8")
    raw_seed = seed_file.read_text(encoding="utf-8")
    seed_lines = [
        line for line in raw_seed.splitlines()
        if not line.strip().upper().startswith("USE ")
    ]
    seed_sql = "\n".join(seed_lines)

    conn = sqlite3.connect(str(target))
    try:
        conn.execute("PRAGMA foreign_keys = ON;")
        conn.executescript(schema_sql)
        conn.executescript(seed_sql)
        conn.commit()
    finally:
        conn.close()
