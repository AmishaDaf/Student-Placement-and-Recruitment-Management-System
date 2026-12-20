from app.models.user import User


def get_user_by_email(email: str) -> User | None:
    return User.query.filter_by(email=email).first()


def get_user_by_id(user_id: int) -> User | None:
    return User.query.get(user_id)
