"""Add years_to_sets to colleges table

Revision ID: 016_add_college_years_to_sets
Revises: 015_learning_engine
Create Date: 2026-11-08 01:45:00.000000

"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '016_add_college_years_to_sets'
down_revision: Union[str, None] = '015_learning_engine'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    with op.batch_alter_table('colleges', schema=None) as batch_op:
        batch_op.add_column(
            sa.Column(
                'years_to_sets',
                sa.JSON(),
                nullable=False,
                server_default='{"1": 4, "2": 3, "3": 2, "4": 2, "final": 2, "default": 3}',
            )
        )


def downgrade() -> None:
    with op.batch_alter_table('colleges', schema=None) as batch_op:
        batch_op.drop_column('years_to_sets')
