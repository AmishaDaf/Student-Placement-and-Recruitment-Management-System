from datetime import datetime, timezone

from sqlalchemy import CheckConstraint, ForeignKey, Index, String, Text, UniqueConstraint
from sqlalchemy.orm import relationship

from app.extensions import db


class JobApplication(db.Model):
    __tablename__ = "job_applications"
    __table_args__ = (
        UniqueConstraint("job_id", "student_id", name="uq_job_applications_job_student"),
        CheckConstraint(
            "status IN ('Pending', 'Reviewing', 'Selected', 'Rejected')",
            name="ck_job_applications_status",
        ),
        Index("ix_job_applications_student_submitted", "student_id", "submitted_at"),
    )

    id = db.Column(db.Integer, primary_key=True)
    job_id = db.Column(db.Integer, ForeignKey("jobs.id", ondelete="RESTRICT"), nullable=False)
    student_id = db.Column(db.Integer, ForeignKey("students.id", ondelete="CASCADE"), nullable=False)
    candidate_type = db.Column(String(20), nullable=False)
    willing_to_relocate = db.Column(db.Boolean, nullable=False)
    worked_technologies = db.Column(db.JSON, nullable=False, default=list)
    work_experience_details = db.Column(Text, nullable=True)
    additional_information = db.Column(Text, nullable=True)
    status = db.Column(String(20), nullable=False, default="Pending")
    admin_remarks = db.Column(Text, nullable=True)
    status_updated_at = db.Column(db.DateTime(timezone=True), nullable=True)
    status_updated_by = db.Column(db.Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    updated_at = db.Column(
        db.DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )
    submitted_at = db.Column(db.DateTime(timezone=True), nullable=False, default=lambda: datetime.now(timezone.utc))

    job = relationship("Job", back_populates="applications")
    student = relationship("Student")
