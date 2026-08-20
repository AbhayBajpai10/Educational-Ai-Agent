from datetime import datetime, timedelta, timezone
import jwt
from fastapi import HTTPException
from app.config import settings


def create_access_token(identity_id: int) -> str:
    expires_at = datetime.now(timezone.utc) + timedelta(hours=6)

    payload = {
        "sub": str(identity_id),
        "exp": expires_at,
    }

    return jwt.encode(
        payload,
        settings.jwt_secret_key,
        algorithm=settings.jwt_algorithm,
    )
    
    
def decode_access_token(token: str) -> int:
    try:
        payload = jwt.decode(
            token,
            settings.jwt_secret_key,
            algorithms=[settings.jwt_algorithm],
        )

        identity_id = payload.get("sub")

        if identity_id is None:
            raise ValueError("Missing subject")

        return int(identity_id)

    except (jwt.InvalidTokenError, ValueError):
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired token",
        )