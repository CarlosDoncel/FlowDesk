from pydantic import BaseModel, Field

from app.models.test_case import TestCaseStatus, TestCasePriority


class TestCaseBase(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    description: str = ""
    preconditions: str = ""
    steps: str = ""
    expected_result: str = ""
    priority: TestCasePriority = TestCasePriority.MEDIUM


class TestCaseCreate(TestCaseBase):
    project_id: str


class TestCaseUpdate(BaseModel):
    title: str | None = None
    description: str | None = None
    preconditions: str | None = None
    steps: str | None = None
    expected_result: str | None = None
    priority: TestCasePriority | None = None


class TestCaseStatusUpdate(BaseModel):
    status: TestCaseStatus


class TestCaseRead(TestCaseBase):
    id: str
    project_id: str
    status: TestCaseStatus

    class Config:
        from_attributes = True
