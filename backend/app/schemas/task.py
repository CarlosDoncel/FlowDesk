from datetime import datetime

from pydantic import BaseModel, Field

from app.models.task import TaskStatus, Priority


class TaskBase(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    description: str = ""
    priority: Priority = Priority.MEDIUM
    assignee_id: str | None = None
    due_date: datetime | None = None


class TaskCreate(TaskBase):
    project_id: str


class TaskUpdate(BaseModel):
    title: str | None = None
    description: str | None = None
    priority: Priority | None = None
    assignee_id: str | None = None
    due_date: datetime | None = None


class TaskStatusUpdate(BaseModel):
    status: TaskStatus


class TaskRead(TaskBase):
    id: str
    project_id: str
    status: TaskStatus

    class Config:
        from_attributes = True
