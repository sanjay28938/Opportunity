"""Add version_tag to domains table

Revision ID: 019_domain_version_tag
Revises: 018_domain_builder_blueprint_and_shared_concepts
Create Date: 2026-11-10 01:40:00.000000

"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '019_domain_version_tag'
down_revision: Union[str, None] = '018_domain_builder_blueprint_and_shared_concepts'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    with op.batch_alter_table('domains', schema=None) as batch_op:
        batch_op.add_column(
            sa.Column('version_tag', sa.String(length=20), nullable=True)
        )


def downgrade() -> None:
    with op.batch_alter_table('domains', schema=None) as batch_op:
        batch_op.drop_column('version_tag')
