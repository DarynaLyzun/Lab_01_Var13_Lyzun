"""Production тести Lab 10."""

import os
import tempfile
import unittest
from fastapi.testclient import TestClient

os.environ["DATABASE_URL"] = f"sqlite:///{tempfile.gettempdir()}/lab10_test.db"
os.environ["APP_ENV"] = "test"
os.environ["LOG_LEVEL"] = "DEBUG"

from inventory_service.api import app


class TestProductionAPI(unittest.TestCase):
    def setUp(self) -> None:
        self.client = TestClient(app)

    def test_health(self) -> None:
        r = self.client.get("/health")
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.json()["status"], "ok")

    def test_devices_and_statistics(self) -> None:
        r_dev = self.client.get("/devices")
        self.assertEqual(r_dev.status_code, 200)
        self.assertGreaterEqual(len(r_dev.json()), 2)

        r_stats = self.client.get("/statistics")
        self.assertEqual(r_stats.status_code, 200)
        self.assertGreater(r_stats.json()["total_cost"], 0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
