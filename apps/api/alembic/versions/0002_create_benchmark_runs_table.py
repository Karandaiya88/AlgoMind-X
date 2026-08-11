"""create benchmark_runs table

Revision ID: 0002
Revises: 0001
Create Date: 2026-08-03

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision = "0002"
down_revision = "0001"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "benchmark_runs",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("user_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("input_size", sa.Integer(), nullable=False),
        sa.Column("algorithm_ids", sa.JSON(), nullable=False),
        sa.Column("results", sa.JSON(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_benchmark_runs_user_id", "benchmark_runs", ["user_id"])


def downgrade() -> None:
    op.drop_index("ix_benchmark_runs_user_id", table_name="benchmark_runs")
    op.drop_table("benchmark_runs")
