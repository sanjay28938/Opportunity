"""Add tables for Idea Board student collaboration module

Revision ID: 021_idea_board
Revises: 020_milestone_exams_and_approvals
Create Date: 2026-11-15 20:53:00.000000

"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '021_idea_board'
down_revision: Union[str, None] = '020_milestone_exams_and_approvals'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # 1. Create board_ideas
    op.create_table(
        'board_ideas',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('author_id', sa.Integer(), nullable=False),
        sa.Column('college_id', sa.Integer(), nullable=False),
        sa.Column('title', sa.String(length=200), nullable=False),
        sa.Column('problem', sa.Text(), nullable=False),
        sa.Column('help_needed', sa.JSON(), server_default='{"skills": [], "roles": []}', nullable=False),
        sa.Column('stage', sa.String(length=50), server_default='concept', nullable=False),
        sa.Column('tags', sa.JSON(), server_default='[]', nullable=False),
        sa.Column('display_nickname', sa.String(length=100), nullable=False),
        sa.Column('reveal_name', sa.Boolean(), server_default='0', nullable=False),
        sa.Column('status', sa.String(length=30), server_default='open', nullable=False),
        sa.Column('is_featured', sa.Boolean(), server_default='0', nullable=False),
        sa.Column('consent_featured', sa.Boolean(), server_default='0', nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.ForeignKeyConstraint(['author_id'], ['users.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['college_id'], ['colleges.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_board_ideas_id'), 'board_ideas', ['id'], unique=False)
    op.create_index(op.f('ix_board_ideas_author_id'), 'board_ideas', ['author_id'], unique=False)
    op.create_index(op.f('ix_board_ideas_college_id'), 'board_ideas', ['college_id'], unique=False)
    op.create_index(op.f('ix_board_ideas_created_at'), 'board_ideas', ['created_at'], unique=False)

    # 2. Create board_reactions
    op.create_table(
        'board_reactions',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('idea_id', sa.Integer(), nullable=False),
        sa.Column('user_id', sa.Integer(), nullable=False),
        sa.Column('type', sa.String(length=50), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.ForeignKeyConstraint(['idea_id'], ['board_ideas.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('idea_id', 'user_id', 'type', name='uq_board_reaction_idea_user_type')
    )
    op.create_index(op.f('ix_board_reactions_id'), 'board_reactions', ['id'], unique=False)
    op.create_index(op.f('ix_board_reactions_idea_id'), 'board_reactions', ['idea_id'], unique=False)
    op.create_index(op.f('ix_board_reactions_user_id'), 'board_reactions', ['user_id'], unique=False)

    # 3. Create board_comments
    op.create_table(
        'board_comments',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('idea_id', sa.Integer(), nullable=False),
        sa.Column('user_id', sa.Integer(), nullable=False),
        sa.Column('content', sa.Text(), nullable=False),
        sa.Column('is_helpful', sa.Boolean(), server_default='0', nullable=False),
        sa.Column('status', sa.String(length=20), server_default='visible', nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.ForeignKeyConstraint(['idea_id'], ['board_ideas.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_board_comments_id'), 'board_comments', ['id'], unique=False)
    op.create_index(op.f('ix_board_comments_idea_id'), 'board_comments', ['idea_id'], unique=False)
    op.create_index(op.f('ix_board_comments_user_id'), 'board_comments', ['user_id'], unique=False)

    # 4. Create board_join_requests
    op.create_table(
        'board_join_requests',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('idea_id', sa.Integer(), nullable=False),
        sa.Column('requester_id', sa.Integer(), nullable=False),
        sa.Column('skill_offered', sa.String(length=200), nullable=False),
        sa.Column('message', sa.Text(), nullable=False),
        sa.Column('status', sa.String(length=30), server_default='pending', nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.ForeignKeyConstraint(['idea_id'], ['board_ideas.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['requester_id'], ['users.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_board_join_requests_id'), 'board_join_requests', ['id'], unique=False)
    op.create_index(op.f('ix_board_join_requests_idea_id'), 'board_join_requests', ['idea_id'], unique=False)
    op.create_index(op.f('ix_board_join_requests_requester_id'), 'board_join_requests', ['requester_id'], unique=False)

    # 5. Create board_team_members
    op.create_table(
        'board_team_members',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('idea_id', sa.Integer(), nullable=False),
        sa.Column('user_id', sa.Integer(), nullable=False),
        sa.Column('role', sa.String(length=50), server_default='member', nullable=False),
        sa.Column('joined_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.ForeignKeyConstraint(['idea_id'], ['board_ideas.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('idea_id', 'user_id', name='uq_board_team_member_idea_user')
    )
    op.create_index(op.f('ix_board_team_members_id'), 'board_team_members', ['id'], unique=False)
    op.create_index(op.f('ix_board_team_members_idea_id'), 'board_team_members', ['idea_id'], unique=False)
    op.create_index(op.f('ix_board_team_members_user_id'), 'board_team_members', ['user_id'], unique=False)

    # 6. Create board_team_spaces
    op.create_table(
        'board_team_spaces',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('idea_id', sa.Integer(), nullable=False),
        sa.Column('notes', sa.Text(), server_default='', nullable=False),
        sa.Column('links', sa.JSON(), server_default='[]', nullable=False),
        sa.Column('updated_by_id', sa.Integer(), nullable=True),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.ForeignKeyConstraint(['idea_id'], ['board_ideas.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['updated_by_id'], ['users.id'], ondelete='SET NULL'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('idea_id', name='uq_board_team_spaces_idea_id')
    )
    op.create_index(op.f('ix_board_team_spaces_id'), 'board_team_spaces', ['id'], unique=False)
    op.create_index(op.f('ix_board_team_spaces_idea_id'), 'board_team_spaces', ['idea_id'], unique=True)

    # 7. Create board_updates
    op.create_table(
        'board_updates',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('idea_id', sa.Integer(), nullable=False),
        sa.Column('author_id', sa.Integer(), nullable=False),
        sa.Column('title', sa.String(length=200), nullable=False),
        sa.Column('content', sa.Text(), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.ForeignKeyConstraint(['author_id'], ['users.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['idea_id'], ['board_ideas.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_board_updates_id'), 'board_updates', ['id'], unique=False)
    op.create_index(op.f('ix_board_updates_author_id'), 'board_updates', ['author_id'], unique=False)
    op.create_index(op.f('ix_board_updates_idea_id'), 'board_updates', ['idea_id'], unique=False)

    # 8. Create reports
    op.create_table(
        'reports',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('reporter_id', sa.Integer(), nullable=False),
        sa.Column('college_id', sa.Integer(), nullable=False),
        sa.Column('target_type', sa.String(length=50), nullable=False),
        sa.Column('target_id', sa.Integer(), nullable=False),
        sa.Column('reason', sa.String(length=100), nullable=False),
        sa.Column('details', sa.Text(), nullable=True),
        sa.Column('status', sa.String(length=30), server_default='pending', nullable=False),
        sa.Column('action_taken', sa.String(length=100), nullable=True),
        sa.Column('reviewed_by_id', sa.Integer(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column('reviewed_at', sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(['college_id'], ['colleges.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['reporter_id'], ['users.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['reviewed_by_id'], ['users.id'], ondelete='SET NULL'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_reports_id'), 'reports', ['id'], unique=False)
    op.create_index(op.f('ix_reports_college_id'), 'reports', ['college_id'], unique=False)
    op.create_index(op.f('ix_reports_reporter_id'), 'reports', ['reporter_id'], unique=False)
    op.create_index(op.f('ix_reports_target_type'), 'reports', ['target_type'], unique=False)
    op.create_index(op.f('ix_reports_target_id'), 'reports', ['target_id'], unique=False)
    op.create_index(op.f('ix_reports_status'), 'reports', ['status'], unique=False)


def downgrade() -> None:
    op.drop_table('reports')
    op.drop_table('board_updates')
    op.drop_table('board_team_spaces')
    op.drop_table('board_team_members')
    op.drop_table('board_join_requests')
    op.drop_table('board_comments')
    op.drop_table('board_reactions')
    op.drop_table('board_ideas')
