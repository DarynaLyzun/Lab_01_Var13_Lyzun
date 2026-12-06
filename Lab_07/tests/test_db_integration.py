"""Інтеграційні тести БД (CRUD, filter, UNIQUE, aggregates, rollback, migration)."""

import importlib.util
from pathlib import Path
import sqlite3
import unittest

from inventory_service.database import get_connection, init_schema
from inventory_service.repositories import DeviceRepository, ManufacturerRepository


def load_migration():
    spec = importlib.util.spec_from_file_location("mig001", Path("migrations/001_add_purchase_date.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class TestInventoryDB(unittest.TestCase):
    def setUp(self) -> None:
        self.conn = get_connection(":memory:")
        init_schema(self.conn)
        self.mfg_repo = ManufacturerRepository(self.conn)
        self.dev_repo = DeviceRepository(self.conn)
        self.dell_id = self.mfg_repo.create("Dell", "USA")
        self.hp_id = self.mfg_repo.create("HP", "USA")

    def tearDown(self) -> None:
        self.conn.close()

    def test_crud_and_aggregates(self) -> None:
        self.dev_repo.create("INV-701", "Laptop", self.dell_id, "Latitude 7440", 54000.0)
        self.dev_repo.create("INV-702", "Printer", self.hp_id, "LaserJet M404", 14200.0)
        self.assertTrue(self.dev_repo.update_cost("INV-701", 56000.0))
        stats = self.dev_repo.get_statistics()
        self.assertEqual(stats["count"], 2)
        self.assertEqual(stats["total_cost"], 70200.0)
        self.assertEqual(stats["most_expensive"]["inventory_number"], "INV-701")
        self.assertTrue(self.dev_repo.delete("INV-702"))
        self.assertIsNone(self.dev_repo.get_by_inventory_number("INV-702"))

    def test_unique_and_rollback(self) -> None:
        self.dev_repo.create("INV-701", "Laptop", self.dell_id, "Latitude 7440", 54000.0)
        with self.assertRaises(sqlite3.IntegrityError):
            self.dev_repo.batch_register([
                ("INV-703", "Monitor", self.dell_id, "U2723QE", 24800.0),
                ("INV-701", "Laptop", self.dell_id, "Duplicate", 10000.0),
            ])
        # INV-703 не повинен зберегтися через rollback!
        self.assertIsNone(self.dev_repo.get_by_inventory_number("INV-703"))

    def test_migration_adds_purchase_date(self) -> None:
        mig = load_migration()
        mig.upgrade(self.conn)
        self.dev_repo.create("INV-705", "Laptop", self.dell_id, "XPS 13", 61000.0, purchase_date="2026-10-15")
        row = self.dev_repo.get_by_inventory_number("INV-705")
        self.assertIsNotNone(row)
        self.assertEqual(row.purchase_date, "2026-10-15")


if __name__ == "__main__":
    unittest.main(verbosity=2)
