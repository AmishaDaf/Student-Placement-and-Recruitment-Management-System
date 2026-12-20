from datetime import datetime, timezone

from sqlalchemy import CheckConstraint, ForeignKey, Index, String
from sqlalchemy.orm import relationship

from app.extensions import db


class Student(db.Model):
    __tablename__ = "students"
    __table_args__ = (
        CheckConstraint(
            "approval_status IN ('pending', 'approved', 'rejected')",
            name="ck_students_approval_status",
        ),
        Index("ix_students_approval_created", "approval_status", "created_at"),
    )

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(
        db.Integer,
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        unique=True,
    )
    registration_number = db.Column(String(64), nullable=False, unique=True, index=True)
    first_name = db.Column(String(100), nullable=False)
    last_name = db.Column(String(100), nullable=False)
    date_of_birth = db.Column(db.Date, nullable=False)
    location = db.Column(String(160), nullable=False)
    contact_number = db.Column(String(32), nullable=False)
    experience_type = db.Column(String(80), nullable=False)
    technical_skills = db.Column(db.JSON, nullable=False, default=list)
    soft_skills = db.Column(db.JSON, nullable=False, default=list)
    hobbies = db.Column(db.JSON, nullable=False, default=list)
    interests = db.Column(db.JSON, nullable=False, default=list)
    preferred_job_positions = db.Column(db.JSON, nullable=False, default=list)
    preferred_job_locations = db.Column(db.JSON, nullable=False, default=list)
    resume_filename = db.Column(String(255), nullable=True)
    resume_path = db.Column(String(500), nullable=True)
    resume_mime_type = db.Column(String(100), nullable=True)
    resume_size_bytes = db.Column(db.Integer, nullable=True)
    resume_uploaded_at = db.Column(db.DateTime(timezone=True), nullable=True)
    approval_status = db.Column(String(20), nullable=False, default="pending")
    created_at = db.Column(db.DateTime(timezone=True), nullable=False, default=lambda: datetime.now(timezone.utc))
    updated_at = db.Column(
        db.DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )

    user = relationship("User", back_populates="student")
    education_records = relationship(
        "StudentEducation",
        back_populates="student",
        cascade="all, delete-orphan",
        order_by="StudentEducation.id",
    )
