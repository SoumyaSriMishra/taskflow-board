import sqlite3
from typing import Any, Dict, List, Optional
from app.schemas import TaskCreate, TaskUpdate

# -----------------------------------------------------------------------------
# Required Complex Queries (Section 4.2)
# -----------------------------------------------------------------------------

def query_a_column_stats(db: sqlite3.Connection, board_id: int) -> List[Dict[str, Any]]:
    """
    Query A — task count per column on a board (GROUP BY + LEFT JOIN).
    """
    query = """
    SELECT c.id AS column_id, c.name AS column_name, COUNT(t.id) AS task_count
    FROM columns c
    LEFT JOIN tasks t ON t.column_id = c.id
    WHERE c.board_id = ?
    GROUP BY c.id, c.name
    ORDER BY c.position;
    """
    cursor = db.cursor()
    cursor.execute(query, (board_id,))
    rows = cursor.fetchall()
    return [dict(row) for row in rows]


def query_b_tasks_by_priority(db: sqlite3.Connection, board_id: int, priority: str) -> List[Dict[str, Any]]:
    """
    Query B — tasks with a given priority, newest first (JOIN + WHERE + ORDER BY).
    """
    query = """
    SELECT t.id, t.title, t.description, t.priority, t.created_at, t.column_id
    FROM tasks t
    JOIN columns c ON c.id = t.column_id
    WHERE c.board_id = ? AND t.priority = ?
    ORDER BY t.created_at DESC;
    """
    cursor = db.cursor()
    cursor.execute(query, (board_id, priority))
    rows = cursor.fetchall()
    return [dict(row) for row in rows]


# -----------------------------------------------------------------------------
# Boards & Columns Operations
# -----------------------------------------------------------------------------

def get_boards(db: sqlite3.Connection) -> List[Dict[str, Any]]:
    cursor = db.cursor()
    cursor.execute("SELECT id, name, created_at FROM boards ORDER BY id ASC;")
    return [dict(row) for row in cursor.fetchall()]


def get_board(db: sqlite3.Connection, board_id: int) -> Optional[Dict[str, Any]]:
    cursor = db.cursor()
    cursor.execute("SELECT id, name, created_at FROM boards WHERE id = ?;", (board_id,))
    row = cursor.fetchone()
    return dict(row) if row else None


def get_board_with_columns_and_tasks(db: sqlite3.Connection, board_id: int) -> Optional[Dict[str, Any]]:
    board = get_board(db, board_id)
    if not board:
        return None

    cursor = db.cursor()
    cursor.execute(
        "SELECT id, board_id, name, position FROM columns WHERE board_id = ? ORDER BY position ASC, id ASC;",
        (board_id,),
    )
    columns = [dict(col) for col in cursor.fetchall()]

    for col in columns:
        cursor.execute(
            """
            SELECT id, column_id, title, description, priority, created_at
            FROM tasks
            WHERE column_id = ?
            ORDER BY created_at ASC, id ASC;
            """,
            (col["id"],),
        )
        col["tasks"] = [dict(task) for task in cursor.fetchall()]

    board["columns"] = columns
    return board


def get_column(db: sqlite3.Connection, column_id: int) -> Optional[Dict[str, Any]]:
    cursor = db.cursor()
    cursor.execute("SELECT id, board_id, name, position FROM columns WHERE id = ?;", (column_id,))
    row = cursor.fetchone()
    return dict(row) if row else None


def get_board_tasks(db: sqlite3.Connection, board_id: int, priority: Optional[str] = None) -> List[Dict[str, Any]]:
    if priority:
        return query_b_tasks_by_priority(db, board_id, priority)
    
    query = """
    SELECT t.id, t.title, t.description, t.priority, t.created_at, t.column_id
    FROM tasks t
    JOIN columns c ON c.id = t.column_id
    WHERE c.board_id = ?
    ORDER BY t.created_at DESC;
    """
    cursor = db.cursor()
    cursor.execute(query, (board_id,))
    return [dict(row) for row in cursor.fetchall()]


# -----------------------------------------------------------------------------
# Tasks Operations
# -----------------------------------------------------------------------------

def get_task(db: sqlite3.Connection, task_id: int) -> Optional[Dict[str, Any]]:
    cursor = db.cursor()
    cursor.execute(
        "SELECT id, column_id, title, description, priority, created_at FROM tasks WHERE id = ?;",
        (task_id,),
    )
    row = cursor.fetchone()
    return dict(row) if row else None


def create_task(db: sqlite3.Connection, task_in: TaskCreate) -> Dict[str, Any]:
    column = get_column(db, task_in.column_id)
    if not column:
        raise ValueError(f"Column with ID {task_in.column_id} not found")

    cursor = db.cursor()
    cursor.execute(
        """
        INSERT INTO tasks (column_id, title, description, priority)
        VALUES (?, ?, ?, ?);
        """,
        (task_in.column_id, task_in.title, task_in.description, task_in.priority),
    )
    db.commit()
    task_id = cursor.lastrowid
    task = get_task(db, task_id)
    if not task:
        raise RuntimeError("Failed to retrieve newly created task")
    return task


def update_task(db: sqlite3.Connection, task_id: int, task_in: TaskUpdate) -> Optional[Dict[str, Any]]:
    existing = get_task(db, task_id)
    if not existing:
        return None

    update_fields = []
    params = []

    if task_in.title is not None:
        update_fields.append("title = ?")
        params.append(task_in.title)
    if task_in.description is not None:
        update_fields.append("description = ?")
        params.append(task_in.description)
    if task_in.priority is not None:
        update_fields.append("priority = ?")
        params.append(task_in.priority)

    if update_fields:
        params.append(task_id)
        query = f"UPDATE tasks SET {', '.join(update_fields)} WHERE id = ?;"
        cursor = db.cursor()
        cursor.execute(query, tuple(params))
        db.commit()

    return get_task(db, task_id)


def move_task(db: sqlite3.Connection, task_id: int, column_id: int) -> Optional[Dict[str, Any]]:
    existing = get_task(db, task_id)
    if not existing:
        return None

    target_column = get_column(db, column_id)
    if not target_column:
        raise ValueError(f"Destination column with ID {column_id} does not exist")

    cursor = db.cursor()
    cursor.execute("UPDATE tasks SET column_id = ? WHERE id = ?;", (column_id, task_id))
    db.commit()
    return get_task(db, task_id)


def delete_task(db: sqlite3.Connection, task_id: int) -> bool:
    existing = get_task(db, task_id)
    if not existing:
        return False

    cursor = db.cursor()
    cursor.execute("DELETE FROM tasks WHERE id = ?;", (task_id,))
    db.commit()
    return True
