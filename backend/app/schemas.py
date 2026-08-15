from typing import Literal, Optional, List
from pydantic import BaseModel, Field, field_validator, ConfigDict

PriorityType = Literal["Low", "Medium", "High"]

class TaskBase(BaseModel):
    title: str = Field(..., min_length=1, description="Title of the task")
    description: Optional[str] = Field(default=None, description="Detailed description")
    priority: PriorityType = Field(default="Medium", description="Priority: Low, Medium, or High")

    @field_validator("title")
    @classmethod
    def validate_title_not_whitespace(cls, v: str) -> str:
        if not v or not v.strip():
            raise ValueError("Title cannot be empty or whitespace-only")
        return v.strip()

class TaskCreate(TaskBase):
    column_id: int = Field(..., description="ID of the column this task belongs to")

class TaskUpdate(BaseModel):
    title: Optional[str] = Field(default=None, description="Updated title")
    description: Optional[str] = Field(default=None, description="Updated description")
    priority: Optional[PriorityType] = Field(default=None, description="Updated priority")

    @field_validator("title")
    @classmethod
    def validate_optional_title(cls, v: Optional[str]) -> Optional[str]:
        if v is not None:
            if not v.strip():
                raise ValueError("Title cannot be empty or whitespace-only")
            return v.strip()
        return v

class TaskMove(BaseModel):
    column_id: int = Field(..., description="Destination column ID")

class TaskRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    column_id: int
    title: str
    description: Optional[str] = None
    priority: PriorityType
    created_at: str

class ColumnRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    board_id: int
    name: str
    position: int
    tasks: List[TaskRead] = []

class BoardRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    created_at: str
    columns: List[ColumnRead] = []

class ColumnStats(BaseModel):
    column_id: int
    column_name: str
    task_count: int

class BoardStats(BaseModel):
    board_id: int
    stats: List[ColumnStats]
