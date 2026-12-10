"""Use cases for events: listing upcoming events for now."""

from datetime import datetime

from sqlalchemy.orm import Session

from app.models import Event


def list_upcoming(session: Session, now: datetime) -> list[Event]:
    return session.query(Event).filter(Event.starts_at >= now).order_by(Event.starts_at).all()
