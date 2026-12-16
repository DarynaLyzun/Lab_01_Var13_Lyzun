"""Керування підключенням до SQLite та ініціалізація схеми БД."""

from contextlib import contextmanager
import sqlite3
from typing import Iterator


def get_connection(db_path: str = "inventory.db") -> sqlite3.Connection:
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


@contextmanager
def transaction(conn: sqlite3.Connection) -> Iterator[sqlite3.Connection]:
    """Контекстний менеджер транзакції з автоматичним commit/rollback."""
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise


def init_schema(conn: sqlite3.Connection) -> None:
    conn.executescript(
        """
        CREATE TABLE IF NOT EXISTS manufacturers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL UNIQUE,
            country TEXT NOT NULL DEFAULT 'Global'
        );

        CREATE TABLE IF NOT EXISTS devices (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            inventory_number TEXT NOT NULL UNIQUE,
            device_type TEXT NOT NULL,
            manufacturer_id INTEGER NOT NULL,
            model TEXT NOT NULL,
            cost REAL NOT NULL CHECK (cost >= 0),
            FOREIGN KEY (manufacturer_id) REFERENCES manufacturers(id) ON DELETE RESTRICT
        );
        """
    )
    conn.commit()
