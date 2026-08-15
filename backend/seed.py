import os
import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "taskflow.db"
SCHEMA_PATH = BASE_DIR / "schema.sql"

def seed_database(db_path: Path | str = DB_PATH) -> None:
    target_path = Path(db_path)
    
    # Remove existing database file if present to guarantee clean slate
    if target_path.exists():
        try:
            target_path.unlink()
        except Exception:
            pass

    conn = sqlite3.connect(str(target_path))
    conn.execute("PRAGMA foreign_keys = ON;")
    cursor = conn.cursor()

    # Load and execute schema
    with open(SCHEMA_PATH, "r", encoding="utf-8") as f:
        schema_sql = f.read()
    cursor.executescript(schema_sql)

    # 1. Insert Board
    cursor.execute(
        "INSERT INTO boards (id, name, created_at) VALUES (1, 'Sprint 14 — Core Delivery', datetime('now', '-7 days'));"
    )

    # 2. Insert Columns
    columns = [
        (1, 1, "To Do", 0),
        (2, 1, "In Progress", 1),
        (3, 1, "Done", 2),
    ]
    cursor.executemany(
        "INSERT INTO columns (id, board_id, name, position) VALUES (?, ?, ?, ?);",
        columns,
    )

    # 3. Insert 8 Tasks across columns and priorities (with at least 2 High priority)
    tasks = [
        # To Do
        (
            1,
            1,
            "Design monochromatic system tokens",
            "Establish CSS variables for strict black and white theme per recruiter spec.",
            "High",
            "datetime('now', '-5 days')",
        ),
        (
            2,
            1,
            "Implement database migration tests",
            "Verify all foreign keys and CHECK constraints enforce data integrity.",
            "Medium",
            "datetime('now', '-4 days')",
        ),
        (
            3,
            1,
            "Audit frontend keyboard navigation",
            "Ensure full accessibility compliance with ARIA roles and tab indices.",
            "Low",
            "datetime('now', '-3 days')",
        ),
        # In Progress
        (
            4,
            2,
            "Optimize SQL aggregation query",
            "Validate Query A task count per column index performance under high load.",
            "High",
            "datetime('now', '-2 days')",
        ),
        (
            5,
            2,
            "Build task move dropdown component",
            "Allow users to transition tasks between columns with clear visual feedback.",
            "Medium",
            "datetime('now', '-1 day')",
        ),
        (
            6,
            2,
            "Add offline network error banner",
            "Handle network disconnects gracefully with retry capabilities.",
            "Low",
            "datetime('now', '-12 hours')",
        ),
        # Done
        (
            7,
            3,
            "Setup FastAPI project scaffold",
            "Initialize repository with Pydantic v2 schemas and modular routers.",
            "High",
            "datetime('now', '-6 days')",
        ),
        (
            8,
            3,
            "Create initial schema.sql specification",
            "Define boards, columns, and tasks with cascading delete constraints.",
            "Medium",
            "datetime('now', '-5 days')",
        ),
    ]

    for task in tasks:
        cursor.execute(
            f"""
            INSERT INTO tasks (id, column_id, title, description, priority, created_at)
            VALUES (?, ?, ?, ?, ?, {task[5]});
            """,
            (task[0], task[1], task[2], task[3], task[4]),
        )

    conn.commit()
    conn.close()

if __name__ == "__main__":
    seed_database()
