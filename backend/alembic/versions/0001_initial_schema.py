"""Initial SmartFix schema

Revision ID: 0001_initial_schema
Revises:
Create Date: 2026-12-04 00:00:00
"""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

revision: str = "0001_initial_schema"
down_revision: str | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "employees",
        sa.Column("employee_id", sa.String(length=20), primary_key=True),
        sa.Column("name", sa.String(length=100), nullable=False),
        sa.Column("email", sa.String(length=150), nullable=False, unique=True),
        sa.Column("department", sa.String(length=100), nullable=False),
        sa.Column("password_hash", sa.String(length=255), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_employees_email", "employees", ["email"], unique=True)

    op.create_table(
        "engineers",
        sa.Column("engineer_id", sa.String(length=20), primary_key=True),
        sa.Column("name", sa.String(length=100), nullable=False),
        sa.Column("email", sa.String(length=150), nullable=False, unique=True),
        sa.Column("specialization", sa.String(length=100), nullable=False),
        sa.Column("password_hash", sa.String(length=255), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_engineers_email", "engineers", ["email"], unique=True)

    op.create_table(
        "assets",
        sa.Column("asset_id", sa.String(length=30), primary_key=True),
        sa.Column("asset_type", sa.String(length=50), nullable=False),
        sa.Column(
            "employee_id",
            sa.String(length=20),
            sa.ForeignKey("employees.employee_id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )

    op.create_table(
        "service_requests",
        sa.Column("request_id", sa.String(length=20), primary_key=True),
        sa.Column(
            "employee_id",
            sa.String(length=20),
            sa.ForeignKey("employees.employee_id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column(
            "asset_id",
            sa.String(length=30),
            sa.ForeignKey("assets.asset_id", ondelete="RESTRICT"),
            nullable=False,
        ),
        sa.Column(
            "engineer_id",
            sa.String(length=20),
            sa.ForeignKey("engineers.engineer_id", ondelete="SET NULL"),
            nullable=True,
        ),
        sa.Column("title", sa.String(length=100), nullable=False),
        sa.Column("description", sa.Text(), nullable=False),
        sa.Column("priority", sa.String(length=20), nullable=False),
        sa.Column("status", sa.String(length=20), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("resolved_at", sa.DateTime(timezone=True), nullable=True),
    )
    op.create_index("idx_requests_employee_id", "service_requests", ["employee_id"])
    op.create_index("idx_requests_engineer_id", "service_requests", ["engineer_id"])
    op.create_index("idx_requests_status_priority", "service_requests", ["status", "priority"])
    op.create_index("idx_requests_created_at", "service_requests", ["created_at"])

    op.create_table(
        "comments",
        sa.Column("comment_id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column(
            "request_id",
            sa.String(length=20),
            sa.ForeignKey("service_requests.request_id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("author_id", sa.String(length=20), nullable=False),
        sa.Column("author_name", sa.String(length=100), nullable=False),
        sa.Column("author_role", sa.String(length=20), nullable=False),
        sa.Column("comment", sa.Text(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("idx_comments_request_id", "comments", ["request_id"])


def downgrade() -> None:
    op.drop_index("idx_comments_request_id", table_name="comments")
    op.drop_table("comments")
    op.drop_index("idx_requests_created_at", table_name="service_requests")
    op.drop_index("idx_requests_status_priority", table_name="service_requests")
    op.drop_index("idx_requests_engineer_id", table_name="service_requests")
    op.drop_index("idx_requests_employee_id", table_name="service_requests")
    op.drop_table("service_requests")
    op.drop_table("assets")
    op.drop_index("ix_engineers_email", table_name="engineers")
    op.drop_table("engineers")
    op.drop_index("ix_employees_email", table_name="employees")
    op.drop_table("employees")
