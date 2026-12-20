from app.extensions import db
from app.models.student import Student
from app.repositories.student_repository import get_pending_students, get_student_by_id
from app.utils.api_errors import ApiError


def list_pending_students() -> list[Student]:
    return get_pending_students()


def get_student_details(student_id: int) -> Student:
    student = get_student_by_id(student_id)
    if student is None:
        raise ApiError("Student registration was not found.", 404)
    return student


def set_approval_status(student_id: int, status: str) -> Student:
    student = get_student_details(student_id)
    if student.approval_status != "pending":
        raise ApiError("This registration has already been reviewed.", 409)
    student.approval_status = status
    db.session.commit()
    return student
