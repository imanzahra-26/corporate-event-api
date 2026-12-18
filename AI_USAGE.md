# AI Usage Documentation

## Tools and Models Used
- Claude (Anthropic) - code generation, explanations, debugging help
- ChatGPT (OpenAI) - additional explanations and architecture guidance

## Prompts Used (summary)
- How to structure a FastAPI project with services.py holding business logic
- How to enforce duplicate registration and capacity rules with 409 and non-existent event with 404
- How to use SQLAlchemy URL.create for pymssql with special characters in password
- How to write pytest tests for FastAPI endpoints including 404/409/422 cases
- How to add JWT authentication with OAuth2PasswordBearer and protect only write routes
- How to fix MSSQL pagination error requiring order_by with OFFSET/LIMIT

## Configuration
- Windows, VS Code, Python 3.13, virtualenv
- Database: SQL Server Express (localhost, port 1433, EventDB)
- AI outputs were reviewed, adapted, and tested. All submitted code is understood and explainable.
