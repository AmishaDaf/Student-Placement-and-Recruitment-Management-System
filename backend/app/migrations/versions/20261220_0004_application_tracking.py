"""Add application status tracking and status history."""

from alembic import op
import sqlalchemy as sa


revision = "20261220_0004"
down_revision = "20261220_0003"
branch_labels = None
depends_on = None


def upgrade():
    op.execute("UPDATE job_applications SET status = 'Pending' WHERE status = 'submitted'")
    op.execute("UPDATE job_applications SET status = 'Pending' WHERE status = 'withdrawn'")

    op.add_column("job_applications", sa.Column("admin_remarks", sa.Text(), nullable=True))
    op.add_column("job_applications", sa.Column("status_updated_at", sa.DateTime(timezone=True), nullable=True))
    op.add_column("job_applications", sa.Column("status_updated_by", sa.Integer(), nullable=True))
    op.add_column("job_applications", sa.Column("updated_at", sa.DateTime(timezone=True), nullable=True))

    op.execute("UPDATE job_applications SET updated_at = submitted_at WHERE updated_at IS NULL")
    with op.batch_alter_table("job_applications") as batch_op:
        batch_op.alter_column("status", existing_type=sa.String(length=20), nullable=False, server_default="Pending")
        batch_op.alter_column("updated_at", existing_type=sa.DateTime(timezone=True), nullable=False)
        batch_op.create_foreign_key(
            "fk_job_applications_status_updated_by",
            "users",
            ["status_updated_by"],
            ["id"],
            ondelete="SET NULL",
        )
        batch_op.drop_constraint("ck_job_applications_status", type_="check")
        batch_op.create_check_constraint(
            "ck_job_applications_status",
            "status IN ('Pending', 'Reviewing', 'Selected', 'Rejected')",
        )

    op.create_table(
        "application_status_history",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("application_id", sa.Integer(), nullable=False),
        sa.Column("status", sa.String(length=20), nullable=False),
        sa.Column("remarks", sa.Text(), nullable=True),
        sa.Column("changed_by", sa.Integer(), nullable=True),
        sa.Column("changed_at", sa.DateTime(timezone=True), nullable=False),
        sa.CheckConstraint(
            "status IN ('Pending', 'Reviewing', 'Selected', 'Rejected')",
            name="ck_application_status_history_status",
        ),
        sa.ForeignKeyConstraint(["application_id"], ["job_applications.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["changed_by"], ["users.id"], ondelete="SET NULL"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        "ix_application_status_history_application",
        "application_status_history",
        ["application_id", "changed_at"],
        unique=False,
    )

    op.execute(
        """
        INSERT INTO application_status_history
        (application_id, status, remarks, changed_by, changed_at)
        SELECT id, status, admin_remarks, status_updated_by,
               COALESCE(status_updated_at, submitted_at)
        FROM job_applications
        """
    )


def downgrade():
    op.drop_index("ix_application_status_history_application", table_name="application_status_history")
    op.drop_table("application_status_history")
    with op.batch_alter_table("job_applications") as batch_op:
        batch_op.drop_constraint("ck_job_applications_status", type_="check")
        batch_op.drop_constraint("fk_job_applications_status_updated_by", type_="foreignkey")
        batch_op.create_check_constraint(
            "ck_job_applications_status",
            "status IN ('submitted', 'withdrawn')",
        )
        batch_op.alter_column("status", existing_type=sa.String(length=20), nullable=False, server_default="submitted")
    op.execute("UPDATE job_applications SET status = 'submitted'")
    op.drop_column("job_applications", "updated_at")
    op.drop_column("job_applications", "status_updated_by")
    op.drop_column("job_applications", "status_updated_at")
    op.drop_column("job_applications", "admin_remarks")
