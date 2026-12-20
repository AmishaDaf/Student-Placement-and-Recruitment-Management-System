from sqlalchemy import CheckConstraint, ForeignKey, Index, Numeric, String, Text
from sqlalchemy.orm import relationship

from app.extensions import db


class StudentEducation(db.Model):
    __tablename__ = "student_education"
    __table_args__ = (
        CheckConstraint(
            "category IN ('10th', '12th', 'Graduation', 'Post Graduation', 'Other')",
            name="ck_student_education_category",
        ),
        CheckConstraint(
            "percentage IS NOT NULL OR cgpa IS NOT NULL",
            name="ck_student_education_score_present",
        ),
        Index("ix_student_education_student_category", "student_id", "category"),
    )

    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(
        db.Integer,
        ForeignKey("students.id", ondelete="CASCADE"),
        nullable=False,
    )
    category = db.Column(String(32), nullable=False)
    institution = db.Column(String(200), nullable=False)
    board_university = db.Column(String(200), nullable=False)
    passing_year = db.Column(db.SmallInteger, nullable=False)
    percentage = db.Column(Numeric(5, 2), nullable=True)
    cgpa = db.Column(Numeric(5, 2), nullable=True)
    qualification_details = db.Column(Text, nullable=True)

    student = relationship("Student", back_populates="education_records")
