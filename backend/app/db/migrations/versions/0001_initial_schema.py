"""initial schema

Revision ID: 0001
Revises:
Create Date: 2026-08-19

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision = "0001"
down_revision = None
branch_labels = None
depends_on = None

ENUM_DEFS = [
    ("user_role", ("admin", "developer", "qa", "viewer")),
    ("project_status", ("active", "at_risk", "critical", "archived")),
    ("task_status", ("todo", "in_progress", "review", "done")),
    ("task_priority", ("low", "medium", "high", "critical")),
    ("bug_severity", ("low", "medium", "high", "critical")),
    ("bug_priority", ("P1", "P2", "P3", "P4")),
    ("bug_status", ("open", "in_progress", "fixed", "retest", "closed")),
]


def upgrade() -> None:
    # 1) Creamos los tipos ENUM de Postgres con SQL directo, una sola vez.
    for name, values in ENUM_DEFS:
        values_sql = ", ".join(f"'{v}'" for v in values)
        op.execute(f"CREATE TYPE {name} AS ENUM ({values_sql})")

    # 2) postgresql.ENUM con create_type=False: estas instancias solo tipan
    #    columnas, nunca vuelven a emitir CREATE TYPE (evita "ya existe").
    user_role = postgresql.ENUM(*dict(ENUM_DEFS)["user_role"], name="user_role", create_type=False)
    project_status = postgresql.ENUM(
        *dict(ENUM_DEFS)["project_status"], name="project_status", create_type=False
    )
    task_status = postgresql.ENUM(*dict(ENUM_DEFS)["task_status"], name="task_status", create_type=False)
    task_priority = postgresql.ENUM(
        *dict(ENUM_DEFS)["task_priority"], name="task_priority", create_type=False
    )
    bug_severity = postgresql.ENUM(
        *dict(ENUM_DEFS)["bug_severity"], name="bug_severity", create_type=False
    )
    bug_priority = postgresql.ENUM(*dict(ENUM_DEFS)["bug_priority"], name="bug_priority", create_type=False)
    bug_status = postgresql.ENUM(*dict(ENUM_DEFS)["bug_status"], name="bug_status", create_type=False)

    op.create_table(
        "users",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("email", sa.String(255), nullable=False, unique=True),
        sa.Column("password_hash", sa.String(255), nullable=False),
        sa.Column("name", sa.String(120), nullable=False),
        sa.Column("role", user_role, nullable=False, server_default="viewer"),
        sa.Column("avatar_url", sa.String(500), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )
    op.create_index("ix_users_email", "users", ["email"])

    op.create_table(
        "projects",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("name", sa.String(160), nullable=False),
        sa.Column("description", sa.Text, nullable=False, server_default=""),
        sa.Column("status", project_status, nullable=False, server_default="active"),
        sa.Column("progress", sa.Integer, nullable=False, server_default="0"),
        sa.Column("owner_id", sa.String(36), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )

    op.create_table(
        "project_members",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("project_id", sa.String(36), sa.ForeignKey("projects.id", ondelete="CASCADE"), nullable=False),
        sa.Column("user_id", sa.String(36), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("role_in_project", sa.String(50), nullable=False, server_default="member"),
        sa.UniqueConstraint("project_id", "user_id", name="uq_project_user"),
    )

    op.create_table(
        "tasks",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("project_id", sa.String(36), sa.ForeignKey("projects.id", ondelete="CASCADE"), nullable=False),
        sa.Column("title", sa.String(200), nullable=False),
        sa.Column("description", sa.Text, nullable=False, server_default=""),
        sa.Column("status", task_status, nullable=False, server_default="todo"),
        sa.Column("priority", task_priority, nullable=False, server_default="medium"),
        sa.Column("assignee_id", sa.String(36), sa.ForeignKey("users.id"), nullable=True),
        sa.Column("due_date", sa.DateTime(timezone=True), nullable=True),
        sa.Column("is_archived", sa.Boolean, nullable=False, server_default=sa.false()),
        sa.Column("related_bug_id", sa.String(36), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )

    op.create_table(
        "task_comments",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("task_id", sa.String(36), sa.ForeignKey("tasks.id", ondelete="CASCADE"), nullable=False),
        sa.Column("user_id", sa.String(36), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("content", sa.Text, nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )

    op.create_table(
        "bugs",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("project_id", sa.String(36), sa.ForeignKey("projects.id", ondelete="CASCADE"), nullable=False),
        sa.Column("title", sa.String(200), nullable=False),
        sa.Column("description", sa.Text, nullable=False, server_default=""),
        sa.Column("severity", bug_severity, nullable=False, server_default="medium"),
        sa.Column("priority", bug_priority, nullable=False, server_default="P3"),
        sa.Column("status", bug_status, nullable=False, server_default="open"),
        sa.Column("environment", sa.String(200), nullable=False, server_default=""),
        sa.Column("steps_to_reproduce", sa.Text, nullable=False, server_default=""),
        sa.Column("expected_behavior", sa.Text, nullable=False, server_default=""),
        sa.Column("actual_behavior", sa.Text, nullable=False, server_default=""),
        sa.Column("reported_by", sa.String(36), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("assignee_id", sa.String(36), sa.ForeignKey("users.id"), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )

    op.create_table(
        "bug_comments",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("bug_id", sa.String(36), sa.ForeignKey("bugs.id", ondelete="CASCADE"), nullable=False),
        sa.Column("user_id", sa.String(36), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("content", sa.Text, nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )

    op.create_table(
        "activity_logs",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("project_id", sa.String(36), sa.ForeignKey("projects.id", ondelete="CASCADE"), nullable=False),
        sa.Column("user_id", sa.String(36), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("action", sa.String(255), nullable=False),
        sa.Column("entity_type", sa.String(50), nullable=False),
        sa.Column("entity_id", sa.String(36), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )

    op.create_foreign_key(
        "fk_tasks_related_bug", "tasks", "bugs", ["related_bug_id"], ["id"]
    )


def downgrade() -> None:
    op.drop_table("activity_logs")
    op.drop_table("bug_comments")
    op.drop_table("bugs")
    op.drop_table("task_comments")
    op.drop_constraint("fk_tasks_related_bug", "tasks", type_="foreignkey")
    op.drop_table("tasks")
    op.drop_table("project_members")
    op.drop_table("projects")
    op.drop_table("users")

    for name, _values in ENUM_DEFS:
        op.execute(f"DROP TYPE IF EXISTS {name}")
