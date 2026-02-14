from pydantic import BaseModel
from datetime import datetime
from typing import Optional


class TaskBase(BaseModel):
    title: str
    description: Optional[str] = None
    status: Optional[str] = "pending"
    priority: Optional[str] = "medium"
    due_date: Optional[datetime] = None


class TaskCreate(TaskBase):
    title: str
    description: Optional[str] = None
    priority: Optional[str] = "medium"
    due_date: Optional[datetime] = None

    class Config:
        json_schema_extra = {
            "example": {
                "title": "Complete project",
                "description": "Finish the todo app implementation",
                "priority": "high",
                "due_date": "2026-02-15T10:00:00Z"
            }
        }


class TaskUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    status: Optional[str] = None
    priority: Optional[str] = None
    due_date: Optional[datetime] = None

    class Config:
        json_schema_extra = {
            "example": {
                "title": "Updated task title",
                "description": "Updated description",
                "status": "in-progress",
                "priority": "medium",
                "due_date": "2026-02-20T10:00:00Z"
            }
        }


class TaskPatchStatus(BaseModel):
    status: str

    class Config:
        json_schema_extra = {
            "example": {
                "status": "completed"
            }
        }


class TaskRead(TaskBase):
    id: str
    user_id: str
    created_at: datetime
    updated_at: datetime
    completed_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class PaginationInfo(BaseModel):
    page: int
    limit: int
    total: int
    total_pages: int


class TaskListResponse(BaseModel):
    tasks: list[TaskRead]
    pagination: PaginationInfo