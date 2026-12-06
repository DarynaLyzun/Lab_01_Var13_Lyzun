"""FastAPI REST API системи обліку комп'ютерної техніки (Варіант 13)."""

from fastapi import FastAPI, HTTPException, Query, status

from inventory_service.schemas import (
    DeviceCreate,
    DeviceOut,
    DeviceUpdate,
    ManufacturerOut,
    StatisticsOut,
)

app = FastAPI(title="Computer Inventory REST API", version="0.8.0")

_manufacturers: dict[int, ManufacturerOut] = {
    1: ManufacturerOut(id=1, name="Dell", country="USA"),
    2: ManufacturerOut(id=2, name="Apple", country="USA"),
    3: ManufacturerOut(id=3, name="HP", country="USA"),
}

_devices: dict[int, DeviceOut] = {
    1: DeviceOut(id=1, inventory_number="INV-8001", device_type="Laptop", manufacturer_id=1, manufacturer_name="Dell", model="Latitude 7440", cost=54000.0),
    2: DeviceOut(id=2, inventory_number="INV-8002", device_type="Laptop", manufacturer_id=2, manufacturer_name="Apple", model="MacBook Pro 14", cost=94500.0),
}
_next_device_id = 3


@app.get("/devices/statistics", response_model=StatisticsOut)
async def get_statistics() -> StatisticsOut:
    items = list(_devices.values())
    total_cost = round(sum(d.cost for d in items), 2)
    avg_cost = round(total_cost / len(items), 2) if items else 0.0
    top = max(items, key=lambda d: d.cost) if items else None
    return StatisticsOut(
        total_devices=len(items),
        total_cost=total_cost,
        average_cost=avg_cost,
        most_expensive=top,
    )


@app.get("/devices", response_model=list[DeviceOut])
async def list_devices(
    manufacturer: str | None = Query(default=None),
    inventory_number: str | None = Query(default=None),
) -> list[DeviceOut]:
    items = list(_devices.values())
    if manufacturer:
        items = [d for d in items if d.manufacturer_name.lower() == manufacturer.lower()]
    if inventory_number:
        items = [d for d in items if d.inventory_number == inventory_number]
    return items


@app.get("/devices/{device_id}", response_model=DeviceOut)
async def get_device(device_id: int) -> DeviceOut:
    if device_id not in _devices:
        raise HTTPException(status_code=404, detail="Device not found")
    return _devices[device_id]


@app.post("/devices", response_model=DeviceOut, status_code=status.HTTP_201_CREATED)
async def create_device(payload: DeviceCreate) -> DeviceOut:
    global _next_device_id
    if payload.manufacturer_id not in _manufacturers:
        raise HTTPException(status_code=400, detail="Unknown manufacturer_id")
    if any(d.inventory_number == payload.inventory_number for d in _devices.values()):
        raise HTTPException(status_code=409, detail="Duplicate inventory_number")
    mfg = _manufacturers[payload.manufacturer_id]
    item = DeviceOut(
        id=_next_device_id,
        inventory_number=payload.inventory_number,
        device_type=payload.device_type,
        manufacturer_id=mfg.id,
        manufacturer_name=mfg.name,
        model=payload.model,
        cost=round(payload.cost, 2),
    )
    _devices[_next_device_id] = item
    _next_device_id += 1
    return item


@app.patch("/devices/{device_id}", response_model=DeviceOut)
async def update_device(device_id: int, payload: DeviceUpdate) -> DeviceOut:
    if device_id not in _devices:
        raise HTTPException(status_code=404, detail="Device not found")
    cur = _devices[device_id]
    updated = cur.copy(
        update={
            "cost": round(payload.cost, 2) if payload.cost is not None else cur.cost,
            "model": payload.model if payload.model is not None else cur.model,
        }
    )
    _devices[device_id] = updated
    return updated


@app.delete("/devices/{device_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_device(device_id: int) -> None:
    if device_id not in _devices:
        raise HTTPException(status_code=404, detail="Device not found")
    del _devices[device_id]


@app.get("/manufacturers/{manufacturer_id}/devices", response_model=list[DeviceOut])
async def get_manufacturer_devices(manufacturer_id: int) -> list[DeviceOut]:
    if manufacturer_id not in _manufacturers:
        raise HTTPException(status_code=404, detail="Manufacturer not found")
    return [d for d in _devices.values() if d.manufacturer_id == manufacturer_id]
