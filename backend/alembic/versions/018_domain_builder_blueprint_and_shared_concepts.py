"""Add day_type to curriculum_days, tier, visual_needed, shared_from_concept_id to concepts

Revision ID: 018_domain_builder_blueprint_and_shared_concepts
Revises: 017_bca_mca_multi_semester_engine
Create Date: 2026-11-09 15:20:00.000000

"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '018_domain_builder_blueprint_and_shared_concepts'
down_revision: Union[str, None] = '017_bca_mca_multi_semester_engine'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    with op.batch_alter_table('curriculum_days', schema=None) as batch_op:
        batch_op.add_column(
            sa.Column('day_type', sa.String(length=30), server_default='learn', nullable=False)
        )

    with op.batch_alter_table('concepts', schema=None) as batch_op:
        batch_op.add_column(
            sa.Column('tier', sa.String(length=20), server_default='essential', nullable=False)
        )
        batch_op.add_column(
            sa.Column('visual_needed', sa.Boolean(), server_default='1', nullable=False)
        )
        batch_op.add_column(
            sa.Column('shared_from_concept_id', sa.String(length=100), nullable=True)
        )
        batch_op.create_foreign_key(
            'fk_concepts_shared_from_concept_id',
            'concepts',
            ['shared_from_concept_id'],
            ['id'],
            ondelete='SET NULL',
        )
        batch_op.create_index(
            batch_op.f('ix_concepts_shared_from_concept_id'),
            ['shared_from_concept_id'],
            unique=False,
        )


def downgrade() -> None:
    with op.batch_alter_table('concepts', schema=None) as batch_op:
        batch_op.drop_index(batch_op.f('ix_concepts_shared_from_concept_id'))
        batch_op.drop_constraint('fk_concepts_shared_from_concept_id', type_='foreignkey')
        batch_op.drop_column('shared_from_concept_id')
        batch_op.drop_column('visual_needed')
        batch_op.drop_column('tier')

    with op.batch_alter_table('curriculum_days', schema=None) as batch_op:
        batch_op.drop_column('day_type')
