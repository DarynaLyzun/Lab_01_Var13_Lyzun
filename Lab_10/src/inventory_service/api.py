"""Production FastAPI застосунок із SQLite persistence, NumPy-аналітикою та /health."""

from dataclasses import asdict
import sqlite3
import numpy as np
from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel, Field

from inventory_service.config import get_settings

settings = get_settings()
app = FastAPI(title="Inventory Service Production API", version="1.0.0")


def _db_path_from_url(url: str) -> str:
    if url.startswith("sqlite:///"):
        return url.replace("sqlite:///", "", 1)
    return "inventory.db"


def get_conn() -> sqlite3.Connection:
    conn = sqlite3.connect(_db_path_from_url(settings.database_url), check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    conn.execute(
        "CREATE TABLE IF NOT EXISTS manufacturers (id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT UNIQUE NOT NULL)"
    )
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS devices (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            inventory_number TEXT UNIQUE NOT NULL,
            device_type TEXT NOT NULL,
            manufacturer_id INTEGER NOT NULL,
            model TEXT NOT NULL,
            cost REAL NOT NULL,
            FOREIGN KEY (manufacturer_id) REFERENCES manufacturers(id)
        )
        """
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


class DeviceIn(BaseModel):
    inventory_number: str = Field(..., min_length=3)
    device_type: str
    manufacturer_id: int
    model: str
    cost: float = Field(..., ge=0.0)


@app.get("/health")
def health() -> dict:
    return {"status": "ok", "env": settings.app_env, "log_level": settings.log_level}


@app.get("/manufacturers")
def list_manufacturers() -> list[dict]:
    with get_conn() as conn:
        return [dict(r) for r in conn.execute("SELECT id, name FROM manufacturers ORDER BY id").fetchall()]


@app.get("/manufacturers/{mfg_id}/devices")
def list_manufacturer_devices(mfg_id: int) -> list[dict]:
    with get_conn() as conn:
        rows = conn.execute(
            "SELECT * FROM devices WHERE manufacturer_id = ? ORDER BY id", (mfg_id,)
        ).fetchall()
        return [dict(r) for r in rows]


@app.get("/devices")
def list_devices() -> list[dict]:
    with get_conn() as conn:
        return [dict(r) for r in conn.execute("SELECT * FROM devices ORDER BY id").fetchall()]


@app.post("/devices", status_code=status.HTTP_201_CREATED)
def create_device(payload: DeviceIn) -> dict:
    with get_conn() as conn:
        try:
            cur = conn.execute(
                "INSERT INTO devices (inventory_number, device_type, manufacturer_id, model, cost) VALUES (?, ?, ?, ?, ?)",
                (payload.inventory_number, payload.device_type, payload.manufacturer_id, payload.model, payload.cost),
            )
            conn.commit()
        except sqlite3.IntegrityError as err:
            raise HTTPException(status_code=409, detail=str(err))
        row = conn.execute("SELECT * FROM devices WHERE id = ?", (cur.lastrowid,)).fetchone()
        return dict(row)


@app.get("/statistics")
def get_statistics() -> dict:
    with get_conn() as conn:
        rows = conn.execute("SELECT inventory_number, model, cost FROM devices").fetchall()
    if not rows:
        return {"count": 0, "total_cost": 0.0, "average_cost": 0.0, "most_expensive": None}
    costs = np.array([r["cost"] for r in rows], dtype=np.float64)
    top_idx = int(np.argmax(costs))
    return {
        "count": len(rows),
        "total_cost": round(float(np.sum(costs)), 2),
        "average_cost": round(float(np.mean(costs)), 2),
        "most_expensive": dict(rows[top_idx]),
    }
