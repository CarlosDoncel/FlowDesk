from datetime import datetime

from pydantic import BaseModel, Field


class TestRunCreate(BaseModel):
    project_id: str
    suite_name: str = Field(min_length=1, max_length=100)
    total_tests: int = Field(ge=0)
    passed: int = Field(ge=0)
    failed: int = Field(ge=0)


class TestRunRead(BaseModel):
    id: str
    project_id: str
    suite_name: str
    total_tests: int
    passed: int
    failed: int
    executed_at: datetime
    triggered_by: str | None = None

    class Config:
        from_attributes = True
