from datetime import datetime, timezone

from flask import Blueprint, jsonify, request
from flask_jwt_extended import get_jwt_identity  # type: ignore[import-not-found]
from sqlalchemy.exc import IntegrityError

from app.extensions import db
from app.middleware.authorization import role_required
from app.models.job import Job
from app.models.job_application import JobApplication
from app.models.job_eligibility import JobEligibility
from app.models.user import User
from app.models.student import Student
from app.models.application_status_history import ApplicationStatusHistory
from app.schemas.job_schema import (
    JobApplicationSchema,
    JobSchema,
    JobStatusSchema,
    ManualEligibilitySchema,
)
from app.services.eligibility_service import (
    get_or_calculate_eligibility,
    review_eligibility,
    serialize_eligibility,
)
from app.utils.api_errors import ApiError

job_blueprint = Blueprint("jobs", __name__, url_prefix="/api")
job_schema = JobSchema()
status_schema = JobStatusSchema()
manual_schema = ManualEligibilitySchema()
application_schema = JobApplicationSchema()


def _json_required():
    if not request.is_json:
        raise ApiError("Request body must be valid JSON.", 400)
    return request.get_json()


def get_current_user() -> User:
    try:
        user_id = int(get_jwt_identity())
    except (TypeError, ValueError):
        raise ApiError("Authentication token is invalid.", 401)
    user = db.session.get(User, user_id)
    if user is None or not user.is_active:
        raise ApiError("Authentication is no longer valid.", 401)
    return user


def get_current_student():
    user = get_current_user()
    if user.role != "student":
        raise ApiError("Student authentication is required.", 403)
    if user.student is None or user.student.approval_status != "approved":
        raise ApiError("Student registration is not approved.", 403)
    return user.student


def serialize_job(job: Job) -> dict:
    return {
        "id": job.id,
        "company_name": job.company_name,
        "job_title": job.job_title,
        "vacancies": job.vacancies,
        "job_location": job.job_location,
        "salary_package": job.salary_package,
        "job_description": job.job_description,
        "job_responsibilities": job.job_responsibilities,
        "required_education": job.required_education,
        "eligible_branches": job.eligible_branches,
        "minimum_cgpa": str(job.minimum_cgpa) if job.minimum_cgpa is not None else None,
        "minimum_percentage": str(job.minimum_percentage) if job.minimum_percentage is not None else None,
        "must_have_skills": job.must_have_skills,
        "good_to_have_skills": job.good_to_have_skills,
        "industry": job.industry,
        "department": job.department,
        "job_role": job.job_role,
        "employment_type": job.employment_type,
        "experience_required": job.experience_required,
        "application_deadline": job.application_deadline.isoformat(),
        "status": job.status,
        "created_at": job.created_at.isoformat(),
        "updated_at": job.updated_at.isoformat(),
    }


@job_blueprint.post("/admin/jobs")
@role_required("admin")
def create_job():
    data = job_schema.load(_json_required())
    deadline = data["application_deadline"]
    if deadline.tzinfo is not None:
        deadline = deadline.astimezone(timezone.utc).replace(tzinfo=None)
    data["application_deadline"] = deadline
    job = Job(**data)
    db.session.add(job)
    try:
        db.session.commit()
    except IntegrityError as error:
        db.session.rollback()
        raise ApiError("Could not create the job.", 409) from error
    return jsonify({"message": "Job created.", "data": {"job": serialize_job(job)}}), 201


@job_blueprint.get("/admin/jobs")
@role_required("admin")
def admin_list_jobs():
    jobs = Job.query.order_by(Job.created_at.desc()).all()
    return jsonify({"message": "Jobs retrieved.", "data": {"jobs": [serialize_job(job) for job in jobs]}})


@job_blueprint.get("/admin/jobs/<int:job_id>")
@role_required("admin")
def admin_job_details(job_id: int):
    job = db.session.get(Job, job_id)
    if job is None:
        raise ApiError("Job was not found.", 404)
    return jsonify({"message": "Job retrieved.", "data": {"job": serialize_job(job)}})


@job_blueprint.put("/admin/jobs/<int:job_id>")
@role_required("admin")
def update_job(job_id: int):
    job = db.session.get(Job, job_id)
    if job is None:
        raise ApiError("Job was not found.", 404)
    data = job_schema.load(_json_required())
    deadline = data["application_deadline"]
    if deadline.tzinfo is not None:
        deadline = deadline.astimezone(timezone.utc).replace(tzinfo=None)
    data["application_deadline"] = deadline
    for key, value in data.items():
        setattr(job, key, value)
    db.session.commit()
    return jsonify({"message": "Job updated.", "data": {"job": serialize_job(job)}})


