
import os
import sqlite3
from pathlib import Path

DATABASE_PATH = Path(
    os.environ.get("DATABASE_PATH", "data/devsecops.db")
)


def get_connection():
    DATABASE_PATH.parent.mkdir(parents=True, exist_ok=True)

    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def init_db():
    with get_connection() as connection:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS scans (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                scanned_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                critical INTEGER NOT NULL DEFAULT 0,
                high INTEGER NOT NULL DEFAULT 0,
                medium INTEGER NOT NULL DEFAULT 0,
                low INTEGER NOT NULL DEFAULT 0,
                unknown INTEGER NOT NULL DEFAULT 0,
                total INTEGER NOT NULL DEFAULT 0
            )
        """)


def save_scan(counts):
    total = sum(counts.values())

    with get_connection() as connection:
        cursor = connection.execute("""
            INSERT INTO scans
            (critical, high, medium, low, unknown, total)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            counts["CRITICAL"],
            counts["HIGH"],
            counts["MEDIUM"],
            counts["LOW"],
            counts["UNKNOWN"],
            total
        ))

        return cursor.lastrowid


def get_scans():
    with get_connection() as connection:
        rows = connection.execute(
            "SELECT * FROM scans ORDER BY id DESC"
        ).fetchall()

        return [dict(row) for row in rows]
