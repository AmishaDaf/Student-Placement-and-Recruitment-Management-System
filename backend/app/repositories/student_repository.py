from app.models.student import Student


def get_student_by_registration_number(registration_number: str) -> Student | None:
    return Student.query.filter_by(registration_number=registration_number).first()


def get_student_by_id(student_id: int) -> Student | None:
    return Student.query.filter_by(id=student_id).first()


def get_pending_students() -> list[Student]:
    return (
        Student.query.filter_by(approval_status="pending")
        .order_by(Student.created_at.asc(), Student.id.asc())
        .all()
    )