@job_blueprint.patch("/admin/jobs/<int:job_id>/status")
@role_required("admin")
def update_job_status(job_id: int):
    job = db.session.get(Job, job_id)
    if job is None:
        raise ApiError("Job was not found.", 404)
    data = status_schema.load(_json_required())
    job.status = data["status"]
    db.session.commit()
    return jsonify({"message": f"Job {job.status}.", "data": {"job": serialize_job(job)}})


@job_blueprint.delete("/admin/jobs/<int:job_id>")
@role_required("admin")
def delete_job(job_id: int):
    job = db.session.get(Job, job_id)
    if job is None:
        raise ApiError("Job was not found.", 404)
    if job.applications:
        raise ApiError(
            "Job cannot be deleted because applications exist. Deactivate the job instead.",
            409,
        )
    db.session.delete(job)
    db.session.commit()
    return jsonify({"message": "Job deleted.", "data": {"job_id": job_id}})


@job_blueprint.get("/student/jobs")
@role_required("student")
def student_list_jobs():
    student = get_current_student()
    now = datetime.now(timezone.utc).replace(tzinfo=None)
    jobs = (
        Job.query.filter(Job.status == "active", Job.application_deadline >= now)
        .order_by(Job.application_deadline.asc())
        .all()
    )
    return jsonify(
        {
            "message": "Active jobs retrieved.",
            "data": {
                "jobs": [
                    {
                        **serialize_job(job),
                        "eligibility": serialize_eligibility(
                            get_or_calculate_eligibility(student, job)
                        ),
                        "already_applied": JobApplication.query.filter_by(
                            job_id=job.id,
                            student_id=student.id,
                        ).first()
                        is not None,
                    }
                    for job in jobs
                ]
            },
        }
    )


@job_blueprint.get("/student/jobs/<int:job_id>")
@role_required("student")
def student_job_details(job_id: int):
    student = get_current_student()
    job = db.session.get(Job, job_id)
    if job is None:
        raise ApiError("Job was not found.", 404)
    if job.status != "active":
        raise ApiError("This job is inactive.", 404)
    if job.application_deadline.replace(tzinfo=timezone.utc) < datetime.now(timezone.utc):
        raise ApiError("The application deadline has passed.", 410)
    eligibility = get_or_calculate_eligibility(student, job)
    application = JobApplication.query.filter_by(job_id=job.id, student_id=student.id).first()
    return jsonify(
        {
            "message": "Job details retrieved.",
            "data": {
                "job": serialize_job(job),
                "eligibility": serialize_eligibility(eligibility),
                "already_applied": application is not None,
                "application": (
                    {
                        "id": application.id,
                        "status": application.status,
                        "submitted_at": application.submitted_at.isoformat(),
                        "admin_remarks": application.admin_remarks,
                        "status_updated_at": application.status_updated_at.isoformat() if application.status_updated_at else None,
                    }
                    if application
                    else None
                ),
            },
        }
    )


@job_blueprint.get("/student/jobs/<int:job_id>/eligibility")
@role_required("student")
def student_eligibility(job_id: int):
    student = get_current_student()
    job = db.session.get(Job, job_id)
    if job is None:
        raise ApiError("Job was not found.", 404)
    eligibility = get_or_calculate_eligibility(student, job)
    return jsonify(
        {
            "message": "Eligibility calculated.",
            "data": {"eligibility": serialize_eligibility(eligibility)},
        }
    )


@job_blueprint.post("/student/jobs/<int:job_id>/applications")
@role_required("student")
def apply_for_job(job_id: int):
    student = get_current_student()
    job = db.session.get(Job, job_id)
    if job is None:
        raise ApiError("Job was not found.", 404)
    if job.status != "active":
        raise ApiError("This job is not active.", 409)
    deadline = job.application_deadline
    if deadline.tzinfo is None:
        deadline = deadline.replace(tzinfo=timezone.utc)
    if deadline < datetime.now(timezone.utc):
        raise ApiError("The application deadline has passed.", 410)

    eligibility = get_or_calculate_eligibility(student, job)
    eligibility_data = serialize_eligibility(eligibility)
    if not eligibility_data["final_result"]:
        raise ApiError(
            "Student is not eligible for this job.",
            403,
            {"eligibility": eligibility_data},
        )
    if JobApplication.query.filter_by(job_id=job.id, student_id=student.id).first():
        raise ApiError("You have already applied for this job.", 409)

    data = application_schema.load(_json_required())
    application = JobApplication(
        job_id=job.id,
        student_id=student.id,
        status="Pending",
        status_updated_at=datetime.now(timezone.utc),
        **data,
    )
    db.session.add(application)
    try:
        db.session.commit()
        db.session.refresh(application)
        db.session.add(
            ApplicationStatusHistory(
                application_id=application.id,
                status="Pending",
                remarks=None,
                changed_by=None,
                changed_at=application.status_updated_at,
            )
        )
        db.session.commit()
    except IntegrityError as error:
        db.session.rollback()
        raise ApiError("You have already applied for this job.", 409) from error
    return jsonify(
        {
            "message": "Application submitted successfully.",
            "data": {
                "application": {
                    "id": application.id,
                    "job_id": application.job_id,
                    "candidate_type": application.candidate_type,
                    "willing_to_relocate": application.willing_to_relocate,
                    "worked_technologies": application.worked_technologies,
                    "work_experience_details": application.work_experience_details,
                    "additional_information": application.additional_information,
                    "status": application.status,
                    "submitted_at": application.submitted_at.isoformat(),
                    "admin_remarks": application.admin_remarks,
                    "status_updated_at": application.status_updated_at.isoformat() if application.status_updated_at else None,
                }
            },
        }
    ), 201


