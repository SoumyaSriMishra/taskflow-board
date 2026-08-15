import os
import tempfile
import sqlite3
from pathlib import Path
from typing import Generator
import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.database import get_db
from seed import seed_database

SCHEMA_PATH = Path(__file__).resolve().parent.parent / "schema.sql"

@pytest.fixture
def temp_db_path() -> Generator[str, None, None]:
    fd, path = tempfile.mkstemp(suffix=".db")
    os.close(fd)
    seed_database(path)
    yield path
    try:
        if os.path.exists(path):
            os.remove(path)
    except Exception:
        pass

@pytest.fixture
def db_conn(temp_db_path: str) -> Generator[sqlite3.Connection, None, None]:
    conn = sqlite3.connect(temp_db_path)
    conn.execute("PRAGMA foreign_keys = ON;")
    conn.row_factory = sqlite3.Row
    yield conn
    conn.close()

@pytest.fixture
def client(temp_db_path: str) -> Generator[TestClient, None, None]:
    def override_get_db():
        conn = sqlite3.connect(temp_db_path)
        conn.execute("PRAGMA foreign_keys = ON;")
        conn.row_factory = sqlite3.Row
        try:
            yield conn
        finally:
            conn.close()

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()
