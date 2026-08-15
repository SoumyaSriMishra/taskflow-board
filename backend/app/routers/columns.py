import sqlite3
from typing import Any, Dict
from fastapi import APIRouter, Depends, HTTPException
from app.database import get_db
from app import crud

router = APIRouter(prefix="/columns", tags=["columns"])

@router.get("/{column_id}", response_model=Dict[str, Any])
def get_column(column_id: int, db: sqlite3.Connection = Depends(get_db)):
    column = crud.get_column(db, column_id)
    if not column:
        raise HTTPException(status_code=404, detail=f"Column with ID {column_id} not found")
    return column
