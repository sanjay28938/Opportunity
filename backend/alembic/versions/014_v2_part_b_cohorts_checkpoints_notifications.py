"""Part B: Create cohort_requests, cohort_checkpoints, and notifications tables

Revision ID: 014_v2_part_b_cohorts
Revises: 013_v2_part_a_audit_log
Create Date: 2026-11-04 23:25:00.000000

"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '014_v2_part_b_cohorts'
down_revision: Union[str, None] = '013_v2_part_a_audit_log'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # 1. Create cohort_requests table
    op.create_table(
        'cohort_requests',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('college_id', sa.Integer(), nullable=False),
        sa.Column('domain_id', sa.Integer(), nullable=False),
        sa.Column('duration_months', sa.Integer(), server_default='3', nullable=False),
        sa.Column('student_count', sa.Integer(), server_default='0', nullable=False),
        sa.Column('starting_level_distribution', sa.JSON(), server_default='{}', nullable=False),
        sa.Column('proposed_start_date', sa.DateTime(timezone=True), nullable=False),
        sa.Column('approved_start_date', sa.DateTime(timezone=True), nullable=True),
        sa.Column('note', sa.Text(), nullable=True),
        sa.Column('status', sa.String(length=30), server_default='requested', nullable=False),
        sa.Column('head_admin_note', sa.Text(), nullable=True),
        sa.Column('created_by_user_id', sa.Integer(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.ForeignKeyConstraint(['college_id'], ['colleges.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['domain_id'], ['domains.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['created_by_user_id'], ['users.id'], ondelete='SET NULL'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_cohort_requests_id'), 'cohort_requests', ['id'], unique=False)
    op.create_index(op.f('ix_cohort_requests_college_id'), 'cohort_requests', ['college_id'], unique=False)
    op.create_index(op.f('ix_cohort_requests_domain_id'), 'cohort_requests', ['domain_id'], unique=False)
    op.create_index(op.f('ix_cohort_requests_status'), 'cohort_requests', ['status'], unique=False)

    # 2. Create cohort_checkpoints table
    op.create_table(
        'cohort_checkpoints',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('cohort_request_id', sa.Integer(), nullable=False),
        sa.Column('college_id', sa.Integer(), nullable=False),
        sa.Column('checkpoint_index', sa.Integer(), nullable=False),
        sa.Column('day_number', sa.Integer(), nullable=False),
        sa.Column('scheduled_date', sa.DateTime(timezone=True), nullable=False),
        sa.Column('status', sa.String(length=20), server_default='scheduled', nullable=False),
        sa.Column('mode', sa.String(length=20), server_default='open_window', nullable=False),
        sa.Column('supervised_session_code', sa.String(length=30), nullable=True),
        sa.Column('supervised_code_generated_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('reschedule_reason', sa.Text(), nullable=True),
        sa.Column('opened_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('closed_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.ForeignKeyConstraint(['cohort_request_id'], ['cohort_requests.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['college_id'], ['colleges.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_cohort_checkpoints_id'), 'cohort_checkpoints', ['id'], unique=False)
    op.create_index(op.f('ix_cohort_checkpoints_cohort_request_id'), 'cohort_checkpoints', ['cohort_request_id'], unique=False)
    op.create_index(op.f('ix_cohort_checkpoints_college_id'), 'cohort_checkpoints', ['college_id'], unique=False)
    op.create_index(op.f('ix_cohort_checkpoints_scheduled_date'), 'cohort_checkpoints', ['scheduled_date'], unique=False)
    op.create_index(op.f('ix_cohort_checkpoints_status'), 'cohort_checkpoints', ['status'], unique=False)
    op.create_index(op.f('ix_cohort_checkpoints_supervised_session_code'), 'cohort_checkpoints', ['supervised_session_code'], unique=False)

    # 3. Create notifications table
    op.create_table(
        'notifications',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('user_id', sa.Integer(), nullable=False),
        sa.Column('college_id', sa.Integer(), nullable=True),
        sa.Column('title', sa.String(length=200), nullable=False),
        sa.Column('message', sa.Text(), nullable=False),
        sa.Column('type', sa.String(length=50), nullable=False),
        sa.Column('link', sa.String(length=300), nullable=True),
        sa.Column('is_read', sa.Boolean(), server_default='0', nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['college_id'], ['colleges.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_notifications_id'), 'notifications', ['id'], unique=False)
    op.create_index(op.f('ix_notifications_user_id'), 'notifications', ['user_id'], unique=False)
    op.create_index(op.f('ix_notifications_college_id'), 'notifications', ['college_id'], unique=False)
    op.create_index(op.f('ix_notifications_type'), 'notifications', ['type'], unique=False)
    op.create_index(op.f('ix_notifications_is_read'), 'notifications', ['is_read'], unique=False)
    op.create_index(op.f('ix_notifications_created_at'), 'notifications', ['created_at'], unique=False)


def downgrade() -> None:
    op.drop_table('notifications')
    op.drop_table('cohort_checkpoints')
    op.drop_table('cohort_requests')
