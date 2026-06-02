from datetime import datetime, timedelta, timezone
from typing import Annotated, Any

import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jwt.exceptions import InvalidTokenError

from app.auth.schemas import User, UserInDB
from app.auth.users import fake_users_db
from app.core.config import ALGORITHM, SECRET_KEY


oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/token", auto_error=False)


def create_access_token(data: dict[str, Any], expires_delta: timedelta) -> str:
    payload = data.copy()
    expires_at = datetime.now(timezone.utc) + expires_delta
    payload.update({"exp": expires_at})
    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)


def credentials_exception() -> HTTPException:
    return HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )


def get_current_user_from_token(token: str | None) -> UserInDB:
    if not token:
        raise credentials_exception()
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username = payload.get("sub")
        if not isinstance(username, str):
            raise credentials_exception()
    except InvalidTokenError as exc:
        raise credentials_exception() from exc

    user = fake_users_db.get(username)
    if user is None or user.disabled:
        raise credentials_exception()
    return user


async def get_current_user(
    token: Annotated[str | None, Depends(oauth2_scheme)],
) -> User:
    return get_current_user_from_token(token)