@job_blueprint.get("/student/applications")
@role_required("student")
def student_applications():
    student = get_current_student()
    applications = (
        JobApplication.query.filter_by(student_id=student.id)
        .order_by(JobApplication.submitted_at.desc())
        .all()
    )
    return jsonify(
        {
            "message": "Applications retrieved.",
            "data": {
                "applications": [
                    {
                        "id": application.id,
                        "job": serialize_job(application.job),
                        "candidate_type": application.candidate_type,
                        "willing_to_relocate": application.willing_to_relocate,
                        "worked_technologies": application.worked_technologies,
                        "work_experience_details": application.work_experience_details,
                        "additional_information": application.additional_information,
                        "status": application.status,
                        "submitted_at": application.submitted_at.isoformat(),
                    }
                    for application in applications
                ]
            },
        }
    )


@job_blueprint.get("/student/applications/<int:application_id>")
@role_required("student")
def student_application_details(application_id: int):
    student = get_current_student()
    application = db.session.get(JobApplication, application_id)
    if application is None or application.student_id != student.id:
        raise ApiError("Application was not found.", 404)
    return jsonify(
        {
            "message": "Application retrieved.",
            "data": {
                "application": {
                    "id": application.id,
                    "job": serialize_job(application.job),
                    "candidate_type": application.candidate_type,
                    "willing_to_relocate": application.willing_to_relocate,
                    "worked_technologies": application.worked_technologies,
                    "work_experience_details": application.work_experience_details,
                    "additional_information": application.additional_information,
                    "status": application.status,
                    "submitted_at": application.submitted_at.isoformat(),
                }
            },
        }
    )


@job_blueprint.get("/admin/jobs/<int:job_id>/eligibility")
@role_required("admin")
def admin_job_eligibility(job_id: int):
    job = db.session.get(Job, job_id)
    if job is None:
        raise ApiError("Job was not found.", 404)
    approved_students = Student.query.filter_by(approval_status="approved").all()
    records = []
    for student in approved_students:
        record = get_or_calculate_eligibility(student, job)
        records.append(
            {
                "student_id": student.id,
                "name": f"{student.first_name} {student.last_name}".strip(),
                "registration_number": student.registration_number,
                "email": student.user.email,
                "technical_skills": student.technical_skills,
                "education": [
                    {
                        "category": education.category,
                        "institution": education.institution,
                        "qualification_details": education.qualification_details,
                        "percentage": str(education.percentage) if education.percentage is not None else None,
                        "cgpa": str(education.cgpa) if education.cgpa is not None else None,
                    }
                    for education in student.education_records
                ],
                "eligibility": serialize_eligibility(record),
            }
        )
    return jsonify(
        {
            "message": "Student eligibility records retrieved.",
            "data": {"students": records},
        }
    )


@job_blueprint.put("/admin/jobs/<int:job_id>/eligibility/<int:student_id>")
@role_required("admin")
def manual_eligibility(job_id: int, student_id: int):
    job = db.session.get(Job, job_id)
    if job is None:
        raise ApiError("Job was not found.", 404)
    student = db.session.get(Student, student_id)
    if student is None:
        raise ApiError("Student was not found.", 404)
    data = manual_schema.load(_json_required())
    admin = get_current_user()
    record = review_eligibility(
        job,
        student,
        admin,
        data["manual_status"],
        data["manual_reason"],
    )
    return jsonify(
        {
            "message": "Manual eligibility decision saved.",
            "data": {"eligibility": serialize_eligibility(record)},
        }
    )
