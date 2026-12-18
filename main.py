"""
FastAPI application entry point for the Corporate Event Management API.

Routes in this module remain thin: they parse request data, obtain a database
session through the `get_db` dependency, and delegate all business logic to
`services.py`. This keeps the API layer focused on HTTP concerns while the
service layer enforces the business rules.

Authentication:
- Write endpoints (POST/PUT/DELETE) require a valid JWT Bearer token.
- Read endpoints (GET) remain public.
"""

from typing import List, Optional

from fastapi import Depends, FastAPI, HTTPException, Query, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

import services
from auth import (
    create_access_token,
    get_current_user,
    hash_password,
    verify_password,
)
from db import get_db
from models import User
from schemas import (
    EventCreate,
    EventResponse,
    EventUpdate,
    RegistrationCreate,
    RegistrationResponse,
    Token,
    UserCreate,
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
# Auth endpoints
# ---------------------------------------------------------------------------

@app.post(
    "/auth/register",
    response_model=Token,
    status_code=status.HTTP_201_CREATED,
    tags=["Auth"],
    summary="Register a new user",
    description="Create a new API user and return a JWT access token.",
)
def register_user(user_data: UserCreate, db: Session = Depends(get_db)):
    """Create a new API user and return an access token."""
    existing = db.query(User).filter(User.username == user_data.username).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Username already registered.",
        )
    user = User(
        username=user_data.username,
        hashed_password=hash_password(user_data.password),
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    token = create_access_token({"sub": user.username})
    return Token(access_token=token)


@app.post(
    "/auth/login",
    response_model=Token,
    tags=["Auth"],
    summary="Login and get access token",
    description="Authenticate with username and password to receive a JWT token.",
)
def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db),
):
    """Authenticate a user and return a JWT access token."""
    user = db.query(User).filter(User.username == form_data.username).first()
    if not user or not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    token = create_access_token({"sub": user.username})
    return Token(access_token=token)


# ---------------------------------------------------------------------------
# Event endpoints
# ---------------------------------------------------------------------------

@app.post(
    "/events",
    response_model=EventResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["Events"],
    summary="Create a new event",
    description="Create a new corporate event. Requires authentication.",
)
def create_event(
    event_data: EventCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Create a new event and return the created event (auth required)."""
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
    """Return a paginated and optionally filtered list of events (public)."""
    return services.get_events(db, skip=skip, limit=limit, title=title, date=date)


@app.get(
    "/events/{event_id}",
    response_model=EventResponse,
    tags=["Events"],
    summary="Get a single event",
    description="Retrieve a specific event by its ID. Returns 404 if not found.",
)
def get_event(event_id: int, db: Session = Depends(get_db)):
    """Return a single event by ID (public)."""
    return services.get_event(db, event_id)


@app.put(
    "/events/{event_id}",
    response_model=EventResponse,
    tags=["Events"],
    summary="Update an event",
    description="Update an existing event. Only provided fields are changed. Requires authentication.",
)
def update_event(
    event_id: int,
    event_data: EventUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Update an event by ID and return the updated event (auth required)."""
    return services.update_event(db, event_id, event_data)


@app.delete(
    "/events/{event_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    tags=["Events"],
    summary="Delete an event",
    description="Delete an event and all its registrations. Returns 204 on success. Requires authentication.",
)
def delete_event(
    event_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Delete an event by ID (auth required)."""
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
        "409 if the event is at capacity, or 409 if the email is already registered. "
        "Requires authentication."
    ),
)
def register_for_event(
    event_id: int,
    registration_data: RegistrationCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Register an employee for an event (auth required)."""
    return services.register_for_event(db, event_id, registration_data)


@app.get(
    "/events/{event_id}/registrations",
    response_model=List[RegistrationResponse],
    tags=["Registrations"],
    summary="List registrations for an event",
    description="Return all registrations for a specific event. Returns 404 if the event does not exist.",
)
def get_event_registrations(event_id: int, db: Session = Depends(get_db)):
    """Return all registrations for a given event (public)."""
    return services.get_event_registrations(db, event_id)


@app.delete(
    "/registrations/{registration_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    tags=["Registrations"],
    summary="Cancel a registration",
    description="Cancel an existing registration by its ID. Returns 204 on success. Requires authentication.",
)
def cancel_registration(
    registration_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Cancel a registration by ID (auth required)."""
    services.cancel_registration(db, registration_id)
    return None