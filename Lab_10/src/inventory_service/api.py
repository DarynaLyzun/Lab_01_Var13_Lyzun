"""Production FastAPI застосунок із SQLite persistence, NumPy-аналітикою та /health."""

import logging
import sqlite3
from typing import Any, Iterator

from fastapi import Depends, FastAPI, HTTPException, Query, status
from pydantic import BaseModel, Field

from inventory_service.config import get_settings
from inventory_service.database import get_connection
from inventory_service.repositories import InventoryRepository

settings = get_settings()
logging.basicConfig(level=getattr(logging, settings.log_level.upper(), logging.INFO))

app = FastAPI(title="Inventory Service Production API", version="1.0.0")


def get_db() -> Iterator[sqlite3.Connection]:
    current = get_settings()
    conn = get_connection(current.database_url)
    try:
        yield conn
    finally:
        conn.close()


class DeviceIn(BaseModel):
    inventory_number: str = Field(..., min_length=3)
    device_type: str
    manufacturer_id: int = Field(..., gt=0)
    model: str
    cost: float = Field(..., ge=0.0)


@app.get("/health")
def health() -> dict[str, str]:
    current = get_settings()
    return {"status": "ok", "env": current.app_env, "log_level": current.log_level}


@app.get("/manufacturers")
def list_manufacturers(conn: sqlite3.Connection = Depends(get_db)) -> list[dict[str, Any]]:
    return InventoryRepository(conn).list_manufacturers()


@app.get("/manufacturers/{mfg_id}/devices")
def list_manufacturer_devices(
    mfg_id: int, conn: sqlite3.Connection = Depends(get_db)
) -> list[dict[str, Any]]:
    return InventoryRepository(conn).list_by_manufacturer_id(mfg_id)


@app.get("/devices")
def list_devices(
    manufacturer: str | None = Query(default=None),
    conn: sqlite3.Connection = Depends(get_db),
) -> list[dict[str, Any]]:
    return InventoryRepository(conn).list_devices(manufacturer=manufacturer)


@app.post("/devices", status_code=status.HTTP_201_CREATED)
def create_device(
    payload: DeviceIn, conn: sqlite3.Connection = Depends(get_db)
) -> dict[str, Any]:
    try:
        return InventoryRepository(conn).create_device(
            payload.inventory_number,
            payload.device_type,
            payload.manufacturer_id,
            payload.model,
            payload.cost,
        )
    except sqlite3.IntegrityError as err:
        raise HTTPException(status_code=409, detail=str(err)) from err


@app.get("/statistics")
def get_statistics(conn: sqlite3.Connection = Depends(get_db)) -> dict[str, Any]:
    return InventoryRepository(conn).get_statistics()
