from datetime import datetime, timezone
from pathlib import Path

from flask import Blueprint, jsonify, request, send_file
from flask_jwt_extended import get_jwt_identity

from app.extensions import db
from app.middleware.authorization import role_required
from app.models.user import User
from app.schemas.profile_schema import (
    EducationSchema,
    ProfileUpdateSchema,
    SkillAndPreferenceSchema,
)
from app.schemas.student_schema import EducationOutputSchema, StudentOutputSchema
from app.services.profile_service import (
    add_education,
    calculate_profile_completion,
    delete_education,
    update_education,
    update_profile,
    update_skills_and_preferences,
)
from app.utils.api_errors import ApiError
from app.utils.resume_utils import save_resume, validate_resume
from app.models.job import Job
from app.models.job_application import JobApplication
from datetime import datetime

student_blueprint = Blueprint("student", __name__, url_prefix="/api/students")
profile_update_schema = ProfileUpdateSchema()
education_schema = EducationSchema()
skills_schema = SkillAndPreferenceSchema()
student_output_schema = StudentOutputSchema()
education_output_schema = EducationOutputSchema()


def current_approved_student() -> object:
    try:
        user_id = int(get_jwt_identity())
    except (TypeError, ValueError):
        raise ApiError("Authentication token is invalid.", 401)
    user = db.session.get(User, user_id)
    if user is None or not user.is_active or user.role != "student":
        raise ApiError("Authentication is not valid for a student.", 403)
    if user.student is None or user.student.approval_status != "approved":
        raise ApiError("Student registration is not approved.", 403)
    return user.student


def serialize_profile(student):
    data = student_output_schema.dump(student)
    data["profile_completion_percentage"] = calculate_profile_completion(student)
    data["resume"] = (
        {
            "filename": student.resume_filename,
            "mime_type": student.resume_mime_type,
            "size_bytes": student.resume_size_bytes,
            "uploaded_at": student.resume_uploaded_at.isoformat() if student.resume_uploaded_at else None,
        }
        if student.resume_path
        else None
    )
    return data


@student_blueprint.get("/me/profile")
@role_required("student")
def get_profile():
    student = current_approved_student()
    return jsonify(
        {
            "message": "Student profile retrieved.",
            "data": {"student": serialize_profile(student)},
        }
    )


@student_blueprint.put("/me/profile")
@role_required("student")
def put_profile():
    if not request.is_json:
        raise ApiError("Request body must be valid JSON.", 400)
    student = current_approved_student()
    data = profile_update_schema.load(request.get_json())
    student = update_profile(student, data)
    return jsonify(
        {
            "message": "Student profile updated.",
            "data": {"student": serialize_profile(student)},
        }
    )


@student_blueprint.put("/me/skills-and-preferences")
@role_required("student")
def put_skills_and_preferences():
    if not request.is_json:
        raise ApiError("Request body must be valid JSON.", 400)
    student = current_approved_student()
    data = skills_schema.load(request.get_json())
    student = update_skills_and_preferences(student, data)
    return jsonify(
        {
            "message": "Skills and preferences updated.",
            "data": {
                "technical_skills": student.technical_skills,
                "soft_skills": student.soft_skills,
                "hobbies": student.hobbies,
                "interests": student.interests,
                "preferred_job_positions": student.preferred_job_positions,
                "preferred_job_locations": student.preferred_job_locations,
                "profile_completion_percentage": calculate_profile_completion(student),
            },
        }
    )


@student_blueprint.get("/me/education")
@role_required("student")
def get_education():
    student = current_approved_student()
    return jsonify(
        {
            "message": "Education records retrieved.",
            "data": {
                "education": [
                    education_output_schema.dump(record)
                    for record in student.education_records
                ]
            },
        }
    )


@student_blueprint.post("/me/education")
@role_required("student")
def post_education():
    if not request.is_json:
        raise ApiError("Request body must be valid JSON.", 400)
    student = current_approved_student()
    data = education_schema.load(request.get_json())
    record = add_education(student, data)
    db.session.refresh(student)
    return jsonify(
        {
            "message": "Education record added.",
            "data": {
                "education": education_output_schema.dump(record),
                "profile_completion_percentage": calculate_profile_completion(student),
            },
        }
    ), 201


