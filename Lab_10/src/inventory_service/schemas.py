"""Pydantic-схеми запитів та відповідей REST API."""

from pydantic import BaseModel, Field


class ManufacturerOut(BaseModel):
    id: int
    name: str
    country: str


class DeviceCreate(BaseModel):
    inventory_number: str = Field(..., min_length=3, max_length=32)
    device_type: str = Field(..., min_length=2)
    manufacturer_id: int = Field(..., gt=0)
    model: str = Field(..., min_length=1)
    cost: float = Field(..., ge=0.0)


class DeviceUpdate(BaseModel):
    cost: float | None = Field(default=None, ge=0.0)
    model: str | None = Field(default=None, min_length=1)


class DeviceOut(BaseModel):
    id: int
    inventory_number: str
    device_type: str
    manufacturer_id: int
    manufacturer_name: str
    model: str
    cost: float


class StatisticsOut(BaseModel):
    total_devices: int
    total_cost: float
    average_cost: float
    most_expensive: DeviceOut | None
