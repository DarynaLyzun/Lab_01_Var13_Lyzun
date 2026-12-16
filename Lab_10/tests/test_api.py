"""Pytest-тести production API та persistence layer."""

from fastapi.testclient import TestClient


def test_health(client: TestClient) -> None:
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json() == {"status": "ok", "env": "test", "log_level": "DEBUG"}


def test_manufacturers_and_devices(client: TestClient) -> None:
    r_mfg = client.get("/manufacturers")
    assert r_mfg.status_code == 200
    assert len(r_mfg.json()) == 3

    r_dev = client.get("/devices")
    assert r_dev.status_code == 200
    assert len(r_dev.json()) == 2


def test_create_device_and_statistics(client: TestClient) -> None:
    r_post = client.post(
        "/devices",
        json={
            "inventory_number": "INV-9001",
            "device_type": "Monitor",
            "manufacturer_id": 1,
            "model": "U2723QE",
            "cost": 24800.0,
        },
    )
    assert r_post.status_code == 201

    r_mfg_dev = client.get("/manufacturers/1/devices")
    assert r_mfg_dev.status_code == 200
    assert len(r_mfg_dev.json()) == 2

    r_stats = client.get("/statistics")
    assert r_stats.status_code == 200
    assert r_stats.json()["count"] == 3
    assert r_stats.json()["most_expensive"]["inventory_number"] == "INV-1002"
