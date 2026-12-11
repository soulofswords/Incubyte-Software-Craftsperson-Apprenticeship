"""Booking flows: booking tickets, adding seats, viewing and cancelling bookings."""

from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime, timedelta
from threading import Barrier, local

from sqlalchemy import event

from app.models import Event
from tests.conftest import admin_headers, user_headers
from tests.test_events import create_event, iso_in


def create_open_event(client, headers, seats=10, price=25.0, days=5, code="BOOK-1"):
    response = create_event(
        client, headers, code=code, seats_available=seats, price=price, starts_at=iso_in(days=days)
    )
    return response.json()["id"]


def seats_left(client, headers, event_id):
    events = client.get("/api/events", headers=headers).json()
    return next(event["seats_available"] for event in events if event["id"] == event_id)


def book(client, headers, event_id, tickets=2):
    return client.post(f"/api/events/{event_id}/book", json={"tickets": tickets}, headers=headers)


def move_event_start(app, event_id, starts_at):
    """Shifts an event's start time directly in the database, e.g. to simulate it having begun."""
    with app.state.session_factory() as session:
        session.get(Event, event_id).starts_at = starts_at
        session.commit()


# --- booking --------------------------------------------------------------


def test_user_can_book_tickets(app, client):
    event_id = create_open_event(client, admin_headers(app, client), seats=10, price=25.0)
    user = user_headers(client)

    response = book(client, user, event_id, tickets=3)

    assert response.status_code == 201
    body = response.json()
    assert body["event_id"] == event_id
    assert body["tickets"] == 3
    assert body["total_price"] == 75.0
    assert body["status"] == "confirmed"
    assert body["booked_at"]


def test_booking_reduces_available_seats(app, client):
    admin = admin_headers(app, client)
    event_id = create_open_event(client, admin, seats=10)

    book(client, user_headers(client), event_id, tickets=4)

    assert seats_left(client, admin, event_id) == 6


def test_cannot_book_more_tickets_than_seats_left(app, client):
    admin = admin_headers(app, client)
    event_id = create_open_event(client, admin, seats=3)

    response = book(client, user_headers(client), event_id, tickets=4)

    assert response.status_code == 409
    assert seats_left(client, admin, event_id) == 3


def test_repeated_bookings_cannot_oversell(app, client):
    admin = admin_headers(app, client)
    event_id = create_open_event(client, admin, seats=3)
    user = user_headers(client)

    assert book(client, user, event_id, tickets=2).status_code == 201
    assert book(client, user, event_id, tickets=2).status_code == 409
    assert seats_left(client, admin, event_id) == 1


def test_booking_requires_at_least_one_ticket(app, client):
    event_id = create_open_event(client, admin_headers(app, client))

    assert book(client, user_headers(client), event_id, tickets=0).status_code == 422


def test_booking_rejects_non_integer_tickets(app, client):
    event_id = create_open_event(client, admin_headers(app, client))
    response = client.post(
        f"/api/events/{event_id}/book", json={"tickets": "2"}, headers=user_headers(client)
    )

    assert response.status_code == 422


def test_cannot_book_event_that_already_started(app, client):
    admin = admin_headers(app, client)
    event_id = create_open_event(client, admin)
    move_event_start(app, event_id, datetime.now(UTC).replace(tzinfo=None) - timedelta(hours=1))

    assert book(client, user_headers(client), event_id).status_code == 409


def test_booking_unknown_event_returns_404(client):
    assert book(client, user_headers(client), 999).status_code == 404


def test_booking_requires_authentication(app, client):
    event_id = create_open_event(client, admin_headers(app, client))

    assert client.post(f"/api/events/{event_id}/book", json={"tickets": 1}).status_code == 401


# --- adding seats ---------------------------------------------------------


def test_admin_can_add_seats(app, client):
    admin = admin_headers(app, client)
    event_id = create_open_event(client, admin, seats=5)

    response = client.post(f"/api/events/{event_id}/add-seats", json={"seats": 7}, headers=admin)

    assert response.status_code == 200
    assert response.json()["seats_available"] == 12


def test_regular_user_cannot_add_seats(app, client):
    event_id = create_open_event(client, admin_headers(app, client), seats=5)

    response = client.post(
        f"/api/events/{event_id}/add-seats", json={"seats": 7}, headers=user_headers(client)
    )

    assert response.status_code == 403


def test_add_seats_rejects_non_positive_count(app, client):
    admin = admin_headers(app, client)
    event_id = create_open_event(client, admin, seats=5)

    assert client.post(f"/api/events/{event_id}/add-seats", json={"seats": 0}, headers=admin).status_code == 422


# --- my bookings ----------------------------------------------------------


def test_my_bookings_lists_only_current_users_bookings(app, client):
    admin = admin_headers(app, client)
    event_id = create_open_event(client, admin, seats=10)
    alice = user_headers(client, email="alice@example.com")
    bob = user_headers(client, email="bob@example.com")
    book(client, alice, event_id, tickets=1)
    book(client, alice, event_id, tickets=2)
    book(client, bob, event_id, tickets=3)

    response = client.get("/api/bookings/me", headers=alice)

    assert response.status_code == 200
    assert sorted(booking["tickets"] for booking in response.json()) == [1, 2]


def test_booking_history_includes_current_event_start_and_original_total(app, client):
    admin = admin_headers(app, client)
    user = user_headers(client)
    event_id = create_open_event(client, admin, price=25)
    assert book(client, user, event_id, tickets=2).status_code == 201
    past_start = datetime.now(UTC).replace(tzinfo=None) - timedelta(minutes=5)
    move_event_start(app, event_id, past_start)
    assert client.put(f"/api/events/{event_id}", headers=admin, json={"price": 35}).status_code == 200

    booking, = client.get("/api/bookings/me", headers=user).json()

    assert booking["event_name"] == "Rock Night"
    assert datetime.fromisoformat(booking["event_starts_at"]) == past_start.replace(tzinfo=UTC)
    assert booking["total_price"] == 50


# --- cancelling -----------------------------------------------------------


def test_owner_can_cancel_booking_and_seats_are_restored(app, client):
    admin = admin_headers(app, client)
    event_id = create_open_event(client, admin, seats=10)
    user = user_headers(client)
    booking_id = book(client, user, event_id, tickets=4).json()["id"]

    response = client.post(f"/api/bookings/{booking_id}/cancel", headers=user)

    assert response.status_code == 200
    assert response.json()["status"] == "cancelled"
    assert seats_left(client, admin, event_id) == 10


def test_user_cannot_cancel_someone_elses_booking(app, client):
    event_id = create_open_event(client, admin_headers(app, client), seats=10)
    owner = user_headers(client, email="owner@example.com")
    other = user_headers(client, email="other@example.com")
    booking_id = book(client, owner, event_id).json()["id"]

    response = client.post(f"/api/bookings/{booking_id}/cancel", headers=other)

    assert response.status_code == 403


def test_cancelling_twice_is_rejected(app, client):
    event_id = create_open_event(client, admin_headers(app, client), seats=10)
    user = user_headers(client)
    booking_id = book(client, user, event_id).json()["id"]
    client.post(f"/api/bookings/{booking_id}/cancel", headers=user)

    response = client.post(f"/api/bookings/{booking_id}/cancel", headers=user)

    assert response.status_code == 409


def test_simultaneous_cancellations_restore_seats_once(app, client):
    admin = admin_headers(app, client)
    event_id = create_open_event(client, admin, seats=10)
    user = user_headers(client)
    booking_id = book(client, user, event_id, tickets=4).json()["id"]
    path = f"/api/bookings/{booking_id}/cancel"
    first_writes = Barrier(2, timeout=5)
    worker = local()

    def synchronize_first_write(conn, cursor, statement, parameters, context, executemany):
        if statement.startswith("UPDATE ") and not getattr(worker, "started", False):
            worker.started = True
            first_writes.wait()

    engine = app.state.session_factory.kw["bind"]
    event.listen(engine, "before_cursor_execute", synchronize_first_write)
    try:
        with ThreadPoolExecutor(max_workers=2) as pool:
            responses = list(pool.map(lambda _: client.post(path, headers=user), range(2)))
    finally:
        event.remove(engine, "before_cursor_execute", synchronize_first_write)

    assert sorted(response.status_code for response in responses) == [200, 409]
    assert seats_left(client, admin, event_id) == 10


def test_cannot_cancel_after_event_has_started(app, client):
    event_id = create_open_event(client, admin_headers(app, client), seats=10)
    user = user_headers(client)
    booking_id = book(client, user, event_id).json()["id"]
    move_event_start(app, event_id, datetime.now(UTC).replace(tzinfo=None) - timedelta(minutes=5))

    response = client.post(f"/api/bookings/{booking_id}/cancel", headers=user)

    assert response.status_code == 409


def test_cancel_unknown_booking_returns_404(client):
    assert client.post("/api/bookings/999/cancel", headers=user_headers(client)).status_code == 404
