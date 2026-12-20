from flask import Blueprint, jsonify, request
from marshmallow import RAISE, Schema, fields
from marshmallow.validate import OneOf

from app.middleware.authorization import role_required
from app.schemas.student_schema import StudentOutputSchema
from app.services.admin_service import (
    get_student_details,
    list_pending_students,
    set_approval_status,
)
from app.utils.api_errors import ApiError

admin_blueprint = Blueprint("admin", __name__, url_prefix="/api/admin")
student_output_schema = StudentOutputSchema()


class ApprovalSchema(Schema):
    class Meta:
        unknown = RAISE

    approval_status = fields.String(required=True, validate=OneOf(("approved", "rejected")))


approval_schema = ApprovalSchema()


def _serialize_student(student):
    return student_output_schema.dump(student)


@admin_blueprint.get("/students/pending")
@role_required("admin")
def pending_students():
    students = list_pending_students()
    return jsonify(
        {
            "message": "Pending registrations retrieved.",
            "data": {"students": [_serialize_student(student) for student in students]},
        }
    )


@admin_blueprint.get("/students/<int:student_id>")
@role_required("admin")
def student_details(student_id: int):
    return jsonify(
        {
            "message": "Student registration retrieved.",
            "data": {"student": _serialize_student(get_student_details(student_id))},
        }
    )


@admin_blueprint.put("/students/<int:student_id>/approval")
@role_required("admin")
def update_approval(student_id: int):
    if not request.is_json:
        raise ApiError("Request body must be valid JSON.", 400)
    payload = approval_schema.load(request.get_json())
    student = set_approval_status(student_id, payload["approval_status"])
    return jsonify(
        {
            "message": f"Student registration {student.approval_status}.",
            "data": {"student_id": student.id, "approval_status": student.approval_status},
        }
    )
