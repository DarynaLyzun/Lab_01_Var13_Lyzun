"""Міграція 001: додавання колонки purchase_date до таблиці devices."""

import sqlite3


def upgrade(conn: sqlite3.Connection) -> None:
    cols = {row["name"] for row in conn.execute("PRAGMA table_info(devices)").fetchall()}
    if "purchase_date" not in cols:
        conn.execute("ALTER TABLE devices ADD COLUMN purchase_date TEXT;")
        conn.commit()
