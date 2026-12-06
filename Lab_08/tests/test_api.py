"""API інтеграційні тести (TestClient + async HTTPX)."""

import asyncio
import unittest

from fastapi.testclient import TestClient
import httpx

from inventory_service.api import app
from inventory_service.async_client import fetch_parallel_devices


class TestInventoryAPI(unittest.TestCase):
    def setUp(self) -> None:
        self.client = TestClient(app)

    def test_crud_and_statistics_flow(self) -> None:
        r_list = self.client.get("/devices")
        self.assertEqual(r_list.status_code, 200)

        r_post = self.client.post(
            "/devices",
            json={
                "inventory_number": "INV-8099",
                "device_type": "Printer",
                "manufacturer_id": 3,
                "model": "LaserJet M404dn",
                "cost": 14200.0,
            },
        )
        self.assertEqual(r_post.status_code, 201)
        new_id = r_post.json()["id"]

        r_patch = self.client.patch(f"/devices/{new_id}", json={"cost": 15500.0})
        self.assertEqual(r_patch.status_code, 200)
        self.assertEqual(r_patch.json()["cost"], 15500.0)

        r_mfg = self.client.get("/manufacturers/1/devices")
        self.assertEqual(r_mfg.status_code, 200)
        self.assertTrue(all(d["manufacturer_id"] == 1 for d in r_mfg.json()))

        r_stats = self.client.get("/devices/statistics")
        self.assertEqual(r_stats.status_code, 200)
        self.assertGreaterEqual(r_stats.json()["total_devices"], 3)

        r_del = self.client.delete(f"/devices/{new_id}")
        self.assertEqual(r_del.status_code, 204)

    def test_async_httpx_gather_with_semaphore(self) -> None:
        async def _run() -> list[dict]:
            transport = httpx.ASGITransport(app=app)
            async with httpx.AsyncClient(transport=transport, base_url="http://test") as ac:
                return await fetch_parallel_devices(ac, [1, 2])

        res = asyncio.run(_run())
        self.assertEqual(len(res), 2)
        self.assertEqual(res[0]["inventory_number"], "INV-8001")


if __name__ == "__main__":
    unittest.main(verbosity=2)
