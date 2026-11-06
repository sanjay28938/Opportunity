"""Create practice_attempts table

Revision ID: 005_create_practice_attempts
Revises: 004_add_source_to_plans
Create Date: 2026-10-28 23:55:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = "005_create_practice_attempts"
down_revision: Union[str, None] = "004_add_source_to_plans"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "practice_attempts",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column("plan_step_id", sa.Integer(), nullable=False),
        sa.Column("problem_index", sa.Integer(), nullable=False),
        sa.Column("attempt_text", sa.Text(), nullable=False),
        sa.Column("hint_level_used", sa.Integer(), nullable=False),
        sa.Column("hint_text", sa.Text(), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("CURRENT_TIMESTAMP"),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["plan_step_id"], ["plan_steps.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_practice_attempts_id"), "practice_attempts", ["id"], unique=False)
    op.create_index(op.f("ix_practice_attempts_user_id"), "practice_attempts", ["user_id"], unique=False)
    op.create_index(op.f("ix_practice_attempts_plan_step_id"), "practice_attempts", ["plan_step_id"], unique=False)


def downgrade() -> None:
    op.drop_index(op.f("ix_practice_attempts_plan_step_id"), table_name="practice_attempts")
    op.drop_index(op.f("ix_practice_attempts_user_id"), table_name="practice_attempts")
    op.drop_index(op.f("ix_practice_attempts_id"), table_name="practice_attempts")
    op.drop_table("practice_attempts")
