"""Authentication endpoints: register and login."""

from fastapi import APIRouter, Depends, Request, status
from sqlalchemy.orm import Session

from app import auth_service
from app.dependencies import get_current_user, get_db
from app.models import User
from app.schemas import LoginRequest, RegisterRequest, TokenOut, UserOut
from app.security import create_access_token

router = APIRouter(prefix="/api/auth", tags=["auth"])


@router.post("/register", status_code=status.HTTP_201_CREATED, response_model=UserOut)
def register(payload: RegisterRequest, session: Session = Depends(get_db)):
    return auth_service.register_user(session, payload.name, payload.email, payload.password)


@router.post("/login", response_model=TokenOut)
def login(payload: LoginRequest, request: Request, session: Session = Depends(get_db)):
    user = auth_service.authenticate_user(session, payload.email, payload.password)
    token = create_access_token(user.id, user.role, request.app.state.jwt_secret)
    return TokenOut(access_token=token)


@router.get("/me", response_model=UserOut)
def me(user: User = Depends(get_current_user)):
    return user
