from flask import Flask, jsonify
from marshmallow import ValidationError
from sqlalchemy.exc import SQLAlchemyError


class ApiError(Exception):
    def __init__(self, message: str, status_code: int, errors: dict | None = None):
        super().__init__(message)
        self.message = message
        self.status_code = status_code
        self.errors = errors


def register_error_handlers(app: Flask) -> None:
    @app.errorhandler(ApiError)
    def handle_api_error(error: ApiError):
        response = {"message": error.message}
        if error.errors is not None:
            response["errors"] = error.errors
        return jsonify(response), error.status_code

    @app.errorhandler(ValidationError)
    def handle_validation_error(error: ValidationError):
        return jsonify({"message": "Validation failed.", "errors": error.messages}), 400

    @app.errorhandler(400)
    def handle_bad_request(_error):
        return jsonify({"message": "Request body must be valid JSON."}), 400

    @app.errorhandler(404)
    def handle_not_found(_error):
        return jsonify({"message": "Resource not found."}), 404

    @app.errorhandler(500)
    def handle_server_error(_error):
        app.logger.exception("Unhandled server error.")
        return jsonify({"message": "An unexpected server error occurred."}), 500

    @app.errorhandler(SQLAlchemyError)
    def handle_database_error(error: SQLAlchemyError):
        app.logger.exception("Database operation failed.")
        return jsonify({"message": "Database operation failed. Please try again."}), 500

    jwt = app.extensions["flask-jwt-extended"]

    @jwt.unauthorized_loader
    def unauthorized(_reason):
        return jsonify({"message": "Authentication is required."}), 401

    @jwt.invalid_token_loader
    def invalid_token(_reason):
        return jsonify({"message": "Authentication token is invalid."}), 401

    @jwt.expired_token_loader
    def expired_token(_jwt_header, _jwt_payload):
        return jsonify({"message": "Authentication token has expired."}), 401
