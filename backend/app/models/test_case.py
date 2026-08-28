import enum
import uuid

from sqlalchemy import String, Text, ForeignKey, Enum as SAEnum
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models.mixins import TimestampMixin


class TestCaseStatus(str, enum.Enum):
    NOT_RUN = "not_run"
    PASSED = "passed"
    FAILED = "failed"
    BLOCKED = "blocked"


class TestCasePriority(str, enum.Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class TestCase(Base, TimestampMixin):
    __tablename__ = "test_cases"

    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=lambda: str(uuid.uuid4())
    )
    project_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("projects.id", ondelete="CASCADE"), nullable=False
    )
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    description: Mapped[str] = mapped_column(Text, default="", nullable=False)
    preconditions: Mapped[str] = mapped_column(Text, default="", nullable=False)
    steps: Mapped[str] = mapped_column(Text, default="", nullable=False)
    expected_result: Mapped[str] = mapped_column(Text, default="", nullable=False)
    priority: Mapped[TestCasePriority] = mapped_column(
        SAEnum(
            TestCasePriority, name="test_case_priority",
            values_callable=lambda enum_cls: [e.value for e in enum_cls],
        ),
        default=TestCasePriority.MEDIUM,
        nullable=False,
    )
    status: Mapped[TestCaseStatus] = mapped_column(
        SAEnum(
            TestCaseStatus, name="test_case_status",
            values_callable=lambda enum_cls: [e.value for e in enum_cls],
        ),
        default=TestCaseStatus.NOT_RUN,
        nullable=False,
    )

    project: Mapped["Project"] = relationship()
