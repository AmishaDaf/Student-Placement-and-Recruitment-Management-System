from datetime import datetime, timezone

from sqlalchemy import CheckConstraint, Index, String
from sqlalchemy.orm import relationship

from app.extensions import db


class User(db.Model):
    __tablename__ = "users"
    __table_args__ = (
        CheckConstraint("role IN ('student', 'admin')", name="ck_users_role"),
        Index("ix_users_role_active", "role", "is_active"),
    )

    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(String(254), nullable=False, unique=True, index=True)
    password_hash = db.Column(String(60), nullable=False)
    role = db.Column(String(20), nullable=False)
    is_active = db.Column(db.Boolean, nullable=False, default=True)
    created_at = db.Column(db.DateTime(timezone=True), nullable=False, default=lambda: datetime.now(timezone.utc))
    updated_at = db.Column(
        db.DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )

    student = relationship("Student", back_populates="user", uselist=False, cascade="all, delete-orphan")
