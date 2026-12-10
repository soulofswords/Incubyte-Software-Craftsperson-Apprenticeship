"""Event endpoints. Every route requires a logged-in user."""

from datetime import datetime

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app import event_service
from app.dependencies import get_current_user, get_db
from app.models import User
from app.schemas import EventOut

router = APIRouter(prefix="/api/events", tags=["events"])


@router.get("", response_model=list[EventOut])
def list_upcoming_events(session: Session = Depends(get_db), _: User = Depends(get_current_user)):
    return event_service.list_upcoming(session, datetime.utcnow())
