from app.extensions import db
from app.models.student import Student
from app.models.student_education import StudentEducation
from app.utils.api_errors import ApiError


def update_profile(student: Student, data: dict) -> Student:
    for field in (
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
    ):
        setattr(student, field, data[field])
    db.session.commit()
    return student


def update_skills_and_preferences(student: Student, data: dict) -> Student:
    for field in (
        "technical_skills",
        "soft_skills",
        "hobbies",
        "interests",
        "preferred_job_positions",
        "preferred_job_locations",
    ):
        setattr(student, field, data[field])
    db.session.commit()
    return student


def add_education(student: Student, data: dict) -> StudentEducation:
    record = StudentEducation(student_id=student.id, **data)
    db.session.add(record)
    db.session.commit()
    return record


def update_education(student: Student, education_id: int, data: dict) -> StudentEducation:
    record = db.session.get(StudentEducation, education_id)
    if record is None or record.student_id != student.id:
        raise ApiError("Education record was not found.", 404)
    for field, value in data.items():
        setattr(record, field, value)
    db.session.commit()
    return record


def delete_education(student: Student, education_id: int) -> None:
    record = db.session.get(StudentEducation, education_id)
    if record is None or record.student_id != student.id:
        raise ApiError("Education record was not found.", 404)
    db.session.delete(record)
    db.session.commit()


def calculate_profile_completion(student: Student) -> int:
    score = 0

    personal_fields = (
        student.first_name,
        student.last_name,
        student.date_of_birth,
        student.location,
        student.contact_number,
        student.experience_type,
    )
    if all(personal_fields):
        score += 30

    if student.education_records:
        score += 20
    if student.technical_skills:
        score += 15
    if student.soft_skills:
        score += 10
    if student.hobbies or student.interests:
        score += 10
    if student.preferred_job_positions or student.preferred_job_locations:
        score += 10
    if student.resume_path:
        score += 5
    return min(score, 100)
