import pytest
from fastapi.testclient import TestClient

def test_create_task_empty_title_fails(client: TestClient):
    """Test that creating a task with an empty or whitespace-only title is rejected with a 4xx code."""
    # Test empty string
    res1 = client.post("/tasks", json={"column_id": 1, "title": "", "priority": "Medium"})
    assert res1.status_code in (400, 422)

    # Test whitespace-only string
    res2 = client.post("/tasks", json={"column_id": 1, "title": "   ", "priority": "Medium"})
    assert res2.status_code in (400, 422)

    # Test missing title field
    res3 = client.post("/tasks", json={"column_id": 1, "priority": "Medium"})
    assert res3.status_code in (400, 422)


def test_create_task_success(client: TestClient):
    """Test creating a valid task successfully."""
    payload = {
        "column_id": 1,
        "title": "New Integration Feature",
        "description": "Implement OAuth2 provider integration",
        "priority": "High",
    }
    response = client.post("/tasks", json=payload)
    assert response.status_code == 201
    data = response.json()
    assert data["title"] == "New Integration Feature"
    assert data["description"] == "Implement OAuth2 provider integration"
    assert data["priority"] == "High"
    assert data["column_id"] == 1
    assert "id" in data
    assert "created_at" in data


def test_move_task_updates_column(client: TestClient):
    """Test moving a task updates its column_id correctly."""
    # Task 1 starts in column 1 (To Do)
    get_res = client.get("/tasks/1")
    assert get_res.status_code == 200
    assert get_res.json()["column_id"] == 1

    # Move task 1 to column 2 (In Progress)
    move_res = client.patch("/tasks/1/move", json={"column_id": 2})
    assert move_res.status_code == 200
    assert move_res.json()["column_id"] == 2

    # Verify task is now in column 2 when fetching directly
    verify_res = client.get("/tasks/1")
    assert verify_res.status_code == 200
    assert verify_res.json()["column_id"] == 2


def test_update_task_fields(client: TestClient):
    """Test updating title, description, and priority on an existing task."""
    patch_res = client.patch(
        "/tasks/1",
        json={"title": "Updated Task Title", "priority": "Low", "description": "Updated desc"},
    )
    assert patch_res.status_code == 200
    data = patch_res.json()
    assert data["title"] == "Updated Task Title"
    assert data["priority"] == "Low"
    assert data["description"] == "Updated desc"


def test_delete_task(client: TestClient):
    """Test deleting a task removes it."""
    del_res = client.delete("/tasks/1")
    assert del_res.status_code == 200

    # Fetching deleted task should return 404
    get_res = client.get("/tasks/1")
    assert get_res.status_code == 404
