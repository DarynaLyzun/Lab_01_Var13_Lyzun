"""Repository Layer для production API."""

import sqlite3
from typing import Any
import numpy as np


class InventoryRepository:
    def __init__(self, conn: sqlite3.Connection) -> None:
        self._conn = conn

    def list_manufacturers(self) -> list[dict[str, Any]]:
        rows = self._conn.execute("SELECT id, name FROM manufacturers ORDER BY id").fetchall()
        return [dict(r) for r in rows]

    def list_devices(self, manufacturer: str | None = None) -> list[dict[str, Any]]:
        if manufacturer:
            rows = self._conn.execute(
                "SELECT d.* FROM devices d JOIN manufacturers m ON d.manufacturer_id = m.id "
                "WHERE LOWER(m.name) = LOWER(?) ORDER BY d.id",
                (manufacturer,),
            ).fetchall()
        else:
            rows = self._conn.execute("SELECT * FROM devices ORDER BY id").fetchall()
        return [dict(r) for r in rows]

    def list_by_manufacturer_id(self, mfg_id: int) -> list[dict[str, Any]]:
        rows = self._conn.execute(
            "SELECT * FROM devices WHERE manufacturer_id = ? ORDER BY id", (mfg_id,)
        ).fetchall()
        return [dict(r) for r in rows]

    def create_device(
        self, inventory_number: str, device_type: str, manufacturer_id: int, model: str, cost: float
    ) -> dict[str, Any]:
        cur = self._conn.execute(
            "INSERT INTO devices (inventory_number, device_type, manufacturer_id, model, cost) "
            "VALUES (?, ?, ?, ?, ?)",
            (inventory_number, device_type, manufacturer_id, model, round(cost, 2)),
        )
        self._conn.commit()
        row = self._conn.execute("SELECT * FROM devices WHERE id = ?", (cur.lastrowid,)).fetchone()
        return dict(row)

    def get_statistics(self) -> dict[str, Any]:
        rows = self._conn.execute("SELECT inventory_number, model, cost FROM devices").fetchall()
        if not rows:
            return {"count": 0, "total_cost": 0.0, "average_cost": 0.0, "most_expensive": None}
        costs = np.array([float(r["cost"]) for r in rows], dtype=np.float64)
        top_idx = int(np.argmax(costs))
        return {
            "count": len(rows),
            "total_cost": round(float(np.sum(costs)), 2),
            "average_cost": round(float(np.mean(costs)), 2),
            "most_expensive": dict(rows[top_idx]),
        }
