from datetime import datetime, timedelta, timezone
from tests.test_events import get_auth_headers, sample_event_payload


def test_user_can_book_tickets_and_reduces_seats(client):
    admin_headers = get_auth_headers(client, "admin@example.com", is_admin=True)
    user_headers = get_auth_headers(client, "user@example.com", is_admin=False)

    event_res = client.post(
        "/api/events",
        json=sample_event_payload("EVT-BOOK", price=250.0),
        headers=admin_headers,
    )
    event_id = event_res.json()["id"]

    book_res = client.post(
        f"/api/events/{event_id}/book",
        json={"tickets": 3},
        headers=user_headers,
    )
    assert book_res.status_code == 201
    booking = book_res.json()
    assert booking["tickets"] == 3
    assert booking["total_price"] == 750.0
    assert booking["status"] == "confirmed"

    # Verify seats decreased from 100 to 97
    events_res = client.get("/api/events", headers=user_headers)
    assert events_res.json()[0]["seats_available"] == 97


def test_book_invalid_ticket_counts_rejected(client):
    admin_headers = get_auth_headers(client, "admin@example.com", is_admin=True)
    user_headers = get_auth_headers(client, "user@example.com", is_admin=False)

    payload = sample_event_payload("EVT-LIMIT")
    payload["seats_available"] = 5
    event_id = client.post("/api/events", json=payload, headers=admin_headers).json()["id"]

    # Zero tickets
    res_zero = client.post(
        f"/api/events/{event_id}/book", json={"tickets": 0}, headers=user_headers
    )
    assert res_zero.status_code in (400, 422)

    # Exceeding available seats
    res_over = client.post(
        f"/api/events/{event_id}/book", json={"tickets": 6}, headers=user_headers
    )
    assert res_over.status_code == 400


def test_cannot_book_past_event(client):
    admin_headers = get_auth_headers(client, "admin@example.com", is_admin=True)
    user_headers = get_auth_headers(client, "user@example.com", is_admin=False)

    event_id = client.post(
        "/api/events",
        json=sample_event_payload("EVT-OLD", days_ahead=-1),
        headers=admin_headers,
    ).json()["id"]

    res = client.post(
        f"/api/events/{event_id}/book", json={"tickets": 1}, headers=user_headers
    )
    assert res.status_code == 400


def test_admin_can_add_seats_regular_user_cannot(client):
    admin_headers = get_auth_headers(client, "admin@example.com", is_admin=True)
    user_headers = get_auth_headers(client, "user@example.com", is_admin=False)

    event_id = client.post(
        "/api/events", json=sample_event_payload("EVT-SEATS"), headers=admin_headers
    ).json()["id"]

    # Regular user forbidden
    user_res = client.post(
        f"/api/events/{event_id}/add-seats", json={"seats": 50}, headers=user_headers
    )
    assert user_res.status_code == 403

    # Admin succeeds
    admin_res = client.post(
        f"/api/events/{event_id}/add-seats", json={"seats": 50}, headers=admin_headers
    )
    assert admin_res.status_code == 200
    assert admin_res.json()["seats_available"] == 150


def test_user_can_view_and_cancel_own_booking_only_once(client):
    admin_headers = get_auth_headers(client, "admin@example.com", is_admin=True)
    user1_headers = get_auth_headers(client, "user1@example.com", is_admin=False)
    user2_headers = get_auth_headers(client, "user2@example.com", is_admin=False)

    event_id = client.post(
        "/api/events", json=sample_event_payload("EVT-CANCEL"), headers=admin_headers
    ).json()["id"]

    booking_id = client.post(
        f"/api/events/{event_id}/book", json={"tickets": 4}, headers=user1_headers
    ).json()["id"]

    # View /api/bookings/me
    my_bookings = client.get("/api/bookings/me", headers=user1_headers).json()
    assert len(my_bookings) == 1
    assert my_bookings[0]["id"] == booking_id

    # Another user cannot cancel user1's booking
    other_cancel = client.post(
        f"/api/bookings/{booking_id}/cancel", headers=user2_headers
    )
    assert other_cancel.status_code == 403

    # Owner cancels booking -> seats restored from 96 back to 100
    cancel_res = client.post(
        f"/api/bookings/{booking_id}/cancel", headers=user1_headers
    )
    assert cancel_res.status_code == 200
    assert cancel_res.json()["status"] == "cancelled"

    events_res = client.get("/api/events", headers=user1_headers)
    assert events_res.json()[0]["seats_available"] == 100

    # Cannot cancel twice
    second_cancel = client.post(
        f"/api/bookings/{booking_id}/cancel", headers=user1_headers
    )
    assert second_cancel.status_code == 400
