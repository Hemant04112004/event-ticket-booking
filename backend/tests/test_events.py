from datetime import datetime, timedelta, timezone


def get_auth_headers(client, email: str, is_admin: bool = False):
    client.post(
        "/api/auth/register",
        json={
            "name": "Test User",
            "email": email,
            "password": "StrongPassword123!",
            "is_admin": is_admin,
        },
    )
    res = client.post(
        "/api/auth/login",
        json={"email": email, "password": "StrongPassword123!"},
    )
    token = res.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def sample_event_payload(code="EVT-101", days_ahead=10, price=500.0):
    event_date = (datetime.now(timezone.utc) + timedelta(days=days_ahead)).isoformat()
    return {
        "event_code": code,
        "name": "Indie Music Night",
        "venue": "Pune Arena",
        "category": "concert",
        "date_time": event_date,
        "ticket_price": price,
        "seats_available": 100,
    }


def test_admin_can_create_event(client):
    admin_headers = get_auth_headers(client, "admin@example.com", is_admin=True)
    response = client.post(
        "/api/events", json=sample_event_payload(), headers=admin_headers
    )
    assert response.status_code == 201
    data = response.json()
    assert data["event_code"] == "EVT-101"
    assert data["seats_available"] == 100


def test_regular_user_cannot_create_event(client):
    user_headers = get_auth_headers(client, "user@example.com", is_admin=False)
    response = client.post(
        "/api/events", json=sample_event_payload(), headers=user_headers
    )
    assert response.status_code == 403


def test_duplicate_event_code_rejected(client):
    admin_headers = get_auth_headers(client, "admin@example.com", is_admin=True)
    client.post("/api/events", json=sample_event_payload("EVT-DUP"), headers=admin_headers)
    response = client.post(
        "/api/events", json=sample_event_payload("EVT-DUP"), headers=admin_headers
    )
    assert response.status_code == 400


def test_list_upcoming_events_excludes_past(client):
    admin_headers = get_auth_headers(client, "admin@example.com", is_admin=True)
    user_headers = get_auth_headers(client, "user@example.com", is_admin=False)

    client.post(
        "/api/events",
        json=sample_event_payload("EVT-FUTURE", days_ahead=5),
        headers=admin_headers,
    )
    client.post(
        "/api/events",
        json=sample_event_payload("EVT-PAST", days_ahead=-2),
        headers=admin_headers,
    )

    response = client.get("/api/events", headers=user_headers)
    assert response.status_code == 200
    events = response.json()
    assert len(events) == 1
    assert events[0]["event_code"] == "EVT-FUTURE"


def test_search_events_by_category_and_price(client):
    admin_headers = get_auth_headers(client, "admin@example.com", is_admin=True)
    user_headers = get_auth_headers(client, "user@example.com", is_admin=False)

    e1 = sample_event_payload("EVT-1", price=300.0)
    e1["category"] = "concert"
    e2 = sample_event_payload("EVT-2", price=1500.0)
    e2["category"] = "conference"

    client.post("/api/events", json=e1, headers=admin_headers)
    client.post("/api/events", json=e2, headers=admin_headers)

    response = client.get(
        "/api/events/search?category=concert&max_price=500", headers=user_headers
    )
    assert response.status_code == 200
    results = response.json()
    assert len(results) == 1
    assert results[0]["event_code"] == "EVT-1"


def test_admin_can_update_and_delete_event(client):
    admin_headers = get_auth_headers(client, "admin@example.com", is_admin=True)
    create_res = client.post(
        "/api/events", json=sample_event_payload("EVT-EDIT"), headers=admin_headers
    )
    event_id = create_res.json()["id"]

    update_payload = sample_event_payload("EVT-EDIT", price=750.0)
    update_payload["name"] = "Updated Concert Name"
    put_res = client.put(
        f"/api/events/{event_id}", json=update_payload, headers=admin_headers
    )
    assert put_res.status_code == 200
    assert put_res.json()["name"] == "Updated Concert Name"

    del_res = client.delete(f"/api/events/{event_id}", headers=admin_headers)
    assert del_res.status_code == 204
