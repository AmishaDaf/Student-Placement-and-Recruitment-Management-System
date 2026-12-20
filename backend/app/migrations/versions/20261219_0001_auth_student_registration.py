"""Create user, student and student education tables."""

from alembic import op
import sqlalchemy as sa


revision = "20261219_0001"
down_revision = None
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "users",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("email", sa.String(length=254), nullable=False),
        sa.Column("password_hash", sa.String(length=60), nullable=False),
        sa.Column("role", sa.String(length=20), nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.CheckConstraint("role IN ('student', 'admin')", name="ck_users_role"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_users_email", "users", ["email"], unique=True)
    op.create_index("ix_users_role_active", "users", ["role", "is_active"], unique=False)

    op.create_table(
        "students",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column("registration_number", sa.String(length=64), nullable=False),
        sa.Column("first_name", sa.String(length=100), nullable=False),
        sa.Column("last_name", sa.String(length=100), nullable=False),
        sa.Column("date_of_birth", sa.Date(), nullable=False),
        sa.Column("location", sa.String(length=160), nullable=False),
        sa.Column("contact_number", sa.String(length=32), nullable=False),
        sa.Column("experience_type", sa.String(length=80), nullable=False),
        sa.Column("technical_skills", sa.JSON(), nullable=False),
        sa.Column("soft_skills", sa.JSON(), nullable=False),
        sa.Column("hobbies", sa.JSON(), nullable=False),
        sa.Column("interests", sa.JSON(), nullable=False),
        sa.Column("preferred_job_positions", sa.JSON(), nullable=False),
        sa.Column("preferred_job_locations", sa.JSON(), nullable=False),
        sa.Column("approval_status", sa.String(length=20), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.CheckConstraint("approval_status IN ('pending', 'approved', 'rejected')", name="ck_students_approval_status"),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("user_id"),
    )
    op.create_index("ix_students_approval_created", "students", ["approval_status", "created_at"], unique=False)
    op.create_index("ix_students_registration_number", "students", ["registration_number"], unique=True)

    op.create_table(
        "student_education",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("student_id", sa.Integer(), nullable=False),
        sa.Column("category", sa.String(length=32), nullable=False),
        sa.Column("institution", sa.String(length=200), nullable=False),
        sa.Column("board_university", sa.String(length=200), nullable=False),
        sa.Column("passing_year", sa.SmallInteger(), nullable=False),
        sa.Column("percentage", sa.Numeric(precision=5, scale=2), nullable=True),
        sa.Column("cgpa", sa.Numeric(precision=5, scale=2), nullable=True),
        sa.Column("qualification_details", sa.Text(), nullable=True),
        sa.CheckConstraint("category IN ('10th', '12th', 'Graduation', 'Post Graduation', 'Other')", name="ck_student_education_category"),
        sa.CheckConstraint("percentage IS NOT NULL OR cgpa IS NOT NULL", name="ck_student_education_score_present"),
        sa.ForeignKeyConstraint(["student_id"], ["students.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_student_education_student_category", "student_education", ["student_id", "category"], unique=False)


def downgrade():
    op.drop_index("ix_student_education_student_category", table_name="student_education")
    op.drop_table("student_education")
    op.drop_index("ix_students_registration_number", table_name="students")
    op.drop_index("ix_students_approval_created", table_name="students")
    op.drop_table("students")
    op.drop_index("ix_users_role_active", table_name="users")
    op.drop_index("ix_users_email", table_name="users")
    op.drop_table("users")
