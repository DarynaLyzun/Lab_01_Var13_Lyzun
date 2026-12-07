"""Pytest API та async HTTPX тести для системи обліку техніки (Варіант 13)."""

import asyncio
from fastapi.testclient import TestClient
import httpx
import pytest

from inventory_service.api import app
from inventory_service.async_client import fetch_parallel_devices


def test_root_endpoint(client: TestClient) -> None:
    r = client.get("/")
    assert r.status_code == 200
    assert r.json()["service"] == "inventory-service"


def test_list_and_filter_devices(client: TestClient) -> None:
    r_all = client.get("/devices")
    assert r_all.status_code == 200
    assert len(r_all.json()) == 2

    r_dell = client.get("/devices", params={"manufacturer": "Dell"})
    assert r_dell.status_code == 200
    assert len(r_dell.json()) == 1
    assert r_dell.json()[0]["inventory_number"] == "INV-8001"


def test_get_device_and_not_found(client: TestClient) -> None:
    r_ok = client.get("/devices/1")
    assert r_ok.status_code == 200
    assert r_ok.json()["inventory_number"] == "INV-8001"

    r_404 = client.get("/devices/9999")
    assert r_404.status_code == 404


def test_create_update_delete_device(client: TestClient) -> None:
    r_post = client.post(
        "/devices",
        json={
            "inventory_number": "INV-8099",
            "device_type": "Printer",
            "manufacturer_id": 3,
            "model": "LaserJet M404dn",
            "cost": 14200.0,
        },
    )
    assert r_post.status_code == 201
    new_id = r_post.json()["id"]

    # Duplicate inventory_number -> 409
    r_dup = client.post(
        "/devices",
        json={
            "inventory_number": "INV-8099",
            "device_type": "Printer",
            "manufacturer_id": 3,
            "model": "Dup",
            "cost": 1000.0,
        },
    )
    assert r_dup.status_code == 409

    # PATCH cost
    r_patch = client.patch(f"/devices/{new_id}", json={"cost": 15500.0})
    assert r_patch.status_code == 200
    assert r_patch.json()["cost"] == 15500.0

    # DELETE
    r_del = client.delete(f"/devices/{new_id}")
    assert r_del.status_code == 204
    assert client.get(f"/devices/{new_id}").status_code == 404


def test_manufacturer_devices_and_statistics(client: TestClient) -> None:
    r_mfg = client.get("/manufacturers/1/devices")
    assert r_mfg.status_code == 200
    assert all(d["manufacturer_id"] == 1 for d in r_mfg.json())

    r_stats = client.get("/devices/statistics")
    assert r_stats.status_code == 200
    data = r_stats.json()
    assert data["total_devices"] == 2
    assert data["total_cost"] == 148500.0
    assert data["most_expensive"]["inventory_number"] == "INV-8002"


def test_async_httpx_gather_with_semaphore(client: TestClient) -> None:
    # client fixture configures app.state.db_path
    async def _run() -> list[dict]:
        transport = httpx.ASGITransport(app=app)
        async with httpx.AsyncClient(transport=transport, base_url="http://test") as ac:
            return await fetch_parallel_devices(ac, [1, 2])

    res = asyncio.run(_run())
    assert len(res) == 2
    assert {r["inventory_number"] for r in res} == {"INV-8001", "INV-8002"}