@student_blueprint.put("/me/education/<int:education_id>")
@role_required("student")
def put_education(education_id: int):
    if not request.is_json:
        raise ApiError("Request body must be valid JSON.", 400)
    student = current_approved_student()
    data = education_schema.load(request.get_json())
    record = update_education(student, education_id, data)
    db.session.refresh(student)
    return jsonify(
        {
            "message": "Education record updated.",
            "data": {
                "education": education_output_schema.dump(record),
                "profile_completion_percentage": calculate_profile_completion(student),
            },
        }
    )


@student_blueprint.delete("/me/education/<int:education_id>")
@role_required("student")
def delete_education_record(education_id: int):
    student = current_approved_student()
    delete_education(student, education_id)
    db.session.refresh(student)
    return jsonify(
        {
            "message": "Education record deleted.",
            "data": {
                "profile_completion_percentage": calculate_profile_completion(student),
            },
        }
    )


@student_blueprint.post("/me/resume")
@role_required("student")
def upload_resume():
    student = current_approved_student()
    file_storage = request.files.get("resume")
    try:
        contents, _original_name = validate_resume(file_storage)
    except ValueError as error:
        raise ApiError(str(error), 400) from error

    unique_name, absolute_path = save_resume(contents, student.id)
    previous_path = student.resume_path
    student.resume_filename = unique_name
    student.resume_path = absolute_path
    student.resume_mime_type = "application/pdf"
    student.resume_size_bytes = len(contents)
    student.resume_uploaded_at = datetime.now(timezone.utc)
    try:
        db.session.commit()
    except Exception:
        db.session.rollback()
        Path(absolute_path).unlink(missing_ok=True)
        raise
    if previous_path:
        Path(previous_path).unlink(missing_ok=True)
    return jsonify(
        {
            "message": "Resume uploaded successfully.",
            "data": {
                "resume": serialize_profile(student)["resume"],
                "profile_completion_percentage": calculate_profile_completion(student),
            },
        }
    ), 201


@student_blueprint.get("/me/resume")
@role_required("student")
def get_resume_metadata():
    student = current_approved_student()
    if not student.resume_path:
        raise ApiError("No resume has been uploaded.", 404)
    return jsonify(
        {
            "message": "Resume information retrieved.",
            "data": {"resume": serialize_profile(student)["resume"]},
        }
    )


@student_blueprint.get("/me/resume/download")
@role_required("student")
def download_resume():
    student = current_approved_student()
    if not student.resume_path:
        raise ApiError("No resume has been uploaded.", 404)
    resume_path = Path(student.resume_path)
    if not resume_path.is_file():
        raise ApiError("The stored resume is unavailable.", 404)
    return send_file(
        resume_path,
        mimetype="application/pdf",
        as_attachment=True,
        download_name=f"{student.registration_number}_resume.pdf",
    )


@student_blueprint.get("/me/profile-completion")
@role_required("student")
def get_profile_completion():
    student = current_approved_student()
    return jsonify(
        {
            "message": "Profile completion calculated.",
            "data": {
                "profile_completion_percentage": calculate_profile_completion(student),
            },
        }
    )


@student_blueprint.get("/me/dashboard")
@role_required("student")
def get_dashboard():
    student = current_approved_student()
    now = datetime.now(timezone.utc).replace(tzinfo=None)
    available_jobs = (
        Job.query.filter(
            Job.status == "active",
            Job.application_deadline >= now,
        ).count()
    )
    company_names = {
        application.job.company_name
        for application in JobApplication.query.filter_by(
            student_id=student.id,
            status="submitted",
        ).all()
    }
    companies_applied = len(company_names)
    applications = JobApplication.query.filter_by(student_id=student.id).all()
    application_counts = {
        "total": len(applications),
        "pending": sum(application.status == "Pending" for application in applications),
        "reviewing": sum(application.status == "Reviewing" for application in applications),
        "selected": sum(application.status == "Selected" for application in applications),
        "rejected": sum(application.status == "Rejected" for application in applications),
    }
    return jsonify(
        {
            "message": "Student dashboard retrieved.",
            "data": {
                "student": {
                    "id": student.id,
                    "name": f"{student.first_name} {student.last_name}".strip(),
                    "email": student.user.email,
                    "registration_number": student.registration_number,
                    "location": student.location,
                },
                "profile_completion_percentage": calculate_profile_completion(student),
                "available_jobs": available_jobs,
                "companies_applied": companies_applied,
                "application_statistics": application_counts,
                "job_application_data_available": True,
            },
        }
    )
