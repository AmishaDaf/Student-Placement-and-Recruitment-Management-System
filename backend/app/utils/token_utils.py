from flask_jwt_extended import create_access_token


def create_auth_token(user_id: int, role: str) -> str:
    return create_access_token(
        identity=str(user_id),
        additional_claims={"role": role},
    )
