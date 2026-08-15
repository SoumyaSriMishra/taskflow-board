import sqlite3
from typing import Any, Dict, List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from app.database import get_db
from app import crud, schemas

router = APIRouter(prefix="/boards", tags=["boards"])

@router.get("", response_model=List[Dict[str, Any]])
def list_boards(db: sqlite3.Connection = Depends(get_db)):
    return crud.get_boards(db)

@router.get("/{board_id}", response_model=schemas.BoardRead)
def get_board(board_id: int, db: sqlite3.Connection = Depends(get_db)):
    board = crud.get_board_with_columns_and_tasks(db, board_id)
    if not board:
        raise HTTPException(status_code=404, detail=f"Board with ID {board_id} not found")
    return board

@router.get("/{board_id}/stats", response_model=List[schemas.ColumnStats])
def get_board_stats(board_id: int, db: sqlite3.Connection = Depends(get_db)):
    board = crud.get_board(db, board_id)
    if not board:
        raise HTTPException(status_code=404, detail=f"Board with ID {board_id} not found")
    return crud.query_a_column_stats(db, board_id)

@router.get("/{board_id}/tasks", response_model=List[schemas.TaskRead])
def get_board_tasks(
    board_id: int,
    priority: Optional[str] = Query(None, description="Optional priority filter (Low, Medium, High)"),
    db: sqlite3.Connection = Depends(get_db),
):
    board = crud.get_board(db, board_id)
    if not board:
        raise HTTPException(status_code=404, detail=f"Board with ID {board_id} not found")
    
    if priority and priority not in ("Low", "Medium", "High"):
        raise HTTPException(status_code=400, detail="Invalid priority. Allowed values: Low, Medium, High")

    return crud.get_board_tasks(db, board_id, priority)
