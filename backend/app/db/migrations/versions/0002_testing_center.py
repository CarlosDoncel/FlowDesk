"""add testing center tables

Revision ID: 0002
Revises: 0001
Create Date: 2026-08-22

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision = "0002"
down_revision = "0001"
branch_labels = None
depends_on = None

ENUM_DEFS = [
    ("test_case_priority", ("low", "medium", "high", "critical")),
    ("test_case_status", ("not_run", "passed", "failed", "blocked")),
]


def upgrade() -> None:
    for name, values in ENUM_DEFS:
        values_sql = ", ".join(f"'{v}'" for v in values)
        op.execute(f"CREATE TYPE {name} AS ENUM ({values_sql})")

    test_case_priority = postgresql.ENUM(
        *dict(ENUM_DEFS)["test_case_priority"], name="test_case_priority", create_type=False
    )
    test_case_status = postgresql.ENUM(
        *dict(ENUM_DEFS)["test_case_status"], name="test_case_status", create_type=False
    )

    op.create_table(
        "test_cases",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("project_id", sa.String(36), sa.ForeignKey("projects.id", ondelete="CASCADE"), nullable=False),
        sa.Column("title", sa.String(200), nullable=False),
        sa.Column("description", sa.Text, nullable=False, server_default=""),
        sa.Column("preconditions", sa.Text, nullable=False, server_default=""),
        sa.Column("steps", sa.Text, nullable=False, server_default=""),
        sa.Column("expected_result", sa.Text, nullable=False, server_default=""),
        sa.Column("priority", test_case_priority, nullable=False, server_default="medium"),
        sa.Column("status", test_case_status, nullable=False, server_default="not_run"),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )

    op.create_table(
        "test_runs",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("project_id", sa.String(36), sa.ForeignKey("projects.id", ondelete="CASCADE"), nullable=False),
        sa.Column("suite_name", sa.String(100), nullable=False),
        sa.Column("total_tests", sa.Integer, nullable=False),
        sa.Column("passed", sa.Integer, nullable=False),
        sa.Column("failed", sa.Integer, nullable=False),
        sa.Column("executed_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("triggered_by", sa.String(36), sa.ForeignKey("users.id"), nullable=True),
    )


def downgrade() -> None:
    op.drop_table("test_runs")
    op.drop_table("test_cases")
    for name, _values in ENUM_DEFS:
        op.execute(f"DROP TYPE IF EXISTS {name}")
