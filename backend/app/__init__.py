from pathlib import Path

from flask import Flask
from flask_cors import CORS

from app.config.database_config import get_database_config
from app.config.env_config import load_settings
from app.config.logging_config import configure_logging
from app.controllers.admin_controller import admin_blueprint
from app.controllers.auth_controller import auth_blueprint
from app.controllers.health_controller import health_blueprint
from app.controllers.student_controller import student_blueprint
from app.controllers.job_controller import job_blueprint
from app.controllers.application_controller import application_blueprint
from app.extensions import db, jwt, migrate
import app.models as models
from app.utils.api_errors import register_error_handlers
from app.utils.password_utils import hash_password


def create_app(test_config: dict | None = None) -> Flask:
    settings = load_settings()
    configure_logging(settings["LOG_LEVEL"])

    app = Flask(__name__)
    app.config.from_mapping(settings)
    app.config.update(get_database_config(settings))
    if test_config:
        app.config.update(test_config)
    app.config["MIGRATIONS_DIR"] = str(Path(app.root_path) / "migrations")

    db.init_app(app)
    migrate.init_app(app, db, directory=app.config["MIGRATIONS_DIR"])
    jwt.init_app(app)
    CORS(
        app,
        supports_credentials=True,
        resources={r"/api/*": {"origins": app.config["FRONTEND_ORIGINS"]}},
        methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
        allow_headers=["Content-Type", "Authorization", "X-CSRF-TOKEN"],
        expose_headers=["Content-Type"],
    )

    register_error_handlers(app)
    app.register_blueprint(health_blueprint)
    app.register_blueprint(auth_blueprint)
    app.register_blueprint(admin_blueprint)
    app.register_blueprint(student_blueprint)
    app.register_blueprint(job_blueprint)
    app.register_blueprint(application_blueprint)
    register_cli_commands(app)
    return app


def register_cli_commands(app: Flask) -> None:
    import click
    from marshmallow import ValidationError
    from marshmallow.validate import Email
    from sqlalchemy.exc import IntegrityError

    from app.repositories.user_repository import get_user_by_email
    @app.cli.command("create-admin")
    @click.option("--email", prompt=True, help="Email address for the admin account.")
    def create_admin(email: str) -> None:
        """Create an admin account with a password entered securely at the prompt."""
        normalized_email = email.strip().lower()
        try:
            Email()(normalized_email)
        except ValidationError as error:
            raise click.ClickException("Enter a valid email address.") from error
        if get_user_by_email(normalized_email):
            raise click.ClickException("An account with that email already exists.")

        password = click.prompt("Admin password", hide_input=True, confirmation_prompt=True)
        if len(password.encode("utf-8")) > 72 or len(password) < 12:
            raise click.ClickException(
                "Password must be at least 12 characters and no more than 72 UTF-8 bytes."
            )

        db.session.add(
            models.User(
                email=normalized_email,
                password_hash=hash_password(password),
                role="admin",
                is_active=True,
            )
        )
        try:
            db.session.commit()
        except IntegrityError as error:
            db.session.rollback()
            raise click.ClickException("Could not create admin; verify the email is unique.") from error
        click.echo("Admin account created.")
