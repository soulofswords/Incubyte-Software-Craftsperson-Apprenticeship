"""Use cases for registering and authenticating users."""

from sqlalchemy.orm import Session

from app.errors import ConflictError, InvalidCredentialsError
from app.models import User, UserRole
from app.security import hash_password, verify_password


def register_user(session: Session, name: str, email: str, password: str) -> User:
    if session.query(User).filter_by(email=email.lower()).first():
        raise ConflictError("Email is already registered")
    user = User(
        name=name,
        email=email.lower(),
        password_hash=hash_password(password),
        role=UserRole.USER.value,
    )
    session.add(user)
    session.commit()
    return user


def authenticate_user(session: Session, email: str, password: str) -> User:
    user = session.query(User).filter_by(email=email.lower()).first()
    if user is None or not verify_password(password, user.password_hash):
        raise InvalidCredentialsError("Invalid email or password")
    return user


def ensure_admin(session: Session, email: str, password: str) -> None:
    """Creates the configured admin account on startup if it does not exist yet."""
    if session.query(User).filter_by(email=email.lower()).first():
        return
    session.add(
        User(
            name="Administrator",
            email=email.lower(),
            password_hash=hash_password(password),
            role=UserRole.ADMIN.value,
        )
    )
    session.commit()
