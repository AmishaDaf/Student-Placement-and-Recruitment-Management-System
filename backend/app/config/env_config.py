import os
import urllib.parse
from pathlib import Path
from datetime import timedelta

from dotenv import load_dotenv

BACKEND_ROOT = Path(__file__).resolve().parents[2]
ENVIRONMENT_VARIABLES = (
    "SECRET_KEY",
    "DB_HOST",
    "DB_PORT",
    "DB_NAME",
    "DB_USER",
    "DB_PASSWORD",
)


def _read_boolean(name: str, default: str) -> bool:
    value = os.getenv(name, default).strip().lower()
    if value not in {"true", "false"}:
        raise ValueError(f"{name} must be either 'true' or 'false'.")
    return value == "true"


def load_settings() -> dict:
    load_dotenv(BACKEND_ROOT / ".env")

    missing = [
        name
        for name in ENVIRONMENT_VARIABLES
        if name not in os.environ or (name != "DB_PASSWORD" and not os.environ[name].strip())
    ]
    if missing:
        raise RuntimeError(
            "Missing required environment variables: "
            + ", ".join(missing)
            + ". Copy .env.example to .env and configure it."
        )

    try:
        database_port = int(os.environ["DB_PORT"])
    except ValueError as error:
        raise ValueError("DB_PORT must be a valid integer.") from error
    if not 1 <= database_port <= 65535:
        raise ValueError("DB_PORT must be between 1 and 65535.")

    app_env = os.getenv("APP_ENV", "development").strip().lower()
    if not app_env:
        raise ValueError("APP_ENV cannot be empty.")

    frontend_origins = [
        origin.strip()
        for origin in os.getenv(
            "FRONTEND_ORIGINS",
            "http://localhost:5173,http://127.0.0.1:5173",
        ).split(",")
        if origin.strip()
    ]
    if not frontend_origins:
        raise ValueError("FRONTEND_ORIGINS must contain at least one origin.")

    jwt_cookie_samesite = os.getenv("JWT_COOKIE_SAMESITE", "Lax").strip().capitalize()
    if jwt_cookie_samesite not in {"Lax", "Strict", "None"}:
        raise ValueError("JWT_COOKIE_SAMESITE must be Lax, Strict or None.")
    if jwt_cookie_samesite == "None" and app_env != "production":
        raise ValueError("JWT_COOKIE_SAMESITE=None requires APP_ENV=production and HTTPS.")

    return {
        "APP_ENV": app_env,
        "DEBUG": _read_boolean("DEBUG", "false"),
        "SECRET_KEY": os.environ["SECRET_KEY"],
        "JWT_SECRET_KEY": os.environ["SECRET_KEY"],
        "JWT_ACCESS_TOKEN_EXPIRES": timedelta(hours=1),
        "JWT_TOKEN_LOCATION": ["cookies"],
        "JWT_COOKIE_SECURE": app_env == "production",
        "JWT_COOKIE_SAMESITE": jwt_cookie_samesite,
        "JWT_COOKIE_CSRF_PROTECT": True,
        "JWT_ACCESS_COOKIE_PATH": "/api",
        "DB_HOST": os.environ["DB_HOST"].strip(),
        "DB_PORT": database_port,
        "DB_NAME": os.environ["DB_NAME"].strip(),
        "DB_USER": os.environ["DB_USER"].strip(),
        "DB_PASSWORD": urllib.parse.unquote(os.environ["DB_PASSWORD"]),
        "LOG_LEVEL": os.getenv("LOG_LEVEL", "INFO").strip().upper(),
        "FRONTEND_ORIGINS": frontend_origins,
    }
