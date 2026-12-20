from datetime import datetime, timezone
from pathlib import Path

from flask import Blueprint, jsonify, request, send_file

from app.extensions import db
from app.middleware.authorization import role_required
from app.models.application_status_history import ApplicationStatusHistory
from app.models.job_application import JobApplication
from app.models.job import Job
from app.models.student import Student
from app.models.user import User
from app.schemas.application_schema import ApplicationStatusSchema
from app.services.eligibility_service import (
    get_or_calculate_eligibility,
    serialize_eligibility,
)
from app.utils.api_errors import ApiError
from app.controllers.job_controller import get_current_student, get_current_user, serialize_job

application_blueprint = Blueprint("applications", __name__, url_prefix="/api")
status_schema = ApplicationStatusSchema()


def _json_required():
    if not request.is_json:
        raise ApiError("Request body must be valid JSON.", 400)
    return request.get_json()


def serialize_history(application):
    return [
        {
            "id": item.id,
            "status": item.status,
            "remarks": item.remarks,
            "changed_by": item.changed_by,
            "changed_at": item.changed_at.isoformat(),
        }
        for item in sorted(application.status_history, key=lambda row: row.changed_at)
    ]


def serialize_application(application):
    student = application.student
    eligibility_record = get_or_calculate_eligibility(student, application.job)
    return {
        "id": application.id,
        "status": application.status,
        "submitted_at": application.submitted_at.isoformat(),
        "status_updated_at": application.status_updated_at.isoformat() if application.status_updated_at else None,
        "admin_remarks": application.admin_remarks,
        "candidate_type": application.candidate_type,
        "willing_to_relocate": application.willing_to_relocate,
        "worked_technologies": application.worked_technologies,
        "work_experience_details": application.work_experience_details,
        "additional_information": application.additional_information,
        "job": serialize_job(application.job),
        "student": {
            "id": student.id,
            "name": f"{student.first_name} {student.last_name}".strip(),
            "registration_number": student.registration_number,
            "email": student.user.email,
            "location": student.location,
            "contact_number": student.contact_number,
            "technical_skills": student.technical_skills,
            "soft_skills": student.soft_skills,
            "education": [
                {
                    "id": record.id,
                    "category": record.category,
                    "institution": record.institution,
                    "board_university": record.board_university,
                    "passing_year": record.passing_year,
                    "percentage": str(record.percentage) if record.percentage is not None else None,
                    "cgpa": str(record.cgpa) if record.cgpa is not None else None,
                    "qualification_details": record.qualification_details,
                }
                for record in student.education_records
            ],
            "resume": (
                {
                    "filename": student.resume_filename,
                    "size_bytes": student.resume_size_bytes,
                    "uploaded_at": student.resume_uploaded_at.isoformat() if student.resume_uploaded_at else None,
                }
                if student.resume_path
                else None
            ),
        },
        "eligibility": serialize_eligibility(eligibility_record),
        "status_history": serialize_history(application),
    }


@application_blueprint.get("/admin/applications")
@role_required("admin")
def admin_applications():
    query = JobApplication.query
    job_id = request.args.get("job_id", type=int)
    status = request.args.get("status")
    company = request.args.get("company", "").strip()
    search = request.args.get("search", "").strip()

    if job_id:
        query = query.filter(JobApplication.job_id == job_id)
    if status:
        if status not in {"Pending", "Reviewing", "Selected", "Rejected"}:
            raise ApiError("Invalid application status.", 400)
        query = query.filter(JobApplication.status == status)
    if company:
        query = query.join(JobApplication.job).filter(
            Job.company_name.ilike(f"%{company}%")
        )
    if search:
        like = f"%{search}%"
        query = query.join(JobApplication.student).filter(
            db.or_(
                Student.first_name.ilike(like),
                Student.last_name.ilike(like),
                Student.registration_number.ilike(like),
                db.func.concat(Student.first_name, " ", Student.last_name).ilike(like),
            )
        )

    applications = query.order_by(JobApplication.submitted_at.desc()).all()
    return jsonify(
        {
            "message": "Applications retrieved.",
            "data": {"applications": [serialize_application(application) for application in applications]},
        }
    )


@application_blueprint.get("/admin/applications/<int:application_id>")
@role_required("admin")
def admin_application_details(application_id: int):
    application = db.session.get(JobApplication, application_id)
    if application is None:
        raise ApiError("Application was not found.", 404)
    return jsonify(
        {
            "message": "Application details retrieved.",
            "data": {"application": serialize_application(application)},
        }
    )


@application_blueprint.get("/admin/jobs/<int:job_id>/applications")
@role_required("admin")
def admin_job_applications(job_id: int):
    job = db.session.get(Job, job_id)
    if job is None:
        raise ApiError("Job was not found.", 404)
    applications = (
        JobApplication.query.filter_by(job_id=job_id)
        .order_by(JobApplication.submitted_at.desc())
        .all()
    )
    return jsonify(
        {
            "message": "Job applications retrieved.",
            "data": {"applications": [serialize_application(application) for application in applications]},
        }
    )


@application_blueprint.put("/admin/applications/<int:application_id>/status")
@role_required("admin")
def update_application_status(application_id: int):
    application = db.session.get(JobApplication, application_id)
    if application is None:
        raise ApiError("Application was not found.", 404)
    data = status_schema.load(_json_required())
    admin = get_current_user()

    if application.status != data["status"] or data["remarks"]:
        application.status = data["status"]
        application.admin_remarks = data["remarks"] if data["remarks"] is not None else application.admin_remarks
        application.status_updated_at = datetime.now(timezone.utc)
        application.status_updated_by = admin.id
        db.session.add(
            ApplicationStatusHistory(
                application_id=application.id,
                status=data["status"],
                remarks=application.admin_remarks,
                changed_by=admin.id,
                changed_at=application.status_updated_at,
            )
        )
        db.session.commit()
    return jsonify(
        {
            "message": "Application status updated.",
            "data": {"application": serialize_application(application)},
        }
    )


@application_blueprint.get("/admin/applications/<int:application_id>/resume")
@role_required("admin")
def admin_application_resume(application_id: int):
    application = db.session.get(JobApplication, application_id)
    if application is None:
        raise ApiError("Application was not found.", 404)
    student = application.student
    if not student.resume_path:
        raise ApiError("Student has not uploaded a resume.", 404)
    resume_path = Path(student.resume_path)
    if not resume_path.is_file():
        raise ApiError("Stored resume is unavailable.", 404)
    return send_file(
        resume_path,
        mimetype="application/pdf",
        as_attachment=True,
        download_name=f"{student.registration_number}_resume.pdf",
    )


@application_blueprint.get("/student/applications/<int:application_id>/tracking")
@role_required("student")
def student_application_tracking(application_id: int):
    student = get_current_student()
    application = db.session.get(JobApplication, application_id)
    if application is None or application.student_id != student.id:
        raise ApiError("Application was not found.", 404)
    return jsonify(
        {
            "message": "Application tracking retrieved.",
            "data": {
                "application": serialize_application(application),
                "latest_status_message": (
                    f"Application status changed to {application.status}"
                    + (
                        f": {application.admin_remarks}"
                        if application.admin_remarks
                        else "."
                    )
                ),
            },
        }
    )
