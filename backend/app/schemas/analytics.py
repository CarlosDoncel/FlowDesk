from pydantic import BaseModel


class DayCount(BaseModel):
    date: str  # YYYY-MM-DD
    count: int


class ProjectAnalytics(BaseModel):
    tasks_completed_last_7_days: list[DayCount]
    tasks_by_status: dict[str, int]
    bugs_by_severity: dict[str, int]
    open_bugs_count: int
    test_pass_rate: float | None  # None si no hay test cases todavía
    total_test_cases: int
