"""
models.py
---------
SQLAlchemy ORM models for the Corporate Event Management API.
Defines the Event, Registration, and User database tables.
"""

from datetime import datetime
from sqlalchemy import (
    Boolean,
    Column,
    DateTime,
    ForeignKey,
    Integer,
    String,
    UniqueConstraint,
)
from sqlalchemy.orm import relationship
from db import Base


class Event(Base):
    """
    Event table stores corporate events.

    Attributes:
        id: Primary key event ID.
        title: Event title (required, not empty).
        description: Optional details about the event.
        date: Date and time when the event happens.
        location: Venue where the event takes place.
        max_capacity: Maximum number of attendees allowed.
    """

    __tablename__ = "events"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False)
    description = Column(String(1000), nullable=True)
    date = Column(DateTime, nullable=False)
    location = Column(String(200), nullable=False)
    max_capacity = Column(Integer, nullable=False)

    # Relationship: one event has many registrations.
    # If an event is deleted, all its registrations are deleted too.
    registrations = relationship(
        "Registration",
        back_populates="event",
        cascade="all, delete-orphan",
    )


class Registration(Base):
    """
    Registration table stores attendee registrations for events.

    Attributes:
        id: Primary key registration ID.
        event_id: Foreign key pointing to the events table.
        employee_name: Name of the employee registering.
        employee_email: Email of the employee registering.
        registered_at: Timestamp when registration was created.
    """

    __tablename__ = "registrations"

    id = Column(Integer, primary_key=True, index=True)
    event_id = Column(
        Integer,
        ForeignKey("events.id", ondelete="CASCADE"),
        nullable=False,
    )
    employee_name = Column(String(150), nullable=False)
    employee_email = Column(String(200), nullable=False)
    registered_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    # Relationship back to Event
    event = relationship("Event", back_populates="registrations")

    # Database-level rule: one employee email cannot register twice for the same event
    __table_args__ = (
        UniqueConstraint("event_id", "employee_email", name="uq_event_email"),
    )


class User(Base):
    """
    User table stores API users for JWT authentication.

    Attributes:
        id: Primary key user ID.
        username: Unique username for login.
        hashed_password: Bcrypt-hashed password (never store plain text).
        is_active: Flag to enable/disable a user account.
    """

    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(100), unique=True, nullable=False, index=True)
    hashed_password = Column(String(255), nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)