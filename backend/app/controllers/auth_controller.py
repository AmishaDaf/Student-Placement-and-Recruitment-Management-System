from flask import Blueprint, jsonify, request
from flask_jwt_extended import get_jwt_identity, jwt_required, set_access_cookies, unset_jwt_cookies

from app.extensions import db
from app.models.user import User
from app.schemas.auth_schema import LoginSchema, StudentRegistrationSchema
from app.services.auth_service import authenticate, register_student
from app.utils.api_errors import ApiError

auth_blueprint = Blueprint("auth", __name__, url_prefix="/api/auth")
registration_schema = StudentRegistrationSchema()
login_schema = LoginSchema()


def _read_json():
    if not request.is_json:
        raise ApiError("Request body must be valid JSON.", 400)
    return request.get_json()


def _login(required_role: str):
    credentials = login_schema.load(_read_json())
    user, token = authenticate(
        credentials["email"],
        credentials["password"],
        required_role,
    )
    response = jsonify(
        {
            "message": "Login successful.",
            "data": {"user": {"id": user.id, "email": user.email, "role": user.role}},
        }
    )
    set_access_cookies(response, token)
    return response


@auth_blueprint.post("/register")
def register():
    student = register_student(registration_schema.load(_read_json()))
    return (
        jsonify(
            {
                "message": "Registration submitted and awaiting admin approval.",
                "data": {
                    "student_id": student.id,
                    "registration_number": student.registration_number,
                    "approval_status": student.approval_status,
                },
            }
        ),
        201,
    )


@auth_blueprint.post("/login")
def student_login():
    return _login("student")


@auth_blueprint.post("/admin/login")
def admin_login():
    return _login("admin")


@auth_blueprint.get("/me")
@jwt_required()
def current_student():
    try:
        user_id = int(get_jwt_identity())
    except (TypeError, ValueError):
        raise ApiError("Authentication token is invalid.", 401)
    user = db.session.get(User, user_id)
    if user is None or not user.is_active:
        raise ApiError("Authentication is no longer valid.", 401)
    if user.role == "student" and (
        user.student is None or user.student.approval_status != "approved"
    ):
        raise ApiError("Student registration is not approved.", 403)
    return jsonify(
        {
            "message": "Authentication verified.",
            "data": {"user": {"id": user.id, "email": user.email, "role": user.role}},
        }
    )


@auth_blueprint.delete("/logout")
def logout():
    response = jsonify({"message": "Logged out."})
    unset_jwt_cookies(response)
    return response
