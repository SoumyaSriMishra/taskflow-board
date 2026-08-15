import os
import sqlite3
from pathlib import Path
from typing import Generator

BASE_DIR = Path(__file__).resolve().parent.parent
DEFAULT_DB_PATH = BASE_DIR / "taskflow.db"
SCHEMA_PATH = BASE_DIR / "schema.sql"

def get_db_path() -> Path:
    env_path = os.getenv("TASKFLOW_DB_PATH")
    if env_path:
        return Path(env_path)
    return DEFAULT_DB_PATH

def get_connection(db_path: Path | str | None = None) -> sqlite3.Connection:
    target_path = Path(db_path) if db_path else get_db_path()
    target_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(target_path), check_same_thread=False)
    conn.execute("PRAGMA foreign_keys = ON;")
    conn.row_factory = sqlite3.Row
    return conn

def init_db(db_path: Path | str | None = None) -> None:
    conn = get_connection(db_path)
    try:
        with open(SCHEMA_PATH, "r", encoding="utf-8") as f:
            schema_sql = f.read()
        conn.executescript(schema_sql)
        conn.commit()

        # If database has no boards, auto-seed default board and columns so live demo is never empty
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM boards;")
        count = cursor.fetchone()[0]
        if count == 0:
            cursor.execute(
                "INSERT INTO boards (id, name, created_at) VALUES (1, 'Sprint 14 — Core Delivery', datetime('now', '-7 days'));"
            )
            columns = [
                (1, 1, "To Do", 0),
                (2, 1, "In Progress", 1),
                (3, 1, "Done", 2),
            ]
            cursor.executemany(
                "INSERT INTO columns (id, board_id, name, position) VALUES (?, ?, ?, ?);",
                columns,
            )
            sample_tasks = [
                (1, 1, "Design monochromatic system tokens", "Establish CSS variables for strict black and white theme.", "High"),
                (2, 1, "Implement database migration tests", "Verify all foreign keys and constraints enforce data integrity.", "Medium"),
                (3, 1, "Audit frontend keyboard navigation", "Ensure full accessibility compliance with ARIA roles.", "Low"),
                (4, 2, "Optimize SQL aggregation query", "Validate Query A task count per column index performance.", "High"),
                (5, 2, "Build task move dropdown component", "Allow users to transition tasks between columns smoothly.", "Medium"),
                (6, 2, "Add offline network error banner", "Handle network disconnects gracefully with retry capabilities.", "Low"),
                (7, 3, "Setup FastAPI project scaffold", "Initialize repository with Pydantic v2 schemas and modular routers.", "High"),
                (8, 3, "Create initial schema.sql specification", "Define boards, columns, and tasks with cascading delete constraints.", "Medium"),
            ]
            cursor.executemany(
                "INSERT INTO tasks (id, column_id, title, description, priority) VALUES (?, ?, ?, ?, ?);",
                sample_tasks,
            )
            conn.commit()
    finally:
        conn.close()

def get_db() -> Generator[sqlite3.Connection, None, None]:
    conn = get_connection()
    try:
        yield conn
    finally:
        conn.close()
