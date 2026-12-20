from flask import Blueprint, jsonify

from app.services.health_service import check_database

health_blueprint = Blueprint("health", __name__, url_prefix="/api")


@health_blueprint.get("/health")
def health_check():
    database_connected = check_database()
    response = {
        "application": "running",
        "database": "connected" if database_connected else "disconnected",
    }
    return jsonify(response), 200 if database_connected else 503
