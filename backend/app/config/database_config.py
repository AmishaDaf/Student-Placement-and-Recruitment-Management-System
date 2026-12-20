from sqlalchemy import URL


def get_database_config(settings: dict) -> dict:
    database_url = URL.create(
        drivername="mysql+pymysql",
        username=settings["DB_USER"],
        password=settings["DB_PASSWORD"],
        host=settings["DB_HOST"],
        port=settings["DB_PORT"],
        database=settings["DB_NAME"],
        query={"charset": "utf8mb4"},
    )
    return {
        "SQLALCHEMY_DATABASE_URI": database_url,
        "SQLALCHEMY_TRACK_MODIFICATIONS": False,
        "SQLALCHEMY_ENGINE_OPTIONS": {
            "pool_pre_ping": True,
            "pool_recycle": 1800,
        },
    }
