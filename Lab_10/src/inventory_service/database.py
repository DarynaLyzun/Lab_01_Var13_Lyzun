"""Підключення та ініціалізація SQLite БД."""

import sqlite3


def db_path_from_url(url: str) -> str:
    if url.startswith("sqlite:///"):
        return url.replace("sqlite:///", "", 1)
    return "inventory.db"


def get_connection(database_url: str) -> sqlite3.Connection:
    conn = sqlite3.connect(db_path_from_url(database_url), check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    conn.execute(
        "CREATE TABLE IF NOT EXISTS manufacturers ("
        "id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT UNIQUE NOT NULL)"
    )
    conn.execute(
        "CREATE TABLE IF NOT EXISTS devices ("
        "id INTEGER PRIMARY KEY AUTOINCREMENT, "
        "inventory_number TEXT UNIQUE NOT NULL, "
        "device_type TEXT NOT NULL, "
        "manufacturer_id INTEGER NOT NULL, "
        "model TEXT NOT NULL, "
        "cost REAL NOT NULL CHECK (cost >= 0), "
        "FOREIGN KEY (manufacturer_id) REFERENCES manufacturers(id))"
    )
    if conn.execute("SELECT COUNT(*) FROM manufacturers").fetchone()[0] == 0:
        conn.executemany("INSERT INTO manufacturers (name) VALUES (?)", [("Dell",), ("Apple",), ("HP",)])
        conn.executemany(
            "INSERT INTO devices (inventory_number, device_type, manufacturer_id, model, cost) VALUES (?, ?, ?, ?, ?)",
            [
                ("INV-1001", "Laptop", 1, "Latitude 7440", 54000.0),
                ("INV-1002", "Laptop", 2, "MacBook Pro 14", 94500.0),
            ],
        )
    conn.commit()
    return conn
