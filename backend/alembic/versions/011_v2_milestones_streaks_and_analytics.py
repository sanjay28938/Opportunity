"""Phase 5: Checkpoint milestone exams, daily activity streaks, and analytics

Revision ID: 011_v2_milestones_streaks
Revises: 010_v2_roadmap_pattern
Create Date: 2026-11-03 00:30:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '011_v2_milestones_streaks'
down_revision: Union[str, None] = '010_v2_roadmap_pattern'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # 1. Create checkpoint_attempts table
    op.create_table(
        'checkpoint_attempts',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('user_id', sa.Integer(), nullable=False),
        sa.Column('plan_id', sa.Integer(), nullable=False),
        sa.Column('checkpoint_index', sa.Integer(), nullable=False),
        sa.Column('phase_name', sa.String(length=150), nullable=False),
        sa.Column('total_questions', sa.Integer(), server_default='10', nullable=False),
        sa.Column('score', sa.Integer(), server_default='0', nullable=False),
        sa.Column('percentage', sa.Float(), server_default='0.0', nullable=False),
        sa.Column('passed', sa.Boolean(), server_default='0', nullable=False),
        sa.Column('answers_json', sa.JSON(), server_default='{}', nullable=False),
        sa.Column('weak_concepts', sa.JSON(), server_default='[]', nullable=False),
        sa.Column('completed_at', sa.DateTime(timezone=True), server_default=sa.text('(CURRENT_TIMESTAMP)'), nullable=False),
        sa.ForeignKeyConstraint(['plan_id'], ['plans.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
    )
    op.create_index(op.f('ix_checkpoint_attempts_id'), 'checkpoint_attempts', ['id'], unique=False)
    op.create_index(op.f('ix_checkpoint_attempts_user_id'), 'checkpoint_attempts', ['user_id'], unique=False)
    op.create_index(op.f('ix_checkpoint_attempts_plan_id'), 'checkpoint_attempts', ['plan_id'], unique=False)
    op.create_index(op.f('ix_checkpoint_attempts_checkpoint_index'), 'checkpoint_attempts', ['checkpoint_index'], unique=False)

    # 2. Create daily_activities table
    op.create_table(
        'daily_activities',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('user_id', sa.Integer(), nullable=False),
        sa.Column('plan_step_id', sa.Integer(), nullable=False),
        sa.Column('activity_type', sa.String(length=30), nullable=False),
        sa.Column('submission_content', sa.Text(), nullable=False),
        sa.Column('activity_date', sa.Date(), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('(CURRENT_TIMESTAMP)'), nullable=False),
        sa.ForeignKeyConstraint(['plan_step_id'], ['plan_steps.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
    )
    op.create_index(op.f('ix_daily_activities_id'), 'daily_activities', ['id'], unique=False)
    op.create_index(op.f('ix_daily_activities_user_id'), 'daily_activities', ['user_id'], unique=False)
    op.create_index(op.f('ix_daily_activities_plan_step_id'), 'daily_activities', ['plan_step_id'], unique=False)
    op.create_index(op.f('ix_daily_activities_activity_date'), 'daily_activities', ['activity_date'], unique=False)


def downgrade() -> None:
    op.drop_index(op.f('ix_daily_activities_activity_date'), table_name='daily_activities')
    op.drop_index(op.f('ix_daily_activities_plan_step_id'), table_name='daily_activities')
    op.drop_index(op.f('ix_daily_activities_user_id'), table_name='daily_activities')
    op.drop_index(op.f('ix_daily_activities_id'), table_name='daily_activities')
    op.drop_table('daily_activities')

    op.drop_index(op.f('ix_checkpoint_attempts_checkpoint_index'), table_name='checkpoint_attempts')
    op.drop_index(op.f('ix_checkpoint_attempts_plan_id'), table_name='checkpoint_attempts')
    op.drop_index(op.f('ix_checkpoint_attempts_user_id'), table_name='checkpoint_attempts')
    op.drop_index(op.f('ix_checkpoint_attempts_id'), table_name='checkpoint_attempts')
    op.drop_table('checkpoint_attempts')
