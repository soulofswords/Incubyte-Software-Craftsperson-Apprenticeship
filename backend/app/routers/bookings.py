"""Booking endpoints: book tickets for an event, list and cancel my bookings."""

from datetime import UTC, datetime

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app import booking_service
from app.dependencies import get_current_user, get_db
from app.models import User
from app.schemas import BookingCreate, BookingHistoryOut, BookingOut

router = APIRouter(prefix="/api", tags=["bookings"])


def _now() -> datetime:
    return datetime.now(UTC).replace(tzinfo=None)


@router.post("/events/{event_id}/book", status_code=201, response_model=BookingOut)
def book_tickets(
    event_id: int,
    payload: BookingCreate,
    session: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    return booking_service.book_tickets(session, user, event_id, payload.tickets, _now())


@router.get("/bookings/me", response_model=list[BookingHistoryOut])
def my_bookings(session: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return booking_service.list_user_bookings(session, user)


@router.post("/bookings/{booking_id}/cancel", response_model=BookingOut)
def cancel_booking(
    booking_id: int,
    session: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    return booking_service.cancel_booking(session, user, booking_id, _now())
