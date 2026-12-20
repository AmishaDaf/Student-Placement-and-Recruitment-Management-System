import logging

from sqlalchemy.exc import IntegrityError, SQLAlchemyError

from app.extensions import db
from app.models.student import Student
from app.models.student_education import StudentEducation
from app.models.user import User
from app.repositories.student_repository import get_student_by_registration_number
from app.repositories.user_repository import get_user_by_email
from app.utils.api_errors import ApiError
from app.utils.password_utils import hash_password, verify_password
from app.utils.token_utils import create_auth_token


def register_student(data: dict) -> Student:
    if get_user_by_email(data["email"]):
        raise ApiError("An account with this email already exists.", 409)
    if get_student_by_registration_number(data["registration_number"]):
        raise ApiError("This registration number is already in use.", 409)

    user = User(
        email=data["email"],
        password_hash=hash_password(data["password"]),
        role="student",
        is_active=True,
    )
    student_data = {
        key: data[key]
        for key in (
            "registration_number",
            "first_name",
            "last_name",
            "date_of_birth",
            "location",
            "contact_number",
            "experience_type",
            "technical_skills",
            "soft_skills",
            "hobbies",
            "interests",
            "preferred_job_positions",
            "preferred_job_locations",
        )
    }
    student = Student(**student_data, approval_status="pending")
    user.student = student
    student.education_records = [
        StudentEducation(**education) for education in data["education"]
    ]
    db.session.add(user)
    try:
        db.session.commit()
    except IntegrityError as error:
        db.session.rollback()
        raise ApiError("Email or registration number is already in use.", 409) from error
    except SQLAlchemyError as error:
        db.session.rollback()
        logging.getLogger(__name__).exception("Student registration database operation failed.")
        raise ApiError("Database operation failed. Please try again.", 500) from error
    return student


def authenticate(email: str, password: str, required_role: str) -> tuple[User, str]:
    user = get_user_by_email(email)
    if (
        user is None
        or user.role != required_role
        or not user.is_active
        or not verify_password(password, user.password_hash)
    ):
        raise ApiError("Invalid email or password.", 401)
    if required_role == "student":
        if user.student is None or user.student.approval_status != "approved":
            raise ApiError("Student registration is pending approval or has been rejected.", 403)
    return user, create_auth_token(user.id, user.role)
