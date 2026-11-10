"""Add domain_milestone_exams table and milestone approval columns to cohort_checkpoints

Revision ID: 020_milestone_exams_and_approvals
Revises: 019_domain_version_tag
Create Date: 2026-11-10 13:40:00.000000

"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '020_milestone_exams_and_approvals'
down_revision: Union[str, None] = '019_domain_version_tag'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # 1. Create domain_milestone_exams
    op.create_table(
        'domain_milestone_exams',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('domain_id', sa.Integer(), nullable=False),
        sa.Column('checkpoint_index', sa.Integer(), nullable=False),
        sa.Column('title', sa.String(length=200), nullable=False),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('time_limit_minutes', sa.Integer(), server_default='30', nullable=False),
        sa.Column('passing_percentage', sa.Float(), server_default='60.0', nullable=False),
        sa.Column('questions', sa.JSON(), server_default='[]', nullable=False),
        sa.Column('is_active', sa.Boolean(), server_default='1', nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.ForeignKeyConstraint(['domain_id'], ['domains.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('domain_id', 'checkpoint_index', name='uq_domain_milestone_exam'),
    )
    op.create_index(op.f('ix_domain_milestone_exams_domain_id'), 'domain_milestone_exams', ['domain_id'], unique=False)
    op.create_index(op.f('ix_domain_milestone_exams_checkpoint_index'), 'domain_milestone_exams', ['checkpoint_index'], unique=False)
    op.create_index(op.f('ix_domain_milestone_exams_id'), 'domain_milestone_exams', ['id'], unique=False)

    # 2. Add approval columns to cohort_checkpoints
    with op.batch_alter_table('cohort_checkpoints', schema=None) as batch_op:
        batch_op.add_column(
            sa.Column('approval_status', sa.String(length=30), server_default='not_requested', nullable=False)
        )
        batch_op.add_column(
            sa.Column('requested_at', sa.DateTime(timezone=True), nullable=True)
        )
        batch_op.add_column(
            sa.Column('request_note', sa.Text(), nullable=True)
        )
        batch_op.add_column(
            sa.Column('head_admin_approval_note', sa.Text(), nullable=True)
        )
        batch_op.add_column(
            sa.Column('approved_at', sa.DateTime(timezone=True), nullable=True)
        )
        batch_op.add_column(
            sa.Column('window_duration_hours', sa.Integer(), server_default='4', nullable=False)
        )
        batch_op.create_index(batch_op.f('ix_cohort_checkpoints_approval_status'), ['approval_status'], unique=False)


def downgrade() -> None:
    with op.batch_alter_table('cohort_checkpoints', schema=None) as batch_op:
        batch_op.drop_index(batch_op.f('ix_cohort_checkpoints_approval_status'))
        batch_op.drop_column('window_duration_hours')
        batch_op.drop_column('approved_at')
        batch_op.drop_column('head_admin_approval_note')
        batch_op.drop_column('request_note')
        batch_op.drop_column('requested_at')
        batch_op.drop_column('approval_status')

    op.drop_index(op.f('ix_domain_milestone_exams_id'), table_name='domain_milestone_exams')
    op.drop_index(op.f('ix_domain_milestone_exams_checkpoint_index'), table_name='domain_milestone_exams')
    op.drop_index(op.f('ix_domain_milestone_exams_domain_id'), table_name='domain_milestone_exams')
    op.drop_table('domain_milestone_exams')
