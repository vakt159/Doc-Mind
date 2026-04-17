import datetime
from typing import Any, Dict
from jose import jwt
from src.core.config import settings


def create_access_token(
    subject: str
) -> str:
    expire = datetime.datetime.now(tz=datetime.UTC) + datetime.timedelta(
          minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES
        )
    to_encode = {
        "sub": str(subject),
        "exp": expire,
        "iat": datetime.datetime.now(tz=datetime.UTC),
    }
    encoded_jwt = jwt.encode(
        to_encode,
        settings.SECRET_KEY,
        algorithm=settings.ALGORITHM,
    )
    return encoded_jwt


def create_refresh_token(subject: str) -> str:
    """
    Create JWT refresh token
    """
    expire = datetime.datetime.now(tz=datetime.UTC) + datetime.timedelta(
        days=settings.REFRESH_TOKEN_EXPIRE_DAYS
    )
    to_encode = {
        "sub": str(subject),
        "exp": expire,
        "iat": datetime.datetime.now(tz=datetime.UTC),
        "token_type": "refresh",
    }
    encoded_jwt = jwt.encode(
        to_encode,
        settings.SECRET_KEY,
        algorithm=settings.ALGORITHM,
    )
    return encoded_jwt


def decode_token(token: str) -> Dict[str, Any]:
    """
    Decode JWT token
    """
    payload = jwt.decode(
        token,
        settings.SECRET_KEY,
        algorithms=[settings.ALGORITHM],
    )
    return payload
