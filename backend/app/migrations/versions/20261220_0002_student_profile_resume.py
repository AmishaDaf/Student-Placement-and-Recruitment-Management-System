"""Add resume metadata to students."""

from alembic import op
import sqlalchemy as sa


revision = "20261220_0002"
down_revision = "20261219_0001"
branch_labels = None
depends_on = None


def upgrade():
    op.add_column("students", sa.Column("resume_filename", sa.String(length=255), nullable=True))
    op.add_column("students", sa.Column("resume_path", sa.String(length=500), nullable=True))
    op.add_column("students", sa.Column("resume_mime_type", sa.String(length=100), nullable=True))
    op.add_column("students", sa.Column("resume_size_bytes", sa.Integer(), nullable=True))
    op.add_column("students", sa.Column("resume_uploaded_at", sa.DateTime(timezone=True), nullable=True))


def downgrade():
    op.drop_column("students", "resume_uploaded_at")
    op.drop_column("students", "resume_size_bytes")
    op.drop_column("students", "resume_mime_type")
    op.drop_column("students", "resume_path")
    op.drop_column("students", "resume_filename")
