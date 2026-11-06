"""OpportunityAI v2 Foundation: colleges, roles, domains, skills, consent

Revision ID: 006_v2_foundation
Revises: 005_create_practice_attempts
Create Date: 2026-10-29 01:20:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = "006_v2_foundation"
down_revision: Union[str, None] = "005_create_practice_attempts"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # 1. Create colleges table
    op.create_table(
        "colleges",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("name", sa.String(length=150), nullable=False),
        sa.Column("city", sa.String(length=100), nullable=False),
        sa.Column("college_code", sa.String(length=30), nullable=False),
        sa.Column("status", sa.String(length=20), server_default="active", nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("CURRENT_TIMESTAMP"),
            nullable=False,
        ),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_colleges_id"), "colleges", ["id"], unique=False)
    op.create_index(op.f("ix_colleges_college_code"), "colleges", ["college_code"], unique=True)

    # 2. Create domains table
    op.create_table(
        "domains",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("name", sa.String(length=100), nullable=False),
        sa.Column("description", sa.Text(), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("CURRENT_TIMESTAMP"),
            nullable=False,
        ),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_domains_id"), "domains", ["id"], unique=False)
    op.create_index(op.f("ix_domains_name"), "domains", ["name"], unique=True)

    # 3. Create skills table
    op.create_table(
        "skills",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("name", sa.String(length=100), nullable=False),
        sa.Column("domain_id", sa.Integer(), nullable=False),
        sa.Column("is_core", sa.Boolean(), server_default=sa.text("1"), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("CURRENT_TIMESTAMP"),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(["domain_id"], ["domains.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_skills_id"), "skills", ["id"], unique=False)
    op.create_index(op.f("ix_skills_domain_id"), "skills", ["domain_id"], unique=False)
    op.create_index(op.f("ix_skills_name"), "skills", ["name"], unique=False)

    # 4. Add columns to users table
    with op.batch_alter_table("users") as batch_op:
        batch_op.add_column(
            sa.Column("role", sa.String(length=30), server_default="student", nullable=False)
        )
        batch_op.add_column(
            sa.Column("college_id", sa.Integer(), nullable=True)
        )
        batch_op.add_column(
            sa.Column("consent_given", sa.Boolean(), server_default=sa.text("1"), nullable=False)
        )
        batch_op.add_column(
            sa.Column("consent_timestamp", sa.DateTime(timezone=True), server_default=sa.text("CURRENT_TIMESTAMP"), nullable=True)
        )
        batch_op.add_column(
            sa.Column("must_change_password", sa.Boolean(), server_default=sa.text("0"), nullable=False)
        )
        batch_op.create_foreign_key("fk_users_college_id", "colleges", ["college_id"], ["id"], ondelete="SET NULL")
        batch_op.create_index("ix_users_college_id", ["college_id"], unique=False)

    # 5. Add domain_id to profiles table
    with op.batch_alter_table("profiles") as batch_op:
        batch_op.add_column(
            sa.Column("domain_id", sa.Integer(), nullable=True)
        )
        batch_op.create_foreign_key("fk_profiles_domain_id", "domains", ["domain_id"], ["id"], ondelete="SET NULL")
        batch_op.create_index("ix_profiles_domain_id", ["domain_id"], unique=False)

    # 6. Data migration: Seed default college, domains, and skills
    connection = op.get_bind()

    # Seed default college
    connection.execute(
        sa.text(
            "INSERT INTO colleges (id, name, city, college_code, status) "
            "VALUES (1, 'Demo Institute of Technology', 'Bangalore', 'CAMPUS-2026', 'active')"
        )
    )

    # Associate any existing users with the default college
    connection.execute(
        sa.text(
            "UPDATE users SET college_id = 1, role = 'student', consent_given = 1 WHERE college_id IS NULL"
        )
    )

    # Seed 4 domains
    domains_data = [
        (1, "Java Developer", "Enterprise backend, microservices, and distributed architecture with Java and Spring Boot."),
        (2, "Python Developer", "Modern backend APIs, data pipelines, automation, and scalable services with Python and FastAPI."),
        (3, "Full Stack Web Developer", "Interactive frontend interfaces and robust backend APIs with React, Next.js, and FastAPI."),
        (4, "Data Analyst", "Data wrangling, SQL analytics, statistical exploration, and business dashboard visualization."),
    ]
    for d_id, name, desc in domains_data:
        connection.execute(
            sa.text(
                "INSERT INTO domains (id, name, description) VALUES (:id, :name, :desc)"
            ),
            {"id": d_id, "name": name, "desc": desc},
        )

    # Seed core skills for each domain
    skills_map = [
        # Java Developer
        (1, "Java"), (1, "OOP"), (1, "Collections"), (1, "SQL"), (1, "Spring Boot"), (1, "Git"), (1, "Data Structures"),
        # Python Developer
        (2, "Python"), (2, "OOP"), (2, "Data Structures"), (2, "SQL"), (2, "FastAPI"), (2, "Git"), (2, "Unit Testing"),
        # Full Stack Web Developer
        (3, "HTML/CSS"), (3, "JavaScript"), (3, "TypeScript"), (3, "React"), (3, "Next.js"), (3, "FastAPI"), (3, "SQL"), (3, "Git"),
        # Data Analyst
        (4, "Python"), (4, "SQL"), (4, "Excel/Spreadsheets"), (4, "Pandas"), (4, "NumPy"), (4, "Data Visualization"), (4, "Statistics"),
    ]
    for dom_id, skill_name in skills_map:
        connection.execute(
            sa.text(
                "INSERT INTO skills (name, domain_id, is_core) VALUES (:name, :dom_id, 1)"
            ),
            {"name": skill_name, "dom_id": dom_id},
        )

    # Migrate existing profiles and plans safely to data-driven domain names
    connection.execute(
        sa.text("UPDATE profiles SET target_role = 'Full Stack Web Developer', domain_id = 3 WHERE target_role = 'Web Developer'")
    )
    connection.execute(
        sa.text("UPDATE profiles SET target_role = 'Data Analyst', domain_id = 4 WHERE target_role = 'Data/AI Beginner'")
    )
    connection.execute(
        sa.text("UPDATE plans SET target_role = 'Full Stack Web Developer' WHERE target_role = 'Web Developer'")
    )
    connection.execute(
        sa.text("UPDATE plans SET target_role = 'Data Analyst' WHERE target_role = 'Data/AI Beginner'")
    )


def downgrade() -> None:
    with op.batch_alter_table("profiles") as batch_op:
        batch_op.drop_constraint("fk_profiles_domain_id", type_="foreignkey")
        batch_op.drop_index("ix_profiles_domain_id")
        batch_op.drop_column("domain_id")

    with op.batch_alter_table("users") as batch_op:
        batch_op.drop_constraint("fk_users_college_id", type_="foreignkey")
        batch_op.drop_index("ix_users_college_id")
        batch_op.drop_column("must_change_password")
        batch_op.drop_column("consent_timestamp")
        batch_op.drop_column("consent_given")
        batch_op.drop_column("college_id")
        batch_op.drop_column("role")

    op.drop_index(op.f("ix_skills_name"), table_name="skills")
    op.drop_index(op.f("ix_skills_domain_id"), table_name="skills")
    op.drop_index(op.f("ix_skills_id"), table_name="skills")
    op.drop_table("skills")

    op.drop_index(op.f("ix_domains_name"), table_name="domains")
    op.drop_index(op.f("ix_domains_id"), table_name="domains")
    op.drop_table("domains")

    op.drop_index(op.f("ix_colleges_college_code"), table_name="colleges")
    op.drop_index(op.f("ix_colleges_id"), table_name="colleges")
    op.drop_table("colleges")
