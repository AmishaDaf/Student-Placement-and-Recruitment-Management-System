from datetime import datetime, timezone

from sqlalchemy import CheckConstraint, Index, Numeric, String, Text
from sqlalchemy.orm import relationship

from app.extensions import db


class Job(db.Model):
    __tablename__ = "jobs"
    __table_args__ = (
        CheckConstraint("status IN ('active', 'inactive')", name="ck_jobs_status"),
        CheckConstraint("vacancies >= 0", name="ck_jobs_vacancies"),
        Index("ix_jobs_status_deadline", "status", "application_deadline"),
    )

    id = db.Column(db.Integer, primary_key=True)
    company_name = db.Column(String(200), nullable=False)
    job_title = db.Column(String(200), nullable=False)
    vacancies = db.Column(db.Integer, nullable=False, default=1)
    job_location = db.Column(String(200), nullable=False)
    salary_package = db.Column(String(100), nullable=True)
    job_description = db.Column(Text, nullable=False)
    job_responsibilities = db.Column(Text, nullable=True)
    required_education = db.Column(db.JSON, nullable=False, default=list)
    eligible_branches = db.Column(db.JSON, nullable=False, default=list)
    minimum_cgpa = db.Column(Numeric(4, 2), nullable=True)
    minimum_percentage = db.Column(Numeric(5, 2), nullable=True)
    must_have_skills = db.Column(db.JSON, nullable=False, default=list)
    good_to_have_skills = db.Column(db.JSON, nullable=False, default=list)
    industry = db.Column(String(120), nullable=True)
    department = db.Column(String(120), nullable=True)
    job_role = db.Column(String(120), nullable=True)
    employment_type = db.Column(String(50), nullable=False, default="Full Time")
    experience_required = db.Column(db.Boolean, nullable=False, default=False)
    application_deadline = db.Column(db.DateTime(timezone=True), nullable=False)
    status = db.Column(String(20), nullable=False, default="active")
    created_at = db.Column(db.DateTime(timezone=True), nullable=False, default=lambda: datetime.now(timezone.utc))
    updated_at = db.Column(
        db.DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )

    applications = relationship("JobApplication", back_populates="job", cascade="save-update, merge")
    eligibility_records = relationship("JobEligibility", back_populates="job", cascade="save-update, merge")
