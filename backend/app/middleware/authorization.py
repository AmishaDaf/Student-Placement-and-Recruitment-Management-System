from functools import wraps

from flask import jsonify
from flask_jwt_extended import get_jwt_identity, jwt_required

from app.extensions import db
from app.models.user import User


def role_required(role: str):
    def decorator(view):
        @wraps(view)
        @jwt_required()
        def wrapped(*args, **kwargs):
            try:
                user_id = int(get_jwt_identity())
            except (TypeError, ValueError):
                return jsonify({"message": "Authentication token is invalid."}), 401

            user = db.session.get(User, user_id)
            if user is None or not user.is_active:
                return jsonify({"message": "Authentication is no longer valid."}), 401
            if user.role != role:
                return jsonify({"message": "You do not have permission to access this resource."}), 403
            if role == "student" and (
                user.student is None or user.student.approval_status != "approved"
            ):
                return jsonify({"message": "Student registration is not approved."}), 403
            return view(*args, **kwargs)

        return wrapped

    return decorator
