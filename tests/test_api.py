"""
Pytest tests for the Corporate Event Management API.

Tests cover event CRUD, registrations, all three business rules, and
validation errors. Uses FastAPI TestClient against the real database.
"""

import pytest
from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

TOKEN = None


def auth_headers():
    """Return Authorization header if token is available."""
    return {"Authorization": f"Bearer {TOKEN}"} if TOKEN else {}


@pytest.fixture(scope="module", autouse=True)
def setup_user():
    """Register and login a test user once for the whole module."""
    global TOKEN
    username = "pytest_user"
    password = "pytest123"
    res = client.post("/auth/register", json={"username": username, "password": password})
    if res.status_code == 409:
        res = client.post(
            "/auth/login",
            data={"username": username, "password": password},
        )
    TOKEN = res.json().get("access_token")


def test_create_event():
    """POST /events creates an event and returns 201."""
    res = client.post(
        "/events",
        json={
            "title": "Pytest Event",
            "description": "Test event",
            "date": "2026-12-01T10:00:00",
            "location": "Test Room",
            "max_capacity": 2,
        },
        headers=auth_headers(),
    )
    assert res.status_code == 201
    assert res.json()["title"] == "Pytest Event"


def test_list_events():
    """GET /events returns 200 and a list."""
    res = client.get("/events")
    assert res.status_code == 200
    assert isinstance(res.json(), list)


def test_validation_empty_title():
    """POST /events with empty title returns 422."""
    res = client.post(
        "/events",
        json={
            "title": "",
            "date": "2026-12-01T10:00:00",
            "location": "Room",
            "max_capacity": 5,
        },
        headers=auth_headers(),
    )
    assert res.status_code == 422


def test_validation_zero_capacity():
    """POST /events with max_capacity 0 returns 422."""
    res = client.post(
        "/events",
        json={
            "title": "Bad Capacity",
            "date": "2026-12-01T10:00:00",
            "location": "Room",
            "max_capacity": 0,
        },
        headers=auth_headers(),
    )
    assert res.status_code == 422


def test_register_nonexistent_event():
    """Registering for a non-existent event returns 404."""
    res = client.post(
        "/events/99999/registrations",
        json={"employee_name": "Ghost", "employee_email": "ghost@acme.com"},
        headers=auth_headers(),
    )
    assert res.status_code == 404


def test_full_registration_flow_and_rules():
    """Test capacity limit and duplicate registration rules end to end."""
    # Create an event with capacity 1.
    res = client.post(
        "/events",
        json={
            "title": "Tiny Event",
            "date": "2026-12-02T10:00:00",
            "location": "Room A",
            "max_capacity": 1,
        },
        headers=auth_headers(),
    )
    event_id = res.json()["id"]

    # First registration succeeds.
    res = client.post(
        f"/events/{event_id}/registrations",
        json={"employee_name": "One", "employee_email": "one@acme.com"},
        headers=auth_headers(),
    )
    assert res.status_code == 201
    reg_id = res.json()["id"]

    # Capacity reached -> 409.
    res = client.post(
        f"/events/{event_id}/registrations",
        json={"employee_name": "Two", "employee_email": "two@acme.com"},
        headers=auth_headers(),
    )
    assert res.status_code == 409

    # Raise capacity and test duplicate -> 409.
    client.put(f"/events/{event_id}", json={"max_capacity": 5}, headers=auth_headers())
    res = client.post(
        f"/events/{event_id}/registrations",
        json={"employee_name": "One", "employee_email": "one@acme.com"},
        headers=auth_headers(),
    )
    assert res.status_code == 409

    # Cancel registration -> 204.
    res = client.delete(f"/registrations/{reg_id}", headers=auth_headers())
    assert res.status_code == 204

    # Clean up event.
    res = client.delete(f"/events/{event_id}", headers=auth_headers())
    assert res.status_code == 204