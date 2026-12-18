"""
Pydantic schemas for the Corporate Event Management API.

This module defines request and response schemas for events and registrations.
Separate schemas are used for creation, updates, and responses so that:
- Input validation is strict where required (e.g., create).
- Partial updates are allowed (all fields optional in update schemas).
- Response schemas control exactly what is returned to clients and enable
  ORM mode via `from_attributes=True`.
"""

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, EmailStr, Field


# ---------------------------------------------------------------------------
# Event schemas
# ---------------------------------------------------------------------------

class EventBase(BaseModel):
    """Shared fields and validation rules for event schemas."""

    title: str = Field(
        ...,
        min_length=1,
        max_length=200,
        description="Event title. Cannot be empty.",
        examples=["Python Workshop 2026"],
    )
    description: Optional[str] = Field(
        default=None,
        max_length=1000,
        description="Optional event description.",
        examples=["Hands-on workshop covering FastAPI and SQLAlchemy."],
    )
    date: datetime = Field(
        ...,
        description="Event date and time in ISO 8601 format.",
        examples=["2026-11-20T10:00:00"],
    )
    location: str = Field(
        ...,
        min_length=1,
        max_length=200,
        description="Event venue or location.",
        examples=["Acme Corp HQ, Room 4B"],
    )
    max_capacity: int = Field(
        ...,
        gt=0,
        description="Maximum number of attendees. Must be greater than zero.",
        examples=[50],
    )


class EventCreate(EventBase):
    """Schema for creating a new event (POST /events)."""

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "title": "Python Workshop 2026",
                "description": "Hands-on workshop covering FastAPI and SQLAlchemy.",
                "date": "2026-11-20T10:00:00",
                "location": "Acme Corp HQ, Room 4B",
                "max_capacity": 50,
            }
        }
    )


class EventUpdate(BaseModel):
    """Schema for updating an event (PUT /events/{id}).

    All fields are optional so partial updates are supported.
    """

    title: Optional[str] = Field(
        default=None,
        min_length=1,
        max_length=200,
        description="New event title. Cannot be empty if provided.",
    )
    description: Optional[str] = Field(
        default=None,
        max_length=1000,
        description="New event description.",
    )
    date: Optional[datetime] = Field(
        default=None,
        description="New event date and time.",
    )
    location: Optional[str] = Field(
        default=None,
        min_length=1,
        max_length=200,
        description="New event location.",
    )
    max_capacity: Optional[int] = Field(
        default=None,
        gt=0,
        description="New maximum capacity. Must be greater than zero.",
    )

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "title": "Updated Python Workshop 2026",
                "max_capacity": 75,
            }
        }
    )


class EventResponse(EventBase):
    """Schema for event responses (GET /events, GET /events/{id}, etc.)."""

    id: int = Field(..., description="Unique event ID.")

    model_config = ConfigDict(from_attributes=True)


# ---------------------------------------------------------------------------
# Registration schemas
# ---------------------------------------------------------------------------

class RegistrationCreate(BaseModel):
    """Schema for registering an employee for an event."""

    employee_name: str = Field(
        ...,
        min_length=1,
        max_length=150,
        description="Full name of the employee.",
        examples=["Jane Doe"],
    )
    employee_email: EmailStr = Field(
        ...,
        description="Valid email address of the employee.",
        examples=["jane.doe@acme.com"],
    )

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "employee_name": "Jane Doe",
                "employee_email": "jane.doe@acme.com",
            }
        }
    )


class RegistrationResponse(BaseModel):
    """Schema for registration responses."""

    id: int = Field(..., description="Unique registration ID.")
    event_id: int = Field(..., description="ID of the event.")
    employee_name: str = Field(..., description="Employee full name.")
    employee_email: EmailStr = Field(..., description="Employee email.")
    registered_at: datetime = Field(
        ..., description="Timestamp when the registration was created."
    )

    model_config = ConfigDict(from_attributes=True)
    # ---------------------------------------------------------------------------
# Auth schemas
# ---------------------------------------------------------------------------

class UserCreate(BaseModel):
    """Schema for registering a new API user."""

    username: str = Field(..., min_length=3, max_length=100)
    password: str = Field(..., min_length=6, max_length=100)


class Token(BaseModel):
    """Schema for JWT token response."""

    access_token: str
    token_type: str = "bearer"