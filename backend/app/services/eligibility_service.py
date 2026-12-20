from datetime import datetime, timezone

from app.extensions import db
from app.models.job import Job
from app.models.job_eligibility import JobEligibility
from app.models.student import Student
from app.models.user import User
from app.utils.api_errors import ApiError


def _normalized(value):
    if not isinstance(value, list):
        return set()
    return {str(item).strip().lower() for item in value if str(item).strip()}


def calculate_automatic_eligibility(student: Student, job: Job) -> tuple[bool, list[str]]:
    reasons = []

    if not student.education_records:
        reasons.append("No education records are available.")
    else:
        education_text = " ".join(
            f"{record.category} {record.qualification_details or ''}".lower()
            for record in student.education_records
        )
        required_education = [str(item).lower() for item in (job.required_education or [])]
        if required_education:
            matched = any(
                required in education_text
                or required.replace(" ", "") in education_text.replace(" ", "")
                for required in required_education
            )
            if not matched:
                reasons.append("Required education qualification does not match.")

        branches = [str(item).lower() for item in (job.eligible_branches or [])]
        if branches:
            matched = any(
                branch in education_text
                or branch.replace(" ", "") in education_text.replace(" ", "")
                for branch in branches
            )
            if not matched:
                reasons.append("Your branch or degree does not match the eligible branches.")

        score_missing = True
        for record in student.education_records:
            if job.minimum_cgpa is not None and record.cgpa is not None:
                score_missing = False
                if float(record.cgpa) < float(job.minimum_cgpa):
                    reasons.append(
                        f"Minimum CGPA requirement is {job.minimum_cgpa}; your CGPA is {record.cgpa}."
                    )
            if job.minimum_percentage is not None and record.percentage is not None:
                score_missing = False
                if float(record.percentage) < float(job.minimum_percentage):
                    reasons.append(
                        f"Minimum percentage requirement is {job.minimum_percentage}; "
                        f"your percentage is {record.percentage}."
                    )
        if score_missing:
            reasons.append("Required CGPA or percentage is missing from your profile.")

    student_skills = _normalized(student.technical_skills)
    missing_skills = [
        skill
        for skill in (job.must_have_skills or [])
        if str(skill).strip().lower() not in student_skills
    ]
    if missing_skills:
        reasons.append("Missing required technical skills: " + ", ".join(missing_skills) + ".")

    if job.experience_required:
        experience_text = (student.experience_type or "").strip().lower()
        if not experience_text or experience_text == "fresher":
            reasons.append("This role requires relevant work experience.")

    eligible = not reasons
    if eligible:
        return True, ["You meet the automatic eligibility requirements."]
    return False, reasons


def get_or_calculate_eligibility(student: Student, job: Job) -> JobEligibility:
    record = JobEligibility.query.filter_by(job_id=job.id, student_id=student.id).first()
    result, reasons = calculate_automatic_eligibility(student, job)
    if record is None:
        record = JobEligibility(
            job_id=job.id,
            student_id=student.id,
            automatic_result=result,
            automatic_reasons=reasons,
        )
        db.session.add(record)
        db.session.commit()
    elif record.automatic_result != result or record.automatic_reasons != reasons:
        record.automatic_result = result
        record.automatic_reasons = reasons
        db.session.commit()
    return record


def serialize_eligibility(record: JobEligibility) -> dict:
    if record.manual_status:
        final_status = record.manual_status
        final_result = record.manual_status == "approved"
        explanation = record.manual_reason or (
            "Manually approved."
            if record.manual_status == "approved"
            else "Manually rejected."
        )
    else:
        final_status = "eligible" if record.automatic_result else "not_eligible"
        final_result = record.automatic_result
        explanation = " ".join(record.automatic_reasons)
    return {
        "automatic_result": record.automatic_result,
        "automatic_reasons": record.automatic_reasons,
        "manual_status": record.manual_status,
        "manual_reason": record.manual_reason,
        "reviewed_by": record.reviewed_by,
        "reviewed_at": record.reviewed_at.isoformat() if record.reviewed_at else None,
        "final_status": final_status,
        "final_result": final_result,
        "explanation": explanation,
    }


def review_eligibility(job: Job, student: Student, admin: User, status: str, reason: str):
    record = get_or_calculate_eligibility(student, job)
    record.manual_status = status
    record.manual_reason = reason.strip()
    record.reviewed_by = admin.id
    record.reviewed_at = datetime.now(timezone.utc)
    db.session.commit()
    return record
