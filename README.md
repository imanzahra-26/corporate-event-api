# Corporate Event Management API

FastAPI + SQL Server backend for Acme Corp's internal Event Management System.

## Features
- Event CRUD: POST /events, GET /events, GET /events/{id}, PUT /events/{id}, DELETE /events/{id}
- Registrations: POST /events/{id}/registrations, GET /events/{id}/registrations, DELETE /registrations/{id}
- Business rules enforced in services.py:
  - Non-existent event -> 404
  - Event at max capacity -> 409
  - Duplicate email for same event -> 409
- Pydantic validation: empty title rejected, capacity > 0, valid date, valid email
- JWT authentication: write endpoints require token, GET endpoints public
- Pagination: skip and limit
- Search/filter: title (case-insensitive partial) and date (YYYY-MM-DD)
- Swagger docs at /docs
- pytest test suite (6 tests)

## Tech Stack
FastAPI, SQLAlchemy 2.0, Pydantic v2, pymssql, SQL Server Express, python-jose, passlib, pytest.

Note: The assignment specifies PostgreSQL. SQL Server Express was used locally because of local environment constraints; SQLAlchemy ORM logic is identical.

## Installation
1. Clone repo:
   git clone https://github.com/imanzahra-26/corporate-event-api.git
   cd corporate-event-api
2. Create and activate virtualenv:
   python -m venv venv
   .\venv\Scripts\activate
3. Install dependencies:
   pip install -r requirements.txt

## Database Configuration
Create a .env file in the project root:
DB_SERVER=localhost
DB_PORT=1433
DB_USER=sa
DB_PASSWORD=NewPassword123
DB_NAME=EventDB
JWT_SECRET_KEY=acme-corp-super-secret-key-change-in-production-2026
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=60

Make sure SQL Server has TCP/IP enabled on port 1433, mixed authentication enabled, and database EventDB exists.

## Create tables
python -c "from db import Base, engine; import models; Base.metadata.create_all(bind=engine)"

## Run the API
uvicorn main:app --reload
Open http://127.0.0.1:8000/docs

## Run tests
python -m pytest -v

## Project structure
- db.py: database engine, session, Base, get_db
- models.py: Event, Registration, User models
- schemas.py: Pydantic create/update/response schemas
- services.py: business logic and all 3 registration rules
- auth.py: password hashing and JWT
- main.py: thin FastAPI routes
- tests/test_api.py: pytest tests
