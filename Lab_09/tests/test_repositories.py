"""Тести Repository Layer (SQLite) для ЛР №9."""

from pathlib import Path
import sqlite3

from inventory_service.database import init_schema
from inventory_service.repositories import DeviceRepository, ManufacturerRepository


def test_repository_crud_and_stats(tmp_path: Path) -> None:
    conn = sqlite3.connect(str(tmp_path / "repo9.db"))
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    init_schema(conn)

    mfg_repo = ManufacturerRepository(conn)
    dev_repo = DeviceRepository(conn)
    dell_id = mfg_repo.create("Dell", "USA")
    dev_id = dev_repo.create("INV-90", "Laptop", dell_id, "Latitude 5540", 42000.0)

    row = dev_repo.get_by_id(dev_id)
    assert row is not None and row.inventory_number == "INV-90"

    updated = dev_repo.update(dev_id, cost=45000.0)
    assert updated is not None and updated.cost == 45000.0

    stats = dev_repo.get_statistics()
    assert stats["total_devices"] == 1
    assert stats["total_cost"] == 45000.0
    assert dev_repo.delete_by_id(dev_id) is True
    conn.close()
