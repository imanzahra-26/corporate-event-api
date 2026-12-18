"""
Business logic and database operations for the Corporate Event Management API.

All business rules are enforced in this module:
1. Registering for a non-existent event -> 404 Not Found.
2. Registering beyond an event's maximum capacity -> 409 Conflict.
3. Duplicate registration for the same event and email -> 409 Conflict.

API routes in main.py must remain thin and only call functions from here.
"""

from datetime import datetime
from typing import List, Optional

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from models import Event, Registration
from schemas import EventCreate, EventUpdate, RegistrationCreate


# ---------------------------------------------------------------------------
# Event CRUD operations
# ---------------------------------------------------------------------------

def create_event(db: Session, event_data: EventCreate) -> Event:
    """Create and persist a new event."""
    new_event = Event(
        title=event_data.title,
        description=event_data.description,
        date=event_data.date,
        location=event_data.location,
        max_capacity=event_data.max_capacity,
    )
    db.add(new_event)
    db.commit()
    db.refresh(new_event)
    return new_event


def get_events(
    db: Session,
    skip: int = 0,
    limit: int = 10,
    title: Optional[str] = None,
    date: Optional[str] = None,
) -> List[Event]:
    """Return a paginated and optionally filtered list of events.

    - skip and limit provide pagination.
    - title performs a case-insensitive partial match.
    - date filters events whose date starts with the given YYYY-MM-DD string.
    """
    query = db.query(Event)

    if title:
        query = query.filter(Event.title.ilike(f"%{title}%"))

    if date:
        # Accept YYYY-MM-DD and match events on that calendar day.
        try:
            parsed_date = datetime.strptime(date, "%Y-%m-%d")
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="Invalid date format. Expected YYYY-MM-DD.",
            )
        start = parsed_date.replace(hour=0, minute=0, second=0, microsecond=0)
        end = parsed_date.replace(hour=23, minute=59, second=59, microsecond=999999)
        query = query.filter(Event.date >= start, Event.date <= end)

    return query.order_by(Event.id).offset(skip).limit(limit).all()


def get_event(db: Session, event_id: int) -> Event:
    """Return a single event by ID or raise 404 if it does not exist."""
    event = db.query(Event).filter(Event.id == event_id).first()
    if not event:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Event with id {event_id} not found.",
        )
    return event


def update_event(db: Session, event_id: int, event_data: EventUpdate) -> Event:
    """Update an existing event with only the provided fields."""
    event = get_event(db, event_id)

    update_data = event_data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(event, field, value)

    db.commit()
    db.refresh(event)
    return event


def delete_event(db: Session, event_id: int) -> None:
    """Delete an event and its associated registrations."""
    event = get_event(db, event_id)
    db.delete(event)
    db.commit()


# ---------------------------------------------------------------------------
# Registration operations
# ---------------------------------------------------------------------------

def register_for_event(
    db: Session, event_id: int, registration_data: RegistrationCreate
) -> Registration:
    """Register an employee for an event while enforcing all business rules.

    Rules enforced:
    1. Event must exist (404 otherwise).
    2. Event must not be at maximum capacity (409 otherwise).
    3. The same email cannot register twice for the same event (409 otherwise).
    """
    # Rule 1: event must exist.
    event = get_event(db, event_id)

    # Rule 2: capacity limit.
    current_count = (
        db.query(Registration).filter(Registration.event_id == event_id).count()
    )
    if current_count >= event.max_capacity:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Event has reached maximum capacity.",
        )

    # Rule 3: duplicate registration.
    existing = (
        db.query(Registration)
        .filter(
            Registration.event_id == event_id,
            Registration.employee_email == registration_data.employee_email,
        )
        .first()
    )
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="This email is already registered for this event.",
        )

    new_registration = Registration(
        event_id=event_id,
        employee_name=registration_data.employee_name,
        employee_email=registration_data.employee_email,
    )
    db.add(new_registration)
    db.commit()
    db.refresh(new_registration)
    return new_registration


def get_event_registrations(db: Session, event_id: int) -> List[Registration]:
    """Return all registrations for a given event.

    Raises 404 if the event does not exist.
    """
    get_event(db, event_id)
    return (
        db.query(Registration)
        .filter(Registration.event_id == event_id)
        .order_by(Registration.registered_at.asc())
        .all()
    )


def cancel_registration(db: Session, registration_id: int) -> None:
    """Delete a registration by ID or raise 404 if it does not exist."""
    registration = (
        db.query(Registration).filter(Registration.id == registration_id).first()
    )
    if not registration:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Registration with id {registration_id} not found.",
        )
    db.delete(registration)
    db.commit()