"""
Quick CLI Database Inspector for Student Grievance & Complaint Management System.

Usage:
  python inspect_db.py                       # Show all tables, row counts, triggers, and indexes
  python inspect_db.py Complaint             # Print all rows in the Complaint table
  python inspect_db.py --sql "SELECT * FROM Department"
"""

import argparse
from config import Config
from db import execute_query, get_engine, init_sqlite_database


def print_table(rows):
    if not rows:
        print("  (0 rows)")
        return
    cols = list(rows[0].keys())
    widths = {
        c: min(40, max(len(str(c)), max(len(str(r.get(c, ""))) for r in rows)))
        for c in cols
    }
    header = " | ".join(str(c).ljust(widths[c]) for c in cols)
    sep = "-+-".join("-" * widths[c] for c in cols)
    print(header)
    print(sep)
    for r in rows:
        vals = []
        for c in cols:
            s = str(r.get(c, ""))
            if len(s) > 40:
                s = s[:37] + "..."
            vals.append(s.ljust(widths[c]))
        print(" | ".join(vals))
    print(f"({len(rows)} row(s))")


def main():
    parser = argparse.ArgumentParser(description="Inspect the project database.")
    parser.add_argument("table", nargs="?", help="Optional table name to display (e.g., Complaint, Student)")
    parser.add_argument("--sql", help="Run a custom SELECT SQL query")
    args = parser.parse_args()

    engine = get_engine()
    if engine == "sqlite":
        init_sqlite_database(Config.SQLITE_PATH, force=False)
        print(f"Active Engine: SQLite ({Config.SQLITE_PATH})\n")
    else:
        print(f"Active Engine: MySQL ({Config.MYSQL_HOST}:{Config.MYSQL_PORT}/{Config.MYSQL_DATABASE})\n")

    if args.sql:
        rows = execute_query(args.sql)
        print_table(rows)
        return

    if args.table:
        valid_tables = [
            "Department", "Student", "Category", "Staff",
            "Complaint", "Assignment", "Resolution", "Feedback", "Complaint_Support",
        ]
        match = next((t for t in valid_tables if t.lower() == args.table.lower()), None)
        if not match:
            print(f"Unknown table '{args.table}'. Valid tables: {', '.join(valid_tables)}")
            return
        print(f"=== Table: {match} ===")
        rows = execute_query(f"SELECT * FROM {match}")
        print_table(rows)
        return

    tables = [
        "Department", "Student", "Category", "Staff",
        "Complaint", "Assignment", "Resolution", "Feedback", "Complaint_Support",
    ]
    summary = []
    for t in tables:
        cnt = execute_query(f"SELECT COUNT(*) AS cnt FROM {t}", fetch="one")["cnt"]
        summary.append({"table_name": t, "row_count": cnt})

    print("=== 3NF Tables & Row Counts ===")
    print_table(summary)

    if engine == "sqlite":
        print("\n=== Triggers & Indexes ===")
        meta = execute_query(
            """
            SELECT type, name, tbl_name AS table_name
            FROM sqlite_master
            WHERE type IN ('trigger', 'index') AND name NOT LIKE 'sqlite_%'
            ORDER BY type, name
            """
        )
        print_table(meta)
    else:
        print("\n=== Triggers ===")
        print_table(execute_query("SHOW TRIGGERS"))


if __name__ == "__main__":
    main()
