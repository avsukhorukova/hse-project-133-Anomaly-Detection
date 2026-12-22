import os
import secrets
import jwt

from datetime import datetime, timedelta, timezone
from dotenv import load_dotenv
from fastapi import Depends, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

load_dotenv()

JWT_SECRET = os.environ["JWT_SECRET"]
ADMIN_USERNAME = os.environ["ADMIN_USERNAME"]
ADMIN_PASSWORD = os.environ["ADMIN_PASSWORD"]

if len(JWT_SECRET) < 32 or not ADMIN_PASSWORD:
    raise RuntimeError("Invalid authorization settings")

security = HTTPBearer(auto_error=False)


# Проверим логин и пароль пользователя
def authenticate(username: str, password: str) -> bool:
    return (
        secrets.compare_digest(username.encode(), ADMIN_USERNAME.encode())
        and secrets.compare_digest(password.encode(), ADMIN_PASSWORD.encode())
    )


# Создадим токен со сроком действия 1 час
def create_token(username: str) -> str:
    payload = {
        "sub": username,
        "exp": datetime.now(timezone.utc) + timedelta(hours=1)
    }

    return jwt.encode(payload, JWT_SECRET, algorithm="HS256")


# Проверим полученный токен
def verify_token(
    credentials: HTTPAuthorizationCredentials | None = Depends(security)
) -> str:
    error = HTTPException(
        status_code=401,
        detail="Invalid or missing token",
        headers={"WWW-Authenticate": "Bearer"}
    )

    if credentials is None:
        raise error

    try:
        payload = jwt.decode(
            credentials.credentials,
            JWT_SECRET,
            algorithms=["HS256"],
            options={"require": ["sub", "exp"]}
        )
    except jwt.InvalidTokenError:
        raise error

    if payload["sub"] != ADMIN_USERNAME:
        raise error

    return payload["sub"]