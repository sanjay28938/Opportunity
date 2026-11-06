"""Phase 6: Campus community problem solving and peer Q&A

Revision ID: 012_community_problem_solving
Revises: 011_v2_milestones_streaks
Create Date: 2026-11-04 00:30:00.000000

"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '012_community_problem_solving'
down_revision: Union[str, None] = '011_v2_milestones_streaks'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # 1. Create community_problems table
    op.create_table(
        'community_problems',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('college_id', sa.Integer(), nullable=False),
        sa.Column('user_id', sa.Integer(), nullable=False),
        sa.Column('title', sa.String(length=200), nullable=False),
        sa.Column('description', sa.Text(), nullable=False),
        sa.Column('code_snippet', sa.Text(), nullable=True),
        sa.Column('domain', sa.String(length=100), server_default='General', nullable=False),
        sa.Column('status', sa.String(length=20), server_default='open', nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.ForeignKeyConstraint(['college_id'], ['colleges.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_community_problems_id'), 'community_problems', ['id'], unique=False)
    op.create_index(op.f('ix_community_problems_college_id'), 'community_problems', ['college_id'], unique=False)
    op.create_index(op.f('ix_community_problems_user_id'), 'community_problems', ['user_id'], unique=False)

    # 2. Create community_solutions table
    op.create_table(
        'community_solutions',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('problem_id', sa.Integer(), nullable=False),
        sa.Column('user_id', sa.Integer(), nullable=False),
        sa.Column('solution_text', sa.Text(), nullable=False),
        sa.Column('code_snippet', sa.Text(), nullable=True),
        sa.Column('is_accepted', sa.Boolean(), server_default='0', nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.ForeignKeyConstraint(['problem_id'], ['community_problems.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_community_solutions_id'), 'community_solutions', ['id'], unique=False)
    op.create_index(op.f('ix_community_solutions_problem_id'), 'community_solutions', ['problem_id'], unique=False)
    op.create_index(op.f('ix_community_solutions_user_id'), 'community_solutions', ['user_id'], unique=False)


def downgrade() -> None:
    op.drop_index(op.f('ix_community_solutions_user_id'), table_name='community_solutions')
    op.drop_index(op.f('ix_community_solutions_problem_id'), table_name='community_solutions')
    op.drop_index(op.f('ix_community_solutions_id'), table_name='community_solutions')
    op.drop_table('community_solutions')

    op.drop_index(op.f('ix_community_problems_user_id'), table_name='community_problems')
    op.drop_index(op.f('ix_community_problems_college_id'), table_name='community_problems')
    op.drop_index(op.f('ix_community_problems_id'), table_name='community_problems')
    op.drop_table('community_problems')
