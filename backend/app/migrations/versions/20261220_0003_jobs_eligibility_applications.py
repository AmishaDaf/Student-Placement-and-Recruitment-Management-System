"""Create job, eligibility and application tables."""

from alembic import op
import sqlalchemy as sa


revision = "20261220_0003"
down_revision = "20261220_0002"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "jobs",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("company_name", sa.String(200), nullable=False),
        sa.Column("job_title", sa.String(200), nullable=False),
        sa.Column("vacancies", sa.Integer(), nullable=False),
        sa.Column("job_location", sa.String(200), nullable=False),
        sa.Column("salary_package", sa.String(100), nullable=True),
        sa.Column("job_description", sa.Text(), nullable=False),
        sa.Column("job_responsibilities", sa.Text(), nullable=True),
        sa.Column("required_education", sa.JSON(), nullable=False),
        sa.Column("eligible_branches", sa.JSON(), nullable=False),
        sa.Column("minimum_cgpa", sa.Numeric(4, 2), nullable=True),
        sa.Column("minimum_percentage", sa.Numeric(5, 2), nullable=True),
        sa.Column("must_have_skills", sa.JSON(), nullable=False),
        sa.Column("good_to_have_skills", sa.JSON(), nullable=False),
        sa.Column("industry", sa.String(120), nullable=True),
        sa.Column("department", sa.String(120), nullable=True),
        sa.Column("job_role", sa.String(120), nullable=True),
        sa.Column("employment_type", sa.String(50), nullable=False),
        sa.Column("experience_required", sa.Boolean(), nullable=False),
        sa.Column("application_deadline", sa.DateTime(timezone=True), nullable=False),
        sa.Column("status", sa.String(20), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.CheckConstraint("status IN ('active', 'inactive')", name="ck_jobs_status"),
        sa.CheckConstraint("vacancies >= 0", name="ck_jobs_vacancies"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_jobs_status_deadline", "jobs", ["status", "application_deadline"], unique=False)

    op.create_table(
        "job_eligibility",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("job_id", sa.Integer(), nullable=False),
        sa.Column("student_id", sa.Integer(), nullable=False),
        sa.Column("automatic_result", sa.Boolean(), nullable=False),
        sa.Column("automatic_reasons", sa.JSON(), nullable=False),
        sa.Column("manual_status", sa.String(20), nullable=True),
        sa.Column("manual_reason", sa.Text(), nullable=True),
        sa.Column("reviewed_by", sa.Integer(), nullable=True),
        sa.Column("reviewed_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["job_id"], ["jobs.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["student_id"], ["students.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["reviewed_by"], ["users.id"], ondelete="SET NULL"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("job_id", "student_id", name="uq_job_eligibility_job_student"),
    )
    op.create_index("ix_job_eligibility_job_manual", "job_eligibility", ["job_id", "manual_status"], unique=False)

    op.create_table(
        "job_applications",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("job_id", sa.Integer(), nullable=False),
        sa.Column("student_id", sa.Integer(), nullable=False),
        sa.Column("candidate_type", sa.String(20), nullable=False),
        sa.Column("willing_to_relocate", sa.Boolean(), nullable=False),
        sa.Column("worked_technologies", sa.JSON(), nullable=False),
        sa.Column("work_experience_details", sa.Text(), nullable=True),
        sa.Column("additional_information", sa.Text(), nullable=True),
        sa.Column("status", sa.String(20), nullable=False),
        sa.Column("submitted_at", sa.DateTime(timezone=True), nullable=False),
        sa.CheckConstraint("status IN ('submitted', 'withdrawn')", name="ck_job_applications_status"),
        sa.ForeignKeyConstraint(["job_id"], ["jobs.id"], ondelete="RESTRICT"),
        sa.ForeignKeyConstraint(["student_id"], ["students.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("job_id", "student_id", name="uq_job_applications_job_student"),
    )
    op.create_index("ix_job_applications_student_submitted", "job_applications", ["student_id", "submitted_at"], unique=False)


def downgrade():
    op.drop_index("ix_job_applications_student_submitted", table_name="job_applications")
    op.drop_table("job_applications")
    op.drop_index("ix_job_eligibility_job_manual", table_name="job_eligibility")
    op.drop_table("job_eligibility")
    op.drop_index("ix_jobs_status_deadline", table_name="jobs")
    op.drop_table("jobs")
