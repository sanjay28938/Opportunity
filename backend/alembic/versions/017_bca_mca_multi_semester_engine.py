"""Create BCA and MCA multi-semester curriculum engine tables

Revision ID: 017_bca_mca_multi_semester_engine
Revises: 016_add_college_years_to_sets
Create Date: 2026-11-08 23:25:00.000000

"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '017_bca_mca_multi_semester_engine'
down_revision: Union[str, None] = '016_add_college_years_to_sets'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # 1. programs
    op.create_table(
        'programs',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('code', sa.String(length=20), nullable=False),
        sa.Column('name', sa.String(length=100), nullable=False),
        sa.Column('total_years', sa.Integer(), nullable=False),
        sa.Column('is_active', sa.Boolean(), server_default='1', nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.PrimaryKeyConstraint('id'),
    )
    op.create_index(op.f('ix_programs_code'), 'programs', ['code'], unique=True)
    op.create_index(op.f('ix_programs_id'), 'programs', ['id'], unique=False)

    # 2. college_program_settings
    op.create_table(
        'college_program_settings',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('college_id', sa.Integer(), nullable=False),
        sa.Column('program_id', sa.Integer(), nullable=False),
        sa.Column('years_to_sets', sa.JSON(), nullable=False),
        sa.Column('tiers_by_year', sa.JSON(), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.ForeignKeyConstraint(['college_id'], ['colleges.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['program_id'], ['programs.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('college_id', 'program_id', name='uq_college_program_setting'),
    )
    op.create_index(op.f('ix_college_program_settings_college_id'), 'college_program_settings', ['college_id'], unique=False)
    op.create_index(op.f('ix_college_program_settings_id'), 'college_program_settings', ['id'], unique=False)
    op.create_index(op.f('ix_college_program_settings_program_id'), 'college_program_settings', ['program_id'], unique=False)

    # 3. curriculum_units
    op.create_table(
        'curriculum_units',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('domain_id', sa.Integer(), nullable=False),
        sa.Column('code', sa.String(length=30), nullable=False),
        sa.Column('title', sa.String(length=200), nullable=False),
        sa.Column('hours', sa.Float(), nullable=False, server_default='10.0'),
        sa.Column('tier', sa.String(length=20), nullable=False),
        sa.Column('order_index', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('summary', sa.Text(), nullable=False),
        sa.Column('visuals', sa.Text(), nullable=True),
        sa.Column('is_project', sa.Boolean(), server_default='0', nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.ForeignKeyConstraint(['domain_id'], ['domains.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('domain_id', 'code', name='uq_domain_unit_code'),
    )
    op.create_index(op.f('ix_curriculum_units_code'), 'curriculum_units', ['code'], unique=False)
    op.create_index(op.f('ix_curriculum_units_domain_id'), 'curriculum_units', ['domain_id'], unique=False)
    op.create_index(op.f('ix_curriculum_units_id'), 'curriculum_units', ['id'], unique=False)

    # 4. student_paths
    op.create_table(
        'student_paths',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('student_id', sa.Integer(), nullable=False),
        sa.Column('domain_id', sa.Integer(), nullable=False),
        sa.Column('program_id', sa.Integer(), nullable=False),
        sa.Column('year_at_start', sa.Integer(), nullable=False),
        sa.Column('set_count', sa.Integer(), nullable=False),
        sa.Column('tiers', sa.JSON(), nullable=False),
        sa.Column('status', sa.String(length=20), server_default='active', nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.ForeignKeyConstraint(['domain_id'], ['domains.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['program_id'], ['programs.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['student_id'], ['users.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
    )
    op.create_index(op.f('ix_student_paths_domain_id'), 'student_paths', ['domain_id'], unique=False)
    op.create_index(op.f('ix_student_paths_id'), 'student_paths', ['id'], unique=False)
    op.create_index(op.f('ix_student_paths_program_id'), 'student_paths', ['program_id'], unique=False)
    op.create_index(op.f('ix_student_paths_student_id'), 'student_paths', ['student_id'], unique=False)

    # 5. student_path_sets
    op.create_table(
        'student_path_sets',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('path_id', sa.Integer(), nullable=False),
        sa.Column('set_number', sa.Integer(), nullable=False),
        sa.Column('unit_ids', sa.JSON(), nullable=False),
        sa.Column('hours', sa.Float(), server_default='0.0', nullable=False),
        sa.Column('weekly_hours', sa.Float(), server_default='0.0', nullable=False),
        sa.Column('status', sa.String(length=20), server_default='pending', nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.ForeignKeyConstraint(['path_id'], ['student_paths.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
    )
    op.create_index(op.f('ix_student_path_sets_id'), 'student_path_sets', ['id'], unique=False)
    op.create_index(op.f('ix_student_path_sets_path_id'), 'student_path_sets', ['path_id'], unique=False)

    # 6. student_unit_progress
    op.create_table(
        'student_unit_progress',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('student_id', sa.Integer(), nullable=False),
        sa.Column('unit_id', sa.Integer(), nullable=False),
        sa.Column('status', sa.String(length=30), server_default='not_started', nullable=False),
        sa.Column('score', sa.Float(), nullable=True),
        sa.Column('completed_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.ForeignKeyConstraint(['student_id'], ['users.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['unit_id'], ['curriculum_units.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('student_id', 'unit_id', name='uq_student_unit_progress'),
    )
    op.create_index(op.f('ix_student_unit_progress_id'), 'student_unit_progress', ['id'], unique=False)
    op.create_index(op.f('ix_student_unit_progress_student_id'), 'student_unit_progress', ['student_id'], unique=False)
    op.create_index(op.f('ix_student_unit_progress_unit_id'), 'student_unit_progress', ['unit_id'], unique=False)

    # 7. Seed default BCA and MCA programs
    programs_table = sa.table(
        'programs',
        sa.column('id', sa.Integer),
        sa.column('code', sa.String),
        sa.column('name', sa.String),
        sa.column('total_years', sa.Integer),
        sa.column('is_active', sa.Boolean),
    )
    op.bulk_insert(
        programs_table,
        [
            {
                'id': 1,
                'code': 'BCA',
                'name': 'Bachelor of Computer Applications',
                'total_years': 3,
                'is_active': True,
            },
            {
                'id': 2,
                'code': 'MCA',
                'name': 'Master of Computer Applications',
                'total_years': 2,
                'is_active': True,
            },
        ],
    )


def downgrade() -> None:
    op.drop_table('student_unit_progress')
    op.drop_table('student_path_sets')
    op.drop_table('student_paths')
    op.drop_table('curriculum_units')
    op.drop_table('college_program_settings')
    op.drop_table('programs')
