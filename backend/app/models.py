from dataclasses import dataclass
from typing import Optional

@dataclass
class Board:
    id: int
    name: str
    created_at: str

@dataclass
class Column:
    id: int
    board_id: int
    name: str
    position: int

@dataclass
class Task:
    id: int
    column_id: int
    title: str
    description: Optional[str]
    priority: str
    created_at: str
