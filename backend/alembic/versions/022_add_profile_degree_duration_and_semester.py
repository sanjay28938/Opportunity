"""Add degree_duration_years and current_semester to profiles table

Revision ID: 022_add_profile_degree_duration_and_semester
Revises: 021_idea_board
Create Date: 2026-11-16 13:35:00.000000

"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '022_add_profile_degree_duration_and_semester'
down_revision: Union[str, None] = '021_idea_board'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    with op.batch_alter_table('profiles', schema=None) as batch_op:
        batch_op.add_column(sa.Column('degree_duration_years', sa.Integer(), nullable=True))
        batch_op.add_column(sa.Column('current_semester', sa.Integer(), nullable=True))


def downgrade() -> None:
    with op.batch_alter_table('profiles', schema=None) as batch_op:
        batch_op.drop_column('current_semester')
        batch_op.drop_column('degree_duration_years')
