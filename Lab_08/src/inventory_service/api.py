"""FastAPI REST API системи обліку комп'ютерної техніки поверх SQLite."""

from dataclasses import asdict
import os
import sqlite3
from typing import Iterator

from fastapi import Depends, FastAPI, HTTPException, Query, status

from inventory_service.database import init_schema
from inventory_service.repositories import DeviceRepository, ManufacturerRepository
from inventory_service.schemas import (
    DeviceCreate,
    DeviceOut,
    DeviceUpdate,
    ManufacturerOut,
    StatisticsOut,
)

app = FastAPI(title="Computer Inventory REST API", version="0.8.0")
app.state.db_path = os.getenv("INVENTORY_DB_PATH", "inventory_api.db")


def _seed_if_empty(conn: sqlite3.Connection) -> None:
    if conn.execute("SELECT COUNT(*) FROM manufacturers").fetchone()[0] == 0:
        mfg_repo = ManufacturerRepository(conn)
        dell_id = mfg_repo.create("Dell", "USA")
        apple_id = mfg_repo.create("Apple", "USA")
        mfg_repo.create("HP", "USA")
        dev_repo = DeviceRepository(conn)
        dev_repo.create("INV-8001", "Laptop", dell_id, "Latitude 7440", 54000.0)
        dev_repo.create("INV-8002", "Laptop", apple_id, "MacBook Pro 14", 94500.0)


def get_db() -> Iterator[sqlite3.Connection]:
    conn = sqlite3.connect(app.state.db_path, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    init_schema(conn)
    _seed_if_empty(conn)
    try:
        yield conn
    finally:
        conn.close()


@app.get("/")
async def root() -> dict[str, str]:
    return {"service": "inventory-service", "version": "0.8.0"}


@app.get("/manufacturers", response_model=list[ManufacturerOut])
async def list_manufacturers(conn: sqlite3.Connection = Depends(get_db)) -> list[ManufacturerOut]:
    rows = ManufacturerRepository(conn).list_all()
    return [ManufacturerOut(**asdict(r)) for r in rows]


@app.get("/devices/statistics", response_model=StatisticsOut)
async def get_statistics(conn: sqlite3.Connection = Depends(get_db)) -> StatisticsOut:
    stats = DeviceRepository(conn).get_statistics()
    top = DeviceOut(**asdict(stats["most_expensive"])) if stats["most_expensive"] else None
    return StatisticsOut(
        total_devices=stats["total_devices"],
        total_cost=stats["total_cost"],
        average_cost=stats["average_cost"],
        most_expensive=top,
    )


@app.get("/devices", response_model=list[DeviceOut])
async def list_devices(
    manufacturer: str | None = Query(default=None),
    inventory_number: str | None = Query(default=None),
    device_type: str | None = Query(default=None),
    conn: sqlite3.Connection = Depends(get_db),
) -> list[DeviceOut]:
    rows = DeviceRepository(conn).list_devices(
        manufacturer=manufacturer,
        inventory_number=inventory_number,
        device_type=device_type,
    )
    return [DeviceOut(**asdict(r)) for r in rows]


@app.get("/devices/{device_id}", response_model=DeviceOut)
async def get_device(device_id: int, conn: sqlite3.Connection = Depends(get_db)) -> DeviceOut:
    row = DeviceRepository(conn).get_by_id(device_id)
    if row is None:
        raise HTTPException(status_code=404, detail="Device not found")
    return DeviceOut(**asdict(row))


@app.post("/devices", response_model=DeviceOut, status_code=status.HTTP_201_CREATED)
async def create_device(payload: DeviceCreate, conn: sqlite3.Connection = Depends(get_db)) -> DeviceOut:
    if ManufacturerRepository(conn).get_by_id(payload.manufacturer_id) is None:
        raise HTTPException(status_code=400, detail="Unknown manufacturer_id")
    dev_repo = DeviceRepository(conn)
    try:
        new_id = dev_repo.create(
            payload.inventory_number,
            payload.device_type,
            payload.manufacturer_id,
            payload.model,
            payload.cost,
        )
    except sqlite3.IntegrityError as err:
        raise HTTPException(status_code=409, detail="Duplicate inventory_number") from err
    created = dev_repo.get_by_id(new_id)
    assert created is not None
    return DeviceOut(**asdict(created))


@app.patch("/devices/{device_id}", response_model=DeviceOut)
async def update_device(
    device_id: int,
    payload: DeviceUpdate,
    conn: sqlite3.Connection = Depends(get_db),
) -> DeviceOut:
    updated = DeviceRepository(conn).update(device_id, cost=payload.cost, model=payload.model)
    if updated is None:
        raise HTTPException(status_code=404, detail="Device not found")
    return DeviceOut(**asdict(updated))


@app.delete("/devices/{device_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_device(device_id: int, conn: sqlite3.Connection = Depends(get_db)) -> None:
    if not DeviceRepository(conn).delete_by_id(device_id):
        raise HTTPException(status_code=404, detail="Device not found")


@app.get("/manufacturers/{manufacturer_id}/devices", response_model=list[DeviceOut])
async def get_manufacturer_devices(
    manufacturer_id: int, conn: sqlite3.Connection = Depends(get_db)
) -> list[DeviceOut]:
    if ManufacturerRepository(conn).get_by_id(manufacturer_id) is None:
        raise HTTPException(status_code=404, detail="Manufacturer not found")
    rows = DeviceRepository(conn).list_by_manufacturer_id(manufacturer_id)
    return [DeviceOut(**asdict(r)) for r in rows]
