"""Repository Layer поверх SQLite DB-API для REST API."""

from dataclasses import dataclass
import sqlite3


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

    def get_by_id(self, mfg_id: int) -> ManufacturerRow | None:
        row = self._conn.execute(
            "SELECT id, name, country FROM manufacturers WHERE id = ?", (mfg_id,)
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
    ) -> int:
        cur = self._conn.execute(
            "INSERT INTO devices (inventory_number, device_type, manufacturer_id, model, cost) "
            "VALUES (?, ?, ?, ?, ?)",
            (inventory_number, device_type, manufacturer_id, model, round(cost, 2)),
        )
        self._conn.commit()
        return int(cur.lastrowid)

    def get_by_id(self, device_id: int) -> DeviceRow | None:
        row = self._conn.execute(
            """
            SELECT d.id, d.inventory_number, d.device_type, d.manufacturer_id,
                   m.name AS manufacturer_name, d.model, d.cost
            FROM devices d JOIN manufacturers m ON d.manufacturer_id = m.id
            WHERE d.id = ?
            """,
            (device_id,),
        ).fetchone()
        return DeviceRow(**dict(row)) if row else None

    def list_devices(
        self,
        manufacturer: str | None = None,
        inventory_number: str | None = None,
        device_type: str | None = None,
    ) -> list[DeviceRow]:
        query = """
            SELECT d.id, d.inventory_number, d.device_type, d.manufacturer_id,
                   m.name AS manufacturer_name, d.model, d.cost
            FROM devices d JOIN manufacturers m ON d.manufacturer_id = m.id
            WHERE 1=1
        """
        params: list[str] = []
        if manufacturer:
            query += " AND LOWER(m.name) = LOWER(?)"
            params.append(manufacturer)
        if inventory_number:
            query += " AND d.inventory_number = ?"
            params.append(inventory_number)
        if device_type:
            query += " AND LOWER(d.device_type) = LOWER(?)"
            params.append(device_type)
        query += " ORDER BY d.id"
        rows = self._conn.execute(query, params).fetchall()
        return [DeviceRow(**dict(r)) for r in rows]

    def list_by_manufacturer_id(self, manufacturer_id: int) -> list[DeviceRow]:
        rows = self._conn.execute(
            """
            SELECT d.id, d.inventory_number, d.device_type, d.manufacturer_id,
                   m.name AS manufacturer_name, d.model, d.cost
            FROM devices d JOIN manufacturers m ON d.manufacturer_id = m.id
            WHERE d.manufacturer_id = ?
            ORDER BY d.id
            """,
            (manufacturer_id,),
        ).fetchall()
        return [DeviceRow(**dict(r)) for r in rows]

    def update(self, device_id: int, cost: float | None = None, model: str | None = None) -> DeviceRow | None:
        cur_row = self.get_by_id(device_id)
        if cur_row is None:
            return None
        new_cost = round(cost, 2) if cost is not None else cur_row.cost
        new_model = model.strip() if model is not None else cur_row.model
        self._conn.execute(
            "UPDATE devices SET cost = ?, model = ? WHERE id = ?",
            (new_cost, new_model, device_id),
        )
        self._conn.commit()
        return self.get_by_id(device_id)

    def delete_by_id(self, device_id: int) -> bool:
        cur = self._conn.execute("DELETE FROM devices WHERE id = ?", (device_id,))
        self._conn.commit()
        return cur.rowcount > 0

    def get_statistics(self) -> dict:
        row = self._conn.execute(
            "SELECT COUNT(*) AS cnt, COALESCE(SUM(cost), 0.0) AS total, COALESCE(AVG(cost), 0.0) AS avg FROM devices"
        ).fetchone()
        top_row = self._conn.execute(
            """
            SELECT d.id, d.inventory_number, d.device_type, d.manufacturer_id,
                   m.name AS manufacturer_name, d.model, d.cost
            FROM devices d JOIN manufacturers m ON d.manufacturer_id = m.id
            ORDER BY d.cost DESC LIMIT 1
            """
        ).fetchone()
        return {
            "total_devices": int(row["cnt"]),
            "total_cost": round(float(row["total"]), 2),
            "average_cost": round(float(row["avg"]), 2),
            "most_expensive": DeviceRow(**dict(top_row)) if top_row else None,
        }
