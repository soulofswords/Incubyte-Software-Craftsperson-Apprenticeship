"""FastAPI dependencies: database sessions, the current user and role checks."""

from collections.abc import Iterator

import jwt
from fastapi import Depends, Request
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.errors import ForbiddenError, InvalidCredentialsError
from app.models import User, UserRole
from app.security import decode_access_token

bearer_scheme = HTTPBearer(auto_error=False)


def get_db(request: Request) -> Iterator[Session]:
    session = request.app.state.session_factory()
    try:
        yield session
    finally:
        session.close()


def get_current_user(
    request: Request,
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    session: Session = Depends(get_db),
) -> User:
    if credentials is None:
        raise InvalidCredentialsError("Authentication required")
    try:
        payload = decode_access_token(credentials.credentials, request.app.state.jwt_secret)
    except jwt.PyJWTError as exc:
        raise InvalidCredentialsError("Invalid or expired token") from exc

    user = session.get(User, int(payload["sub"]))
    if user is None:
        raise InvalidCredentialsError("Invalid or expired token")
    return user


def require_admin(user: User = Depends(get_current_user)) -> User:
    if user.role != UserRole.ADMIN.value:
        raise ForbiddenError("Admin privileges required")
    return user
