"""Phase 2: Adaptive Teaching, Understanding Evidence, Misconceptions, and Spaced Review tables

Revision ID: 023_adaptive_teaching_and_understanding
Revises: 022_add_profile_degree_duration_and_semester
Create Date: 2026-11-16 14:25:00.000000

"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '023_adaptive_teaching_and_understanding'
down_revision: Union[str, None] = '022_add_profile_degree_duration_and_semester'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # 1. Concept Understanding Records
    op.create_table(
        'concept_understanding_records',
        sa.Column('id', sa.Integer(), primary_key=True, autoincrement=True, nullable=False),
        sa.Column('user_id', sa.Integer(), sa.ForeignKey('users.id', ondelete='CASCADE'), nullable=False),
        sa.Column('concept_id', sa.String(length=100), sa.ForeignKey('concepts.id', ondelete='CASCADE'), nullable=False),
        sa.Column('transfer_score', sa.Float(), nullable=True),
        sa.Column('debug_score', sa.Float(), nullable=True),
        sa.Column('prediction_score', sa.Float(), nullable=True),
        sa.Column('retention_score', sa.Float(), nullable=True),
        sa.Column('cui', sa.Float(), nullable=True),
        sa.Column('mastery_status', sa.String(length=30), server_default='NOT_STARTED', nullable=False),
        sa.Column('active_pedagogy_tier', sa.String(length=20), server_default='intermediate', nullable=False),
        sa.Column('last_evaluated_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.UniqueConstraint('user_id', 'concept_id', name='uq_user_concept_understanding'),
    )
    op.create_index('ix_concept_understanding_records_id', 'concept_understanding_records', ['id'])
    op.create_index('ix_concept_understanding_records_user_id', 'concept_understanding_records', ['user_id'])
    op.create_index('ix_concept_understanding_records_concept_id', 'concept_understanding_records', ['concept_id'])
    op.create_index('ix_concept_understanding_records_cui', 'concept_understanding_records', ['cui'])

    # 2. Understanding Attempt History (full historical logs)
    op.create_table(
        'understanding_attempt_history',
        sa.Column('id', sa.Integer(), primary_key=True, autoincrement=True, nullable=False),
        sa.Column('user_id', sa.Integer(), sa.ForeignKey('users.id', ondelete='CASCADE'), nullable=False),
        sa.Column('concept_id', sa.String(length=100), sa.ForeignKey('concepts.id', ondelete='CASCADE'), nullable=False),
        sa.Column('attempt_type', sa.String(length=30), nullable=False),
        sa.Column('score', sa.Float(), nullable=False),
        sa.Column('passed', sa.Boolean(), nullable=False),
        sa.Column('submission_payload', sa.JSON(), nullable=False),
        sa.Column('feedback_details', sa.JSON(), nullable=False),
        sa.Column('attempted_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )
    op.create_index('ix_understanding_attempt_history_id', 'understanding_attempt_history', ['id'])
    op.create_index('ix_understanding_attempt_history_user_id', 'understanding_attempt_history', ['user_id'])
    op.create_index('ix_understanding_attempt_history_concept_id', 'understanding_attempt_history', ['concept_id'])
    op.create_index('ix_understanding_attempt_history_attempt_type', 'understanding_attempt_history', ['attempt_type'])
    op.create_index('ix_understanding_attempt_history_attempted_at', 'understanding_attempt_history', ['attempted_at'])

    # 3. Student Misconceptions Log
    op.create_table(
        'student_misconceptions',
        sa.Column('id', sa.Integer(), primary_key=True, autoincrement=True, nullable=False),
        sa.Column('user_id', sa.Integer(), sa.ForeignKey('users.id', ondelete='CASCADE'), nullable=False),
        sa.Column('concept_id', sa.String(length=100), sa.ForeignKey('concepts.id', ondelete='CASCADE'), nullable=False),
        sa.Column('misconception_code', sa.String(length=60), nullable=False),
        sa.Column('certainty', sa.String(length=20), server_default='probable', nullable=False),
        sa.Column('code_snippet', sa.Text(), nullable=True),
        sa.Column('was_resolved', sa.Boolean(), server_default='0', nullable=False),
        sa.Column('resolution_attempts', sa.Integer(), server_default='1', nullable=False),
        sa.Column('detected_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column('resolved_at', sa.DateTime(timezone=True), nullable=True),
    )
    op.create_index('ix_student_misconceptions_id', 'student_misconceptions', ['id'])
    op.create_index('ix_student_misconceptions_user_id', 'student_misconceptions', ['user_id'])
    op.create_index('ix_student_misconceptions_concept_id', 'student_misconceptions', ['concept_id'])
    op.create_index('ix_student_misconceptions_misconception_code', 'student_misconceptions', ['misconception_code'])

    # 4. Spaced Review Items
    op.create_table(
        'spaced_review_items',
        sa.Column('id', sa.Integer(), primary_key=True, autoincrement=True, nullable=False),
        sa.Column('user_id', sa.Integer(), sa.ForeignKey('users.id', ondelete='CASCADE'), nullable=False),
        sa.Column('concept_id', sa.String(length=100), sa.ForeignKey('concepts.id', ondelete='CASCADE'), nullable=False),
        sa.Column('due_date', sa.DateTime(timezone=True), nullable=False),
        sa.Column('interval_days', sa.Integer(), server_default='3', nullable=False),
        sa.Column('repetition_number', sa.Integer(), server_default='1', nullable=False),
        sa.Column('status', sa.String(length=20), server_default='PENDING', nullable=False),
        sa.Column('last_score', sa.Float(), nullable=True),
        sa.Column('completed_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.UniqueConstraint('user_id', 'concept_id', 'repetition_number', name='uq_user_concept_repetition'),
    )
    op.create_index('ix_spaced_review_items_id', 'spaced_review_items', ['id'])
    op.create_index('ix_spaced_review_items_user_id', 'spaced_review_items', ['user_id'])
    op.create_index('ix_spaced_review_items_concept_id', 'spaced_review_items', ['concept_id'])
    op.create_index('ix_spaced_review_items_due_date', 'spaced_review_items', ['due_date'])
    op.create_index('ix_spaced_review_items_status', 'spaced_review_items', ['status'])

    # 5. Student Understanding Feedback
    op.create_table(
        'student_understanding_feedback',
        sa.Column('id', sa.Integer(), primary_key=True, autoincrement=True, nullable=False),
        sa.Column('user_id', sa.Integer(), sa.ForeignKey('users.id', ondelete='CASCADE'), nullable=False),
        sa.Column('concept_id', sa.String(length=100), sa.ForeignKey('concepts.id', ondelete='CASCADE'), nullable=False),
        sa.Column('clarity_rating', sa.Integer(), nullable=False),
        sa.Column('feedback_choice', sa.String(length=40), nullable=False),
        sa.Column('preferred_tier', sa.String(length=20), server_default='intermediate', nullable=False),
        sa.Column('open_comment', sa.Text(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )
    op.create_index('ix_student_understanding_feedback_id', 'student_understanding_feedback', ['id'])
    op.create_index('ix_student_understanding_feedback_user_id', 'student_understanding_feedback', ['user_id'])
    op.create_index('ix_student_understanding_feedback_concept_id', 'student_understanding_feedback', ['concept_id'])


def downgrade() -> None:
    op.drop_table('student_understanding_feedback')
    op.drop_table('spaced_review_items')
    op.drop_table('student_misconceptions')
    op.drop_table('understanding_attempt_history')
    op.drop_table('concept_understanding_records')
