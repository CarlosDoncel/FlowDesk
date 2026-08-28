from pydantic import BaseModel, Field

from app.models.bug import BugSeverity, BugPriority, BugStatus


class BugBase(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    description: str = ""
    severity: BugSeverity = BugSeverity.MEDIUM
    priority: BugPriority = BugPriority.P3
    environment: str = ""
    steps_to_reproduce: str = ""
    expected_behavior: str = ""
    actual_behavior: str = ""
    assignee_id: str | None = None


class BugCreate(BugBase):
    project_id: str


class BugUpdate(BaseModel):
    title: str | None = None
    description: str | None = None
    severity: BugSeverity | None = None
    priority: BugPriority | None = None
    environment: str | None = None
    steps_to_reproduce: str | None = None
    expected_behavior: str | None = None
    actual_behavior: str | None = None
    assignee_id: str | None = None


class BugStatusUpdate(BaseModel):
    status: BugStatus


class BugRead(BugBase):
    id: str
    project_id: str
    status: BugStatus
    reported_by: str

    class Config:
        from_attributes = True
