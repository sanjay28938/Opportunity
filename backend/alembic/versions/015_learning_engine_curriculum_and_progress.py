"""Create curriculum and student progress tables

Revision ID: 015_learning_engine
Revises: 014_v2_part_b_cohorts
Create Date: 2026-11-06 12:30:00.000000

"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '015_learning_engine'
down_revision: Union[str, None] = '014_v2_part_b_cohorts'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # 1. curriculum_weeks
    op.create_table(
        'curriculum_weeks',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('domain_id', sa.Integer(), nullable=False),
        sa.Column('week_number', sa.Integer(), nullable=False),
        sa.Column('title', sa.String(length=200), nullable=False),
        sa.Column('goal', sa.Text(), nullable=False),
        sa.Column('status', sa.String(length=20), server_default='draft', nullable=False),
        sa.Column('version', sa.Integer(), server_default='1', nullable=False),
        sa.Column('reviewer_note', sa.Text(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.ForeignKeyConstraint(['domain_id'], ['domains.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('domain_id', 'week_number', 'version', name='uq_curriculum_week_domain_num_ver'),
    )
    op.create_index(op.f('ix_curriculum_weeks_domain_id'), 'curriculum_weeks', ['domain_id'], unique=False)
    op.create_index(op.f('ix_curriculum_weeks_id'), 'curriculum_weeks', ['id'], unique=False)
    op.create_index(op.f('ix_curriculum_weeks_week_number'), 'curriculum_weeks', ['week_number'], unique=False)

    # 2. curriculum_days
    op.create_table(
        'curriculum_days',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('week_id', sa.Integer(), nullable=False),
        sa.Column('day_number', sa.Integer(), nullable=False),
        sa.Column('title', sa.String(length=200), nullable=False),
        sa.Column('goal', sa.Text(), nullable=False),
        sa.Column('estimated_minutes', sa.Integer(), nullable=False, server_default='150'),
        sa.Column('prepare_items', sa.JSON(), server_default='[]', nullable=False),
        sa.Column('recap_questions', sa.JSON(), server_default='[]', nullable=False),
        sa.Column('status', sa.String(length=20), server_default='draft', nullable=False),
        sa.Column('version', sa.Integer(), server_default='1', nullable=False),
        sa.Column('reviewer_note', sa.Text(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.ForeignKeyConstraint(['week_id'], ['curriculum_weeks.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('week_id', 'day_number', name='uq_curriculum_day_week_num'),
    )
    op.create_index(op.f('ix_curriculum_days_id'), 'curriculum_days', ['id'], unique=False)
    op.create_index(op.f('ix_curriculum_days_week_id'), 'curriculum_days', ['week_id'], unique=False)

    # 3. concepts
    op.create_table(
        'concepts',
        sa.Column('id', sa.String(length=100), nullable=False),
        sa.Column('day_id', sa.Integer(), nullable=False),
        sa.Column('order_index', sa.Integer(), server_default='0', nullable=False),
        sa.Column('title', sa.String(length=200), nullable=False),
        sa.Column('estimated_minutes', sa.Integer(), server_default='8', nullable=False),
        sa.Column('is_core', sa.Boolean(), server_default='1', nullable=False),
        sa.Column('difficulty', sa.String(length=20), server_default='basic', nullable=False),
        sa.Column('prerequisites', sa.JSON(), server_default='[]', nullable=False),
        sa.Column('visual_waived', sa.Boolean(), server_default='0', nullable=False),
        sa.Column('visual_waived_reason', sa.Text(), nullable=True),
        sa.Column('content_blocks', sa.JSON(), server_default='[]', nullable=False),
        sa.Column('status', sa.String(length=20), server_default='draft', nullable=False),
        sa.Column('version', sa.Integer(), server_default='1', nullable=False),
        sa.Column('reviewer_note', sa.Text(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.ForeignKeyConstraint(['day_id'], ['curriculum_days.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
    )
    op.create_index(op.f('ix_concepts_day_id'), 'concepts', ['day_id'], unique=False)

    # 4. quick_check_questions
    op.create_table(
        'quick_check_questions',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('concept_id', sa.String(length=100), nullable=False),
        sa.Column('question', sa.Text(), nullable=False),
        sa.Column('options', sa.JSON(), nullable=False),
        sa.Column('correct_option_index', sa.Integer(), nullable=False),
        sa.Column('explanation', sa.Text(), nullable=False),
        sa.Column('order_index', sa.Integer(), server_default='0', nullable=False),
        sa.ForeignKeyConstraint(['concept_id'], ['concepts.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
    )
    op.create_index(op.f('ix_quick_check_questions_concept_id'), 'quick_check_questions', ['concept_id'], unique=False)
    op.create_index(op.f('ix_quick_check_questions_id'), 'quick_check_questions', ['id'], unique=False)

    # 5. day_tasks
    op.create_table(
        'day_tasks',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('day_id', sa.Integer(), nullable=False),
        sa.Column('task_key', sa.String(length=100), nullable=False),
        sa.Column('task_type', sa.String(length=30), nullable=False),
        sa.Column('title', sa.String(length=200), nullable=False),
        sa.Column('statement', sa.Text(), nullable=False),
        sa.Column('requires_concepts', sa.JSON(), server_default='[]', nullable=False),
        sa.Column('verification_criteria', sa.Text(), nullable=False),
        sa.Column('reference_solution', sa.Text(), nullable=False),
        sa.Column('starter_code', sa.Text(), nullable=True),
        sa.Column('expected_output', sa.Text(), nullable=True),
        sa.Column('order_index', sa.Integer(), server_default='0', nullable=False),
        sa.ForeignKeyConstraint(['day_id'], ['curriculum_days.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
    )
    op.create_index(op.f('ix_day_tasks_day_id'), 'day_tasks', ['day_id'], unique=False)
    op.create_index(op.f('ix_day_tasks_id'), 'day_tasks', ['id'], unique=False)
    op.create_index(op.f('ix_day_tasks_task_key'), 'day_tasks', ['task_key'], unique=False)

    # 6. task_hints
    op.create_table(
        'task_hints',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('task_id', sa.Integer(), nullable=False),
        sa.Column('hint_level', sa.Integer(), nullable=False),
        sa.Column('content', sa.Text(), nullable=False),
        sa.ForeignKeyConstraint(['task_id'], ['day_tasks.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('task_id', 'hint_level', name='uq_task_hint_level'),
    )
    op.create_index(op.f('ix_task_hints_id'), 'task_hints', ['id'], unique=False)
    op.create_index(op.f('ix_task_hints_task_id'), 'task_hints', ['task_id'], unique=False)

    # 7. student_day_progress
    op.create_table(
        'student_day_progress',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('user_id', sa.Integer(), nullable=False),
        sa.Column('plan_id', sa.Integer(), nullable=True),
        sa.Column('day_id', sa.Integer(), nullable=False),
        sa.Column('status', sa.String(length=20), server_default='locked', nullable=False),
        sa.Column('prep_completed', sa.Boolean(), server_default='0', nullable=False),
        sa.Column('recap_score', sa.Integer(), server_default='0', nullable=False),
        sa.Column('concepts_completed', sa.Boolean(), server_default='0', nullable=False),
        sa.Column('tasks_completed', sa.Boolean(), server_default='0', nullable=False),
        sa.Column('completed_at', sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(['day_id'], ['curriculum_days.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['plan_id'], ['plans.id'], ondelete='SET NULL'),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('user_id', 'day_id', name='uq_student_day_progress'),
    )
    op.create_index(op.f('ix_student_day_progress_day_id'), 'student_day_progress', ['day_id'], unique=False)
    op.create_index(op.f('ix_student_day_progress_id'), 'student_day_progress', ['id'], unique=False)
    op.create_index(op.f('ix_student_day_progress_plan_id'), 'student_day_progress', ['plan_id'], unique=False)
    op.create_index(op.f('ix_student_day_progress_user_id'), 'student_day_progress', ['user_id'], unique=False)

    # 8. student_concept_progress
    op.create_table(
        'student_concept_progress',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('user_id', sa.Integer(), nullable=False),
        sa.Column('concept_id', sa.String(length=100), nullable=False),
        sa.Column('status', sa.String(length=20), server_default='not_started', nullable=False),
        sa.Column('blocks_viewed', sa.Boolean(), server_default='0', nullable=False),
        sa.Column('quick_check_attempts', sa.Integer(), server_default='0', nullable=False),
        sa.Column('quick_check_score', sa.Integer(), server_default='0', nullable=False),
        sa.Column('completed_at', sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(['concept_id'], ['concepts.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('user_id', 'concept_id', name='uq_student_concept_progress'),
    )
    op.create_index(op.f('ix_student_concept_progress_concept_id'), 'student_concept_progress', ['concept_id'], unique=False)
    op.create_index(op.f('ix_student_concept_progress_id'), 'student_concept_progress', ['id'], unique=False)
    op.create_index(op.f('ix_student_concept_progress_user_id'), 'student_concept_progress', ['user_id'], unique=False)

    # 9. student_task_attempts
    op.create_table(
        'student_task_attempts',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('user_id', sa.Integer(), nullable=False),
        sa.Column('task_id', sa.Integer(), nullable=False),
        sa.Column('attempt_text', sa.Text(), nullable=False),
        sa.Column('unlocked_hint_level', sa.Integer(), server_default='0', nullable=False),
        sa.Column('is_submitted', sa.Boolean(), server_default='0', nullable=False),
        sa.Column('auto_grade_score', sa.Float(), nullable=True),
        sa.Column('self_check_passed', sa.Boolean(), server_default='0', nullable=False),
        sa.Column('submitted_at', sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(['task_id'], ['day_tasks.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('user_id', 'task_id', name='uq_student_task_attempt'),
    )
    op.create_index(op.f('ix_student_task_attempts_id'), 'student_task_attempts', ['id'], unique=False)
    op.create_index(op.f('ix_student_task_attempts_task_id'), 'student_task_attempts', ['task_id'], unique=False)
    op.create_index(op.f('ix_student_task_attempts_user_id'), 'student_task_attempts', ['user_id'], unique=False)

    # 10. student_reflections
    op.create_table(
        'student_reflections',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('user_id', sa.Integer(), nullable=False),
        sa.Column('day_id', sa.Integer(), nullable=False),
        sa.Column('what_learned', sa.Text(), nullable=False),
        sa.Column('what_confused', sa.Text(), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.ForeignKeyConstraint(['day_id'], ['curriculum_days.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('user_id', 'day_id', name='uq_student_reflection'),
    )
    op.create_index(op.f('ix_student_reflections_day_id'), 'student_reflections', ['day_id'], unique=False)
    op.create_index(op.f('ix_student_reflections_id'), 'student_reflections', ['id'], unique=False)
    op.create_index(op.f('ix_student_reflections_user_id'), 'student_reflections', ['user_id'], unique=False)


def downgrade() -> None:
    op.drop_table('student_reflections')
    op.drop_table('student_task_attempts')
    op.drop_table('student_concept_progress')
    op.drop_table('student_day_progress')
    op.drop_table('task_hints')
    op.drop_table('day_tasks')
    op.drop_table('quick_check_questions')
    op.drop_table('concepts')
    op.drop_table('curriculum_days')
    op.drop_table('curriculum_weeks')
