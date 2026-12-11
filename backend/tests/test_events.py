"""Event management: creation, listing, searching, updating and deleting."""

from datetime import UTC, datetime, timedelta

from tests.conftest import admin_headers, user_headers


def iso_in(days=0, hours=0):
    return (datetime.now(UTC) + timedelta(days=days, hours=hours)).isoformat()


def event_payload(**overrides):
    payload = {
        "code": "EVT-001",
        "name": "Rock Night",
        "venue": "Main Arena",
        "category": "concert",
        "starts_at": iso_in(days=10),
        "price": 49.5,
        "seats_available": 100,
    }
    payload.update(overrides)
    return payload


def create_event(client, headers, **overrides):
    return client.post("/api/events", json=event_payload(**overrides), headers=headers)


# --- creation -------------------------------------------------------------


def test_admin_can_create_event(app, client):
    headers = admin_headers(app, client)

    response = create_event(client, headers)

    assert response.status_code == 201
    body = response.json()
    assert body["id"] > 0
    assert body["code"] == "EVT-001"
    assert body["seats_available"] == 100


def test_regular_user_cannot_create_event(client):
    headers = user_headers(client)

    response = create_event(client, headers)

    assert response.status_code == 403


def test_create_event_requires_authentication(client):
    response = client.post("/api/events", json=event_payload())

    assert response.status_code == 401


def test_create_event_rejects_duplicate_code(app, client):
    headers = admin_headers(app, client)
    create_event(client, headers)

    response = create_event(client, headers, name="Another Name")

    assert response.status_code == 409
    assert "code" in response.json()["detail"].lower()


def test_create_event_rejects_negative_seats_and_price(app, client):
    headers = admin_headers(app, client)

    assert create_event(client, headers, code="A", seats_available=-1).status_code == 422
    assert create_event(client, headers, code="B", price=-5).status_code == 422


# --- listing --------------------------------------------------------------


def test_list_returns_only_upcoming_events_in_start_order(app, client):
    headers = admin_headers(app, client)
    create_event(client, headers, code="LATE", starts_at=iso_in(days=20))
    create_event(client, headers, code="EARLY", starts_at=iso_in(days=2))
    create_event(client, headers, code="PAST", starts_at=iso_in(days=-2))

    response = client.get("/api/events", headers=headers)

    assert response.status_code == 200
    assert [event["code"] for event in response.json()] == ["EARLY", "LATE"]


def test_management_list_includes_past_events_and_requires_admin(app, client):
    admin = admin_headers(app, client)
    create_event(client, admin, code="PAST", starts_at=iso_in(days=-2))
    create_event(client, admin, code="FUTURE")

    response = client.get("/api/events/manage", headers=admin)

    assert response.status_code == 200
    assert [event["code"] for event in response.json()] == ["PAST", "FUTURE"]
    assert client.get("/api/events/manage", headers=user_headers(client)).status_code == 403


# --- searching ------------------------------------------------------------


def seed_catalogue(client, headers):
    create_event(client, headers, code="C1", name="Jazz Evening", venue="Blue Hall",
                 category="concert", starts_at=iso_in(days=3), price=30)
    create_event(client, headers, code="C2", name="Tech Summit", venue="Expo Centre",
                 category="conference", starts_at=iso_in(days=15), price=200)
    create_event(client, headers, code="C3", name="Cup Final", venue="Blue Stadium",
                 category="sports", starts_at=iso_in(days=30), price=80)


def codes(response):
    return sorted(event["code"] for event in response.json())


def test_search_by_name_is_case_insensitive_substring(app, client):
    headers = admin_headers(app, client)
    seed_catalogue(client, headers)

    response = client.get("/api/events/search?name=JAZZ", headers=headers)

    assert codes(response) == ["C1"]


def test_search_by_venue(app, client):
    headers = admin_headers(app, client)
    seed_catalogue(client, headers)

    response = client.get("/api/events/search?venue=blue", headers=headers)

    assert codes(response) == ["C1", "C3"]


