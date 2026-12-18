"""
FastAPI application entry point for the Corporate Event Management API.

Routes in this module remain thin: they parse request data, obtain a database
session through the `get_db` dependency, and delegate all business logic to
`services.py`. This keeps the API layer focused on HTTP concerns while the
service layer enforces the business rules.
"""

from typing import List, Optional

from fastapi import Depends, FastAPI, Query, status
from sqlalchemy.orm import Session

import services
from db import get_db
from schemas import (
    EventCreate,
    EventResponse,
    EventUpdate,
    RegistrationCreate,
    RegistrationResponse,
)

app = FastAPI(
    title="Corporate Event Management API",
    description=(
        "Backend API for Acme Corp's internal Event Management System. "
        "Supports event CRUD, event registrations, and enforces business rules "
        "for capacity, duplicates, and non-existent events."
    ),
    version="1.0.0",
)


# ---------------------------------------------------------------------------
# Event endpoints
# ---------------------------------------------------------------------------

@app.post(
    "/events",
    response_model=EventResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["Events"],
    summary="Create a new event",
    description="Create a new corporate event with title, date, location, and capacity.",
)
def create_event(event_data: EventCreate, db: Session = Depends(get_db)):
    """Create a new event and return the created event."""
    return services.create_event(db, event_data)


@app.get(
    "/events",
    response_model=List[EventResponse],
    tags=["Events"],
    summary="List events",
    description=(
        "Retrieve events with optional pagination and filtering by title or date. "
        "Use skip and limit for pagination. Use title for case-insensitive partial "
        "matching. Use date in YYYY-MM-DD format to filter by calendar day."
    ),
)
def list_events(
    skip: int = Query(0, ge=0, description="Number of events to skip."),
    limit: int = Query(10, ge=1, le=100, description="Maximum number of events to return."),
    title: Optional[str] = Query(None, description="Case-insensitive partial title match."),
    date: Optional[str] = Query(None, description="Filter by date in YYYY-MM-DD format."),
    db: Session = Depends(get_db),
):
    """Return a paginated and optionally filtered list of events."""
    return services.get_events(db, skip=skip, limit=limit, title=title, date=date)


@app.get(
    "/events/{event_id}",
    response_model=EventResponse,
    tags=["Events"],
    summary="Get a single event",
    description="Retrieve a specific event by its ID. Returns 404 if not found.",
)
def get_event(event_id: int, db: Session = Depends(get_db)):
    """Return a single event by ID."""
    return services.get_event(db, event_id)


@app.put(
    "/events/{event_id}",
    response_model=EventResponse,
    tags=["Events"],
    summary="Update an event",
    description="Update an existing event. Only provided fields are changed.",
)
def update_event(event_id: int, event_data: EventUpdate, db: Session = Depends(get_db)):
    """Update an event by ID and return the updated event."""
    return services.update_event(db, event_id, event_data)


@app.delete(
    "/events/{event_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    tags=["Events"],
    summary="Delete an event",
    description="Delete an event and all its registrations. Returns 204 on success.",
)
def delete_event(event_id: int, db: Session = Depends(get_db)):
    """Delete an event by ID."""
    services.delete_event(db, event_id)
    return None


# ---------------------------------------------------------------------------
# Registration endpoints
# ---------------------------------------------------------------------------

@app.post(
    "/events/{event_id}/registrations",
    response_model=RegistrationResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["Registrations"],
    summary="Register for an event",
    description=(
        "Register an employee for an event. Returns 404 if the event does not exist, "
        "409 if the event is at capacity, or 409 if the email is already registered."
    ),
)
def register_for_event(
    event_id: int,
    registration_data: RegistrationCreate,
    db: Session = Depends(get_db),
):
    """Register an employee for an event."""
    return services.register_for_event(db, event_id, registration_data)


@app.get(
    "/events/{event_id}/registrations",
    response_model=List[RegistrationResponse],
    tags=["Registrations"],
    summary="List registrations for an event",
    description="Return all registrations for a specific event. Returns 404 if the event does not exist.",
)
def get_event_registrations(event_id: int, db: Session = Depends(get_db)):
    """Return all registrations for a given event."""
    return services.get_event_registrations(db, event_id)


@app.delete(
    "/registrations/{registration_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    tags=["Registrations"],
    summary="Cancel a registration",
    description="Cancel an existing registration by its ID. Returns 204 on success.",
)
def cancel_registration(registration_id: int, db: Session = Depends(get_db)):
    """Cancel a registration by ID."""
    services.cancel_registration(db, registration_id)
    return None