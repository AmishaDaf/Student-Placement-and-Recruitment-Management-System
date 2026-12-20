from datetime import datetime, timezone

from sqlalchemy import CheckConstraint, ForeignKey, Index, String, Text
from sqlalchemy.orm import relationship

from app.extensions import db


class ApplicationStatusHistory(db.Model):
    __tablename__ = "application_status_history"
    __table_args__ = (
        CheckConstraint(
            "status IN ('Pending', 'Reviewing', 'Selected', 'Rejected')",
            name="ck_application_status_history_status",
        ),
        Index("ix_application_status_history_application", "application_id", "changed_at"),
    )

    id = db.Column(db.Integer, primary_key=True)
    application_id = db.Column(
        db.Integer,
        ForeignKey("job_applications.id", ondelete="CASCADE"),
        nullable=False,
    )
    status = db.Column(String(20), nullable=False)
    remarks = db.Column(Text, nullable=True)
    changed_by = db.Column(db.Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    changed_at = db.Column(
        db.DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
    )

    application = relationship("JobApplication", backref="status_history")
