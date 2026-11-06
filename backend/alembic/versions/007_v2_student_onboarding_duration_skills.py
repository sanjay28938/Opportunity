"""OpportunityAI v2 Student Onboarding: duration, self-rated skills, and completion status

Revision ID: 007_v2_onboarding
Revises: 006_v2_foundation
Create Date: 2026-10-29 02:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = "007_v2_onboarding"
down_revision: Union[str, None] = "006_v2_foundation"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # 1. Add duration_months, onboarding_completed, and self_rated_skills to profiles
    with op.batch_alter_table("profiles") as batch_op:
        batch_op.add_column(
            sa.Column("duration_months", sa.Integer(), server_default="3", nullable=False)
        )
        batch_op.add_column(
            sa.Column("onboarding_completed", sa.Boolean(), server_default=sa.text("0"), nullable=False)
        )
        batch_op.add_column(
            sa.Column("self_rated_skills", sa.JSON(), server_default=sa.text("'[]'"), nullable=False)
        )

    # 2. Mark any pre-existing profiles as onboarding_completed=1 so legacy records/tests stay valid
    connection = op.get_bind()
    connection.execute(
        sa.text(
            "UPDATE profiles SET onboarding_completed = 1 WHERE onboarding_completed = 0"
        )
    )


def downgrade() -> None:
    with op.batch_alter_table("profiles") as batch_op:
        batch_op.drop_column("self_rated_skills")
        batch_op.drop_column("onboarding_completed")
        batch_op.drop_column("duration_months")
