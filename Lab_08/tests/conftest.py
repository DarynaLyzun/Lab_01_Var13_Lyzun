"""Pytest fixtures для ізольованої SQLite БД та TestClient."""

from pathlib import Path
import pytest
from fastapi.testclient import TestClient

from inventory_service.api import app


@pytest.fixture
def client(tmp_path: Path) -> TestClient:
    app.state.db_path = str(tmp_path / "test_api.db")
    return TestClient(app)
