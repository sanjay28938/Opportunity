"""Phase 4: Duration-based roadmaps and 20-day checkpoints

Revision ID: 009_v2_roadmap
Revises: 008_v2_questions
Create Date: 2026-10-30 02:10:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '009_v2_roadmap'
down_revision: Union[str, None] = '008_v2_questions'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # 1. Add duration_months, starting_level, and checkpoint_schedule to plans table
    with op.batch_alter_table('plans', schema=None) as batch_op:
        batch_op.add_column(
            sa.Column('duration_months', sa.Integer(), nullable=False, server_default='3')
        )
        batch_op.add_column(
            sa.Column('starting_level', sa.String(length=30), nullable=False, server_default='beginner')
        )
        batch_op.add_column(
            sa.Column('checkpoint_schedule', sa.JSON(), nullable=False, server_default='[]')
        )

    # 2. Add checkpoint_index to plan_steps table
    with op.batch_alter_table('plan_steps', schema=None) as batch_op:
        batch_op.add_column(
            sa.Column('checkpoint_index', sa.Integer(), nullable=True)
        )


def downgrade() -> None:
    with op.batch_alter_table('plan_steps', schema=None) as batch_op:
        batch_op.drop_column('checkpoint_index')

    with op.batch_alter_table('plans', schema=None) as batch_op:
        batch_op.drop_column('checkpoint_schedule')
        batch_op.drop_column('starting_level')
        batch_op.drop_column('duration_months')
