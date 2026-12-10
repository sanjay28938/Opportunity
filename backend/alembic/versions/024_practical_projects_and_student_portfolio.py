"""Phase 3D: Practical Projects, Real-World Problem Solving & Student Portfolio

Revision ID: 024_practical_projects_and_student_portfolio
Revises: 023_adaptive_teaching_and_understanding
Create Date: 2026-11-18 01:00:00.000000

"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision: str = '024_practical_projects_and_student_portfolio'
down_revision: Union[str, None] = '023_adaptive_teaching_and_understanding'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # 1. Project Templates
    op.create_table(
        'project_templates',
        sa.Column('id', sa.Integer(), primary_key=True, autoincrement=True, nullable=False),
        sa.Column('domain_id', sa.Integer(), sa.ForeignKey('domains.id', ondelete='RESTRICT'), nullable=False),
        sa.Column('slug', sa.String(length=100), nullable=False),
        sa.Column('title', sa.String(length=255), nullable=False),
        sa.Column('difficulty_level', sa.Integer(), server_default='1', nullable=False),
        sa.Column('tier', sa.String(length=50), server_default='foundational', nullable=False),
        sa.Column('summary', sa.Text(), nullable=False),
        sa.Column('problem_statement', sa.Text(), nullable=False),
        sa.Column('prerequisites', sa.JSON(), nullable=False),
        sa.Column('milestones', sa.JSON(), nullable=False),
        sa.Column('rubrics', sa.JSON(), nullable=False),
        sa.Column('defense_questions', sa.JSON(), nullable=False),
        sa.Column('starter_files', sa.JSON(), nullable=False),
        sa.Column('version', sa.Integer(), server_default='1', nullable=False),
        sa.Column('test_suite_version', sa.String(length=32), server_default='v1.0.0', nullable=False),
        sa.Column('is_active', sa.Boolean(), server_default=sa.true(), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=True),
        sa.UniqueConstraint('slug', name='uq_project_templates_slug'),
    )
    op.create_index('ix_project_templates_id', 'project_templates', ['id'])
    op.create_index('ix_project_templates_domain_id', 'project_templates', ['domain_id'])
    op.create_index('ix_project_templates_slug', 'project_templates', ['slug'])

    # 2. Student Projects
    op.create_table(
        'student_projects',
        sa.Column('id', sa.Integer(), primary_key=True, autoincrement=True, nullable=False),
        sa.Column('user_id', sa.Integer(), sa.ForeignKey('users.id', ondelete='CASCADE'), nullable=False),
        sa.Column('template_id', sa.Integer(), sa.ForeignKey('project_templates.id', ondelete='RESTRICT'), nullable=False),
        sa.Column('status', sa.String(length=40), server_default='in_progress', nullable=False),
        sa.Column('current_milestone_index', sa.Integer(), server_default='0', nullable=False),
        sa.Column('workspace_version', sa.Integer(), server_default='1', nullable=False),
        sa.Column('workspace_manifest', sa.JSON(), nullable=False),
        sa.Column('rubric_scores', sa.JSON(), nullable=False),
        sa.Column('defense_submission', sa.JSON(), nullable=False),
        sa.Column('submitted_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('completed_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=True),
    )
    op.create_index('ix_student_projects_id', 'student_projects', ['id'])
    op.create_index('ix_student_projects_user_id', 'student_projects', ['user_id'])
    op.create_index('ix_student_projects_template_id', 'student_projects', ['template_id'])

    # 3. Project Milestone Attempts
    op.create_table(
        'project_milestone_attempts',
        sa.Column('id', sa.Integer(), primary_key=True, autoincrement=True, nullable=False),
        sa.Column('student_project_id', sa.Integer(), sa.ForeignKey('student_projects.id', ondelete='CASCADE'), nullable=False),
        sa.Column('milestone_index', sa.Integer(), nullable=False),
        sa.Column('milestone_version', sa.Integer(), nullable=False),
        sa.Column('test_suite_version', sa.String(length=32), nullable=False),
        sa.Column('milestone_type', sa.String(length=40), server_default='feature_implementation', nullable=False),
        sa.Column('passed', sa.Boolean(), server_default=sa.false(), nullable=False),
        sa.Column('functional_score', sa.Float(), server_default='0.0', nullable=False),
        sa.Column('rubric_score', sa.Float(), server_default='0.0', nullable=False),
        sa.Column('hint_level_unlocked', sa.Integer(), server_default='0', nullable=False),
        sa.Column('hint_disqualified_for_cui', sa.Boolean(), server_default=sa.false(), nullable=False),
        sa.Column('defect_reproduced_pre_patch', sa.Boolean(), server_default=sa.false(), nullable=False),
        sa.Column('defect_repaired_post_patch', sa.Boolean(), server_default=sa.false(), nullable=False),
        sa.Column('is_infrastructure_failure', sa.Boolean(), server_default=sa.false(), nullable=False),
        sa.Column('hidden_tests_passed', sa.Integer(), server_default='0', nullable=False),
        sa.Column('hidden_tests_total', sa.Integer(), server_default='0', nullable=False),
        sa.Column('test_output', sa.JSON(), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )
    op.create_index('ix_project_milestone_attempts_id', 'project_milestone_attempts', ['id'])
    op.create_index('ix_project_milestone_attempts_student_project_id', 'project_milestone_attempts', ['student_project_id'])

    # 4. Project CUI Evidence Ledger
    op.create_table(
        'project_cui_evidence_ledger',
        sa.Column('id', sa.Integer(), primary_key=True, autoincrement=True, nullable=False),
        sa.Column('student_project_id', sa.Integer(), sa.ForeignKey('student_projects.id', ondelete='CASCADE'), nullable=False),
        sa.Column('milestone_index', sa.Integer(), nullable=False),
        sa.Column('milestone_version', sa.Integer(), nullable=False),
        sa.Column('evidence_type', sa.String(length=40), nullable=False),
        sa.Column('milestone_attempt_id', sa.Integer(), sa.ForeignKey('project_milestone_attempts.id', ondelete='CASCADE'), nullable=False),
        sa.Column('task_key', sa.String(length=100), nullable=False),
        sa.Column('concept_id', sa.String(length=100), nullable=False),
        sa.Column('emitted_score', sa.Float(), nullable=False),
        sa.Column('hint_level', sa.Integer(), server_default='0', nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.UniqueConstraint('student_project_id', 'milestone_index', 'milestone_version', 'evidence_type', 'concept_id', name='uq_project_cui_ledger_entry'),
    )
    op.create_index('ix_project_cui_evidence_ledger_id', 'project_cui_evidence_ledger', ['id'])
    op.create_index('ix_project_cui_evidence_ledger_student_project_id', 'project_cui_evidence_ledger', ['student_project_id'])
    op.create_index('ix_project_cui_evidence_ledger_task_key', 'project_cui_evidence_ledger', ['task_key'])
    op.create_index('ix_project_cui_evidence_ledger_concept_id', 'project_cui_evidence_ledger', ['concept_id'])

    # 5. Project Reviews
    op.create_table(
        'project_reviews',
        sa.Column('id', sa.Integer(), primary_key=True, autoincrement=True, nullable=False),
        sa.Column('student_project_id', sa.Integer(), sa.ForeignKey('student_projects.id', ondelete='CASCADE'), nullable=False),
        sa.Column('reviewer_id', sa.Integer(), sa.ForeignKey('users.id', ondelete='SET NULL'), nullable=True),
        sa.Column('college_id', sa.Integer(), sa.ForeignKey('colleges.id', ondelete='SET NULL'), nullable=True),
        sa.Column('review_type', sa.String(length=40), server_default='PEER', nullable=False),
        sa.Column('rubric_evaluation', sa.JSON(), nullable=False),
        sa.Column('comments', sa.Text(), nullable=True),
        sa.Column('decision', sa.String(length=40), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )
    op.create_index('ix_project_reviews_id', 'project_reviews', ['id'])
    op.create_index('ix_project_reviews_student_project_id', 'project_reviews', ['student_project_id'])
    op.create_index('ix_project_reviews_reviewer_id', 'project_reviews', ['reviewer_id'])
    op.create_index('ix_project_reviews_college_id', 'project_reviews', ['college_id'])

    # 6. Project Credentials
    op.create_table(
        'project_credentials',
        sa.Column('credential_id', sa.String(length=64), primary_key=True, nullable=False),
        sa.Column('student_project_id', sa.Integer(), sa.ForeignKey('student_projects.id', ondelete='RESTRICT'), nullable=False),
        sa.Column('key_id', sa.String(length=32), nullable=False),
        sa.Column('project_template_version', sa.Integer(), nullable=False),
        sa.Column('test_suite_version', sa.String(length=32), nullable=False),
        sa.Column('user_public_id', sa.String(length=64), nullable=False),
        sa.Column('evidence_digest', sa.String(length=64), nullable=False),
        sa.Column('test_results_digest', sa.String(length=64), nullable=False),
        sa.Column('rubric_evidence_digest', sa.String(length=64), nullable=False),
        sa.Column('defense_evidence_digest', sa.String(length=64), nullable=True),
        sa.Column('verification_tier', sa.String(length=40), nullable=False),
        sa.Column('canonical_payload', sa.Text(), nullable=False),
        sa.Column('hmac_signature', sa.String(length=128), nullable=False),
        sa.Column('issued_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column('expires_at', sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index('ix_project_credentials_student_project_id', 'project_credentials', ['student_project_id'])
    op.create_index('ix_project_credentials_user_public_id', 'project_credentials', ['user_public_id'])

    # 7. Project Credential Events
    op.create_table(
        'project_credential_events',
        sa.Column('id', sa.Integer(), primary_key=True, autoincrement=True, nullable=False),
        sa.Column('credential_id', sa.String(length=64), sa.ForeignKey('project_credentials.credential_id', ondelete='RESTRICT'), nullable=False),
        sa.Column('sequence_number', sa.Integer(), nullable=False),
        sa.Column('event_type', sa.String(length=40), nullable=False),
        sa.Column('idempotency_key', sa.String(length=64), nullable=False),
        sa.Column('actor_id', sa.Integer(), sa.ForeignKey('users.id', ondelete='SET NULL'), nullable=True),
        sa.Column('reason', sa.Text(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.UniqueConstraint('idempotency_key', name='uq_project_credential_events_idempotency_key'),
        sa.UniqueConstraint('credential_id', 'sequence_number', name='uq_cred_sequence'),
    )
    op.create_index('ix_project_credential_events_id', 'project_credential_events', ['id'])
    op.create_index('ix_project_credential_events_credential_id', 'project_credential_events', ['credential_id'])


def downgrade() -> None:
    op.drop_table('project_credential_events')
    op.drop_table('project_credentials')
    op.drop_table('project_reviews')
    op.drop_table('project_cui_evidence_ledger')
    op.drop_table('project_milestone_attempts')
    op.drop_table('student_projects')
    op.drop_table('project_templates')