def test_search_by_category(app, client):
    headers = admin_headers(app, client)
    seed_catalogue(client, headers)

    response = client.get("/api/events/search?category=conference", headers=headers)

    assert codes(response) == ["C2"]


def test_search_by_date_range(app, client):
    headers = admin_headers(app, client)
    seed_catalogue(client, headers)
    date_from = iso_in(days=10)[:10]
    date_to = iso_in(days=31)[:10]

    response = client.get(
        f"/api/events/search?date_from={date_from}&date_to={date_to}", headers=headers
    )

    assert codes(response) == ["C2", "C3"]


def test_search_by_price_range(app, client):
    headers = admin_headers(app, client)
    seed_catalogue(client, headers)

    response = client.get("/api/events/search?min_price=50&max_price=100", headers=headers)

    assert codes(response) == ["C3"]


def test_search_combines_filters_and_excludes_past_events(app, client):
    headers = admin_headers(app, client)
    seed_catalogue(client, headers)
    create_event(client, headers, code="OLD", name="Jazz Archive", starts_at=iso_in(days=-1))

    response = client.get("/api/events/search?name=jazz&max_price=100", headers=headers)

    assert codes(response) == ["C1"]


# --- updating -------------------------------------------------------------


def test_admin_can_update_event_details(app, client):
    headers = admin_headers(app, client)
    event_id = create_event(client, headers).json()["id"]

    response = client.put(
        f"/api/events/{event_id}", json={"name": "Rock Night Deluxe", "price": 60}, headers=headers
    )

    assert response.status_code == 200
    assert response.json()["name"] == "Rock Night Deluxe"
    assert response.json()["price"] == 60
    assert response.json()["code"] == "EVT-001"


def test_update_rejects_null_fields_without_changing_event(app, client):
    headers = admin_headers(app, client)
    event_id = create_event(client, headers).json()["id"]

    response = client.put(f"/api/events/{event_id}", headers=headers, json={"name": None, "price": 60})

    assert response.status_code == 422
    event, = client.get("/api/events", headers=headers).json()
    assert event["name"] == "Rock Night"
    assert event["price"] == 49.5


def test_update_rejects_code_used_by_another_event(app, client):
    headers = admin_headers(app, client)
    create_event(client, headers, code="TAKEN")
    event_id = create_event(client, headers, code="MINE").json()["id"]

    response = client.put(f"/api/events/{event_id}", json={"code": "TAKEN"}, headers=headers)

    assert response.status_code == 409


def test_update_may_keep_own_code(app, client):
    headers = admin_headers(app, client)
    event_id = create_event(client, headers, code="SAME").json()["id"]

    response = client.put(f"/api/events/{event_id}", json={"code": "SAME"}, headers=headers)

    assert response.status_code == 200


def test_update_unknown_event_returns_404(app, client):
    headers = admin_headers(app, client)

    response = client.put("/api/events/999", json={"name": "x"}, headers=headers)

    assert response.status_code == 404


def test_regular_user_cannot_update_event(app, client):
    headers = admin_headers(app, client)
    event_id = create_event(client, headers).json()["id"]

    response = client.put(
        f"/api/events/{event_id}", json={"name": "Hacked"}, headers=user_headers(client)
    )

    assert response.status_code == 403


# --- deleting -------------------------------------------------------------


def test_admin_can_delete_event(app, client):
    headers = admin_headers(app, client)
    event_id = create_event(client, headers).json()["id"]

    response = client.delete(f"/api/events/{event_id}", headers=headers)

    assert response.status_code == 204
    assert client.get("/api/events", headers=headers).json() == []


def test_delete_unknown_event_returns_404(app, client):
    headers = admin_headers(app, client)

    assert client.delete("/api/events/999", headers=headers).status_code == 404


def test_regular_user_cannot_delete_event(app, client):
    headers = admin_headers(app, client)
    event_id = create_event(client, headers).json()["id"]

    response = client.delete(f"/api/events/{event_id}", headers=user_headers(client))

    assert response.status_code == 403
