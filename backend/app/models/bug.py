import enum
import uuid

from sqlalchemy import String, Text, ForeignKey, Enum as SAEnum
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models.mixins import TimestampMixin


class BugSeverity(str, enum.Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class BugPriority(str, enum.Enum):
    P1 = "P1"
    P2 = "P2"
    P3 = "P3"
    P4 = "P4"


class BugStatus(str, enum.Enum):
    OPEN = "open"
    IN_PROGRESS = "in_progress"
    FIXED = "fixed"
    RETEST = "retest"
    CLOSED = "closed"


class Bug(Base, TimestampMixin):
    __tablename__ = "bugs"

    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=lambda: str(uuid.uuid4())
    )
    project_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("projects.id", ondelete="CASCADE"), nullable=False
    )
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    description: Mapped[str] = mapped_column(Text, default="", nullable=False)
    severity: Mapped[BugSeverity] = mapped_column(
        SAEnum(
            BugSeverity, name="bug_severity",
            values_callable=lambda enum_cls: [e.value for e in enum_cls],
        ),
        default=BugSeverity.MEDIUM,
        nullable=False,
    )
    priority: Mapped[BugPriority] = mapped_column(
        SAEnum(
            BugPriority, name="bug_priority",
            values_callable=lambda enum_cls: [e.value for e in enum_cls],
        ),
        default=BugPriority.P3,
        nullable=False,
    )
    status: Mapped[BugStatus] = mapped_column(
        SAEnum(
            BugStatus, name="bug_status",
            values_callable=lambda enum_cls: [e.value for e in enum_cls],
        ),
        default=BugStatus.OPEN,
        nullable=False,
    )
    environment: Mapped[str] = mapped_column(String(200), default="", nullable=False)
    steps_to_reproduce: Mapped[str] = mapped_column(Text, default="", nullable=False)
    expected_behavior: Mapped[str] = mapped_column(Text, default="", nullable=False)
    actual_behavior: Mapped[str] = mapped_column(Text, default="", nullable=False)
    reported_by: Mapped[str] = mapped_column(String(36), ForeignKey("users.id"), nullable=False)
    assignee_id: Mapped[str | None] = mapped_column(
        String(36), ForeignKey("users.id"), nullable=True
    )

    project: Mapped["Project"] = relationship(back_populates="bugs")
    comments: Mapped[list["BugComment"]] = relationship(
        back_populates="bug", cascade="all, delete-orphan"
    )


class BugComment(Base, TimestampMixin):
    __tablename__ = "bug_comments"

    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=lambda: str(uuid.uuid4())
    )
    bug_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("bugs.id", ondelete="CASCADE"), nullable=False
    )
    user_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id"), nullable=False)
    content: Mapped[str] = mapped_column(Text, nullable=False)

    bug: Mapped["Bug"] = relationship(back_populates="comments")
