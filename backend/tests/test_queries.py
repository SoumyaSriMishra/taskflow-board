import sqlite3
from fastapi.testclient import TestClient
from app.crud import query_a_column_stats, query_b_tasks_by_priority

def test_query_a_direct_database(db_conn: sqlite3.Connection):
    """
    Direct database-layer test for Query A:
    Count of tasks per column on a board using GROUP BY + LEFT JOIN.
    """
    stats = query_a_column_stats(db_conn, board_id=1)
    assert len(stats) == 3

    # Seed data has:
    # Column 1 (To Do): 3 tasks
    # Column 2 (In Progress): 3 tasks
    # Column 3 (Done): 2 tasks
    stats_dict = {row["column_name"]: row["task_count"] for row in stats}
    assert stats_dict["To Do"] == 3
    assert stats_dict["In Progress"] == 3
    assert stats_dict["Done"] == 2


def test_query_b_direct_database(db_conn: sqlite3.Connection):
    """
    Direct database-layer test for Query B:
    Tasks with a given priority, ordered newest first (created_at DESC).
    """
    high_tasks = query_b_tasks_by_priority(db_conn, board_id=1, priority="High")
    assert len(high_tasks) >= 2

    # All returned tasks must have High priority
    for task in high_tasks:
        assert task["priority"] == "High"

    # Verify descending ordering by created_at
    created_at_list = [task["created_at"] for task in high_tasks]
    assert created_at_list == sorted(created_at_list, reverse=True)


def test_query_a_endpoint(client: TestClient):
    """Test the GET /boards/{id}/stats endpoint that wraps Query A."""
    response = client.get("/boards/1/stats")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 3
    counts = {item["column_name"]: item["task_count"] for item in data}
    assert counts == {"To Do": 3, "In Progress": 3, "Done": 2}


def test_query_b_endpoint(client: TestClient):
    """Test the GET /boards/{id}/tasks?priority=High endpoint that wraps Query B."""
    response = client.get("/boards/1/tasks?priority=High")
    assert response.status_code == 200
    data = response.json()
    assert len(data) >= 2
    for task in data:
        assert task["priority"] == "High"
