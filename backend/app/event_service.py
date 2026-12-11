"""Use cases for events: listing, searching, creating, updating and deleting."""

from dataclasses import dataclass
from datetime import date, datetime, time, timedelta

from sqlalchemy import update
from sqlalchemy.orm import Session

from app.errors import ConflictError, NotFoundError
from app.models import Event


@dataclass
class EventFilters:
    name: str | None = None
    venue: str | None = None
    category: str | None = None
    date_from: date | None = None
    date_to: date | None = None
    min_price: float | None = None
    max_price: float | None = None


def _upcoming_query(session: Session, now: datetime):
    return session.query(Event).filter(Event.starts_at >= now)


def list_upcoming(session: Session, now: datetime) -> list[Event]:
    return _upcoming_query(session, now).order_by(Event.starts_at).all()


def list_all(session: Session) -> list[Event]:
    return session.query(Event).order_by(Event.starts_at).all()


def search(session: Session, now: datetime, filters: EventFilters) -> list[Event]:
    query = _upcoming_query(session, now)
    if filters.name:
        query = query.filter(Event.name.ilike(f"%{filters.name}%"))
    if filters.venue:
        query = query.filter(Event.venue.ilike(f"%{filters.venue}%"))
    if filters.category:
        query = query.filter(Event.category.ilike(filters.category))
    if filters.date_from:
        query = query.filter(Event.starts_at >= datetime.combine(filters.date_from, time.min))
    if filters.date_to:
        end_of_day = datetime.combine(filters.date_to + timedelta(days=1), time.min)
        query = query.filter(Event.starts_at < end_of_day)
    if filters.min_price is not None:
        query = query.filter(Event.price >= filters.min_price)
    if filters.max_price is not None:
        query = query.filter(Event.price <= filters.max_price)
    return query.order_by(Event.starts_at).all()


def get_event(session: Session, event_id: int) -> Event:
    event = session.get(Event, event_id)
    if event is None:
        raise NotFoundError("Event not found")
    return event


def _ensure_code_available(session: Session, code: str, ignore_id: int | None = None) -> None:
    query = session.query(Event).filter(Event.code == code)
    if ignore_id is not None:
        query = query.filter(Event.id != ignore_id)
    if query.first() is not None:
        raise ConflictError(f"Event code '{code}' already exists")


def create_event(session: Session, data: dict) -> Event:
    _ensure_code_available(session, data["code"])
    event = Event(**data)
    session.add(event)
    session.commit()
    return event


def update_event(session: Session, event_id: int, changes: dict) -> Event:
    event = get_event(session, event_id)
    if "code" in changes:
        _ensure_code_available(session, changes["code"], ignore_id=event_id)
    for field, value in changes.items():
        setattr(event, field, value)
    session.commit()
    return event


def delete_event(session: Session, event_id: int) -> None:
    event = get_event(session, event_id)
    session.delete(event)
    session.commit()


def add_seats(session: Session, event_id: int, seats: int) -> Event:
    result = session.execute(
        update(Event).where(Event.id == event_id).values(seats_available=Event.seats_available + seats)
    )
    if result.rowcount == 0:
        raise NotFoundError("Event not found")
    event = get_event(session, event_id)
    session.commit()
    return event
