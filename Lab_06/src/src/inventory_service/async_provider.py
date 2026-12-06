"""Асинхронний провайдер даних інвентаризації для тестування через AsyncMock."""

from typing import Protocol


class AsyncInventoryClient(Protocol):
    async def fetch_device_price(self, inventory_number: str) -> float: ...


async def sync_device_price(client: AsyncInventoryClient, inventory_number: str) -> dict:
    price = await client.fetch_device_price(inventory_number)
    return {"inventory_number": inventory_number, "synced_price": round(price, 2)}
