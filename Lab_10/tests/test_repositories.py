"""Тести SQLite-репозиторію для ЛР №10."""

from pathlib import Path
from inventory_service.database import get_connection
from inventory_service.repositories import InventoryRepository


def test_inventory_repository_crud(tmp_path: Path) -> None:
    conn = get_connection(f"sqlite:///{tmp_path / 'repo10.db'}")
    repo = InventoryRepository(conn)
    assert len(repo.list_manufacturers()) == 3
    created = repo.create_device("INV-9901", "Laptop", 1, "XPS 15", 65000.0)
    assert created["inventory_number"] == "INV-9901"
    stats = repo.get_statistics()
    assert stats["count"] == 3
    conn.close()
