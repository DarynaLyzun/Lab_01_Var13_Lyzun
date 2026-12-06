"""Repository Pattern поверх SQLite DB-API."""

import sqlite3
from dataclasses import dataclass

from inventory_service.database import transaction


@dataclass
class ManufacturerRow:
    id: int
    name: str
    country: str


@dataclass
class DeviceRow:
    id: int
    inventory_number: str
    device_type: str
    manufacturer_id: int
    manufacturer_name: str
    model: str
    cost: float
    purchase_date: str | None = None


class ManufacturerRepository:
    def __init__(self, conn: sqlite3.Connection) -> None:
        self._conn = conn

    def create(self, name: str, country: str = "Global") -> int:
        cur = self._conn.execute(
            "INSERT INTO manufacturers (name, country) VALUES (?, ?)",
            (name.strip(), country.strip()),
        )
        self._conn.commit()
        return int(cur.lastrowid)

    def get_by_name(self, name: str) -> ManufacturerRow | None:
        row = self._conn.execute(
            "SELECT id, name, country FROM manufacturers WHERE name = ?", (name,)
        ).fetchone()
        return ManufacturerRow(**dict(row)) if row else None

    def list_all(self) -> list[ManufacturerRow]:
        rows = self._conn.execute("SELECT id, name, country FROM manufacturers ORDER BY id").fetchall()
        return [ManufacturerRow(**dict(r)) for r in rows]


class DeviceRepository:
    def __init__(self, conn: sqlite3.Connection) -> None:
        self._conn = conn

    def create(
        self,
        inventory_number: str,
        device_type: str,
        manufacturer_id: int,
        model: str,
        cost: float,
        purchase_date: str | None = None,
    ) -> int:
        cols = {r["name"] for r in self._conn.execute("PRAGMA table_info(devices)").fetchall()}
        if "purchase_date" in cols:
            cur = self._conn.execute(
                "INSERT INTO devices (inventory_number, device_type, manufacturer_id, model, cost, purchase_date) "
                "VALUES (?, ?, ?, ?, ?, ?)",
                (inventory_number, device_type, manufacturer_id, model, cost, purchase_date),
            )
        else:
            cur = self._conn.execute(
                "INSERT INTO devices (inventory_number, device_type, manufacturer_id, model, cost) "
                "VALUES (?, ?, ?, ?, ?)",
                (inventory_number, device_type, manufacturer_id, model, cost),
            )
        self._conn.commit()
        return int(cur.lastrowid)

    def batch_register(self, items: list[tuple[str, str, int, str, float]]) -> int:
        """Пакетна реєстрація техніки в одній транзакції з rollback при дублікаті."""
        with transaction(self._conn):
            for inv, dtype, mfg_id, model, cost in items:
                self._conn.execute(
                    "INSERT INTO devices (inventory_number, device_type, manufacturer_id, model, cost) "
                    "VALUES (?, ?, ?, ?, ?)",
                    (inv, dtype, mfg_id, model, cost),
                )
        return len(items)

    def get_by_inventory_number(self, inventory_number: str) -> DeviceRow | None:
        cols = {r["name"] for r in self._conn.execute("PRAGMA table_info(devices)").fetchall()}
        p_col = "d.purchase_date" if "purchase_date" in cols else "NULL AS purchase_date"
        row = self._conn.execute(
            f"""
            SELECT d.id, d.inventory_number, d.device_type, d.manufacturer_id,
                   m.name AS manufacturer_name, d.model, d.cost, {p_col}
            FROM devices d
            JOIN manufacturers m ON d.manufacturer_id = m.id
            WHERE d.inventory_number = ?
            """,
            (inventory_number,),
        ).fetchone()
        return DeviceRow(**dict(row)) if row else None

    def filter_by_manufacturer(self, manufacturer_name: str) -> list[DeviceRow]:
        rows = self._conn.execute(
            """
            SELECT d.id, d.inventory_number, d.device_type, d.manufacturer_id,
                   m.name AS manufacturer_name, d.model, d.cost
            FROM devices d
            JOIN manufacturers m ON d.manufacturer_id = m.id
            WHERE LOWER(m.name) = LOWER(?)
            ORDER BY d.id
            """,
            (manufacturer_name,),
        ).fetchall()
        return [DeviceRow(**dict(r)) for r in rows]

    def update_cost(self, inventory_number: str, new_cost: float) -> bool:
        cur = self._conn.execute(
            "UPDATE devices SET cost = ? WHERE inventory_number = ?",
            (new_cost, inventory_number),
        )
        self._conn.commit()
        return cur.rowcount > 0

    def delete(self, inventory_number: str) -> bool:
        cur = self._conn.execute(
            "DELETE FROM devices WHERE inventory_number = ?", (inventory_number,)
        )
        self._conn.commit()
        return cur.rowcount > 0

    def get_statistics(self) -> dict:
        row = self._conn.execute(
            "SELECT COUNT(*) AS cnt, COALESCE(SUM(cost), 0.0) AS total, COALESCE(AVG(cost), 0.0) AS avg FROM devices"
        ).fetchone()
        top = self._conn.execute(
            """
            SELECT d.inventory_number, m.name AS manufacturer_name, d.model, d.cost
            FROM devices d JOIN manufacturers m ON d.manufacturer_id = m.id
            ORDER BY d.cost DESC LIMIT 1
            """
        ).fetchone()
        return {
            "count": int(row["cnt"]),
            "total_cost": round(float(row["total"]), 2),
            "avg_cost": round(float(row["avg"]), 2),
            "most_expensive": dict(top) if top else None,
        }
