from datetime import datetime, timezone

from sqlalchemy import ForeignKey, Index, String, Text, UniqueConstraint
from sqlalchemy.orm import relationship

from app.extensions import db


class JobEligibility(db.Model):
    __tablename__ = "job_eligibility"
    __table_args__ = (
        UniqueConstraint("job_id", "student_id", name="uq_job_eligibility_job_student"),
        Index("ix_job_eligibility_job_manual", "job_id", "manual_status"),
    )

    id = db.Column(db.Integer, primary_key=True)
    job_id = db.Column(db.Integer, ForeignKey("jobs.id", ondelete="CASCADE"), nullable=False)
    student_id = db.Column(db.Integer, ForeignKey("students.id", ondelete="CASCADE"), nullable=False)
    automatic_result = db.Column(db.Boolean, nullable=False)
    automatic_reasons = db.Column(db.JSON, nullable=False, default=list)
    manual_status = db.Column(String(20), nullable=True)
    manual_reason = db.Column(Text, nullable=True)
    reviewed_by = db.Column(db.Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    reviewed_at = db.Column(db.DateTime(timezone=True), nullable=True)
    updated_at = db.Column(
        db.DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )

    job = relationship("Job", back_populates="eligibility_records")
    student = relationship("Student")
