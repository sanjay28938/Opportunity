"""Phase 4 enhancement: Score-based dual roadmap patterns (pattern_1 vs pattern_2)

Revision ID: 010_v2_roadmap_pattern
Revises: 009_v2_roadmap
Create Date: 2026-10-30 23:25:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '010_v2_roadmap_pattern'
down_revision: Union[str, None] = '009_v2_roadmap'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    with op.batch_alter_table('plans', schema=None) as batch_op:
        batch_op.add_column(
            sa.Column('roadmap_pattern', sa.String(length=30), nullable=False, server_default='pattern_2')
        )


def downgrade() -> None:
    with op.batch_alter_table('plans', schema=None) as batch_op:
        batch_op.drop_column('roadmap_pattern')
