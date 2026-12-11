"""Use cases for bookings: booking tickets, listing and cancelling them."""

from datetime import datetime

from sqlalchemy import select, update
from sqlalchemy.orm import Session, joinedload

from app.errors import ConflictError, ForbiddenError, NotFoundError
from app.event_service import get_event
from app.models import Booking, BookingStatus, Event, User


def book_tickets(session: Session, user: User, event_id: int, tickets: int, now: datetime) -> Booking:
    event = get_event(session, event_id)
    if event.starts_at <= now:
        raise ConflictError("Event has already started")

    # Single conditional UPDATE: only succeeds while enough seats remain, so concurrent
    # bookings cannot oversell.
    result = session.execute(
        update(Event)
        .where(Event.id == event_id, Event.seats_available >= tickets)
        .values(seats_available=Event.seats_available - tickets)
    )
    if result.rowcount == 0:
        session.rollback()
        raise ConflictError("Not enough seats available")

    booking = Booking(
        user_id=user.id,
        event_id=event_id,
        tickets=tickets,
        total_price=event.price * tickets,
        booked_at=now,
        status=BookingStatus.CONFIRMED.value,
    )
    session.add(booking)
    session.commit()
    return booking


def list_user_bookings(session: Session, user: User) -> list[Booking]:
    statement = (
        select(Booking)
        .options(joinedload(Booking.event))
        .where(Booking.user_id == user.id)
        .order_by(Booking.id)
    )
    return list(session.scalars(statement))


def cancel_booking(session: Session, user: User, booking_id: int, now: datetime) -> Booking:
    booking = session.get(Booking, booking_id)
    if booking is None:
        raise NotFoundError("Booking not found")
    if booking.user_id != user.id:
        raise ForbiddenError("You can only cancel your own bookings")
    if booking.status == BookingStatus.CANCELLED.value:
        raise ConflictError("Booking is already cancelled")
    if booking.event.starts_at <= now:
        raise ConflictError("Event has already started")

    result = session.execute(
        update(Booking)
        .where(Booking.id == booking_id, Booking.status == BookingStatus.CONFIRMED.value)
        .values(status=BookingStatus.CANCELLED.value)
        .execution_options(synchronize_session=False)
    )
    if result.rowcount == 0:
        raise ConflictError("Booking is already cancelled")

    # Restore seats in the same transaction without overwriting other inventory changes.
    seats = session.execute(
        update(Event)
        .where(Event.id == booking.event_id, Event.starts_at > now)
        .values(seats_available=Event.seats_available + booking.tickets)
        .execution_options(synchronize_session=False)
    )
    if seats.rowcount == 0:
        session.rollback()
        raise ConflictError("Event has already started")

    session.commit()
    session.refresh(booking)
    return booking
