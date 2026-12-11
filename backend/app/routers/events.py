"""Event endpoints. Reads need a logged-in user; writes need an admin."""

from datetime import UTC, date, datetime

from fastapi import APIRouter, Depends, Response, status
from sqlalchemy.orm import Session

from app import event_service
from app.dependencies import get_current_user, get_db, require_admin
from app.event_service import EventFilters
from app.models import User
from app.schemas import EventCreate, EventOut, EventUpdate, SeatsAdd

router = APIRouter(prefix="/api/events", tags=["events"])


def _now() -> datetime:
    return datetime.now(UTC).replace(tzinfo=None)


@router.get("", response_model=list[EventOut])
def list_upcoming_events(session: Session = Depends(get_db), _: User = Depends(get_current_user)):
    return event_service.list_upcoming(session, _now())


@router.get("/manage", response_model=list[EventOut])
def list_managed_events(session: Session = Depends(get_db), _: User = Depends(require_admin)):
    return event_service.list_all(session)


@router.get("/search", response_model=list[EventOut])
def search_events(
    name: str | None = None,
    venue: str | None = None,
    category: str | None = None,
    date_from: date | None = None,
    date_to: date | None = None,
    min_price: float | None = None,
    max_price: float | None = None,
    session: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    filters = EventFilters(name, venue, category, date_from, date_to, min_price, max_price)
    return event_service.search(session, _now(), filters)


@router.post("", status_code=status.HTTP_201_CREATED, response_model=EventOut)
def create_event(
    payload: EventCreate, session: Session = Depends(get_db), _: User = Depends(require_admin)
):
    return event_service.create_event(session, payload.model_dump())


@router.put("/{event_id}", response_model=EventOut)
def update_event(
    event_id: int,
    payload: EventUpdate,
    session: Session = Depends(get_db),
    _: User = Depends(require_admin),
):
    changes = payload.model_dump(exclude_unset=True)
    return event_service.update_event(session, event_id, changes)


@router.delete("/{event_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_event(event_id: int, session: Session = Depends(get_db), _: User = Depends(require_admin)):
    event_service.delete_event(session, event_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.post("/{event_id}/add-seats", response_model=EventOut)
def add_seats(
    event_id: int,
    payload: SeatsAdd,
    session: Session = Depends(get_db),
    _: User = Depends(require_admin),
):
    return event_service.add_seats(session, event_id, payload.seats)
