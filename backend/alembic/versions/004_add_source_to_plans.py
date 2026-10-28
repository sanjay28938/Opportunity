"""Add source column to plans table

Revision ID: 004_add_source_to_plans
Revises: 003_create_plans_and_steps
Create Date: 2026-10-27 23:50:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = "004_add_source_to_plans"
down_revision: Union[str, None] = "003_create_plans_and_steps"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "plans",
        sa.Column("source", sa.String(length=20), server_default="ai", nullable=False),
    )


def downgrade() -> None:
    op.drop_column("plans", "source")
