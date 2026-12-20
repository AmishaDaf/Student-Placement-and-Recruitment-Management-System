from app.repositories.health_repository import is_database_connected


def check_database() -> bool:
    return is_database_connected()
