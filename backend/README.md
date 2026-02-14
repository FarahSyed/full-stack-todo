# Backend - Todo App API

FastAPI backend with JWT authentication and PostgreSQL database.

## Stack

- **Python 3.11**
- **FastAPI** - Modern web framework
- **SQLModel** - ORM for database operations
- **Neon PostgreSQL** - Serverless PostgreSQL database
- **PyJWT** - JWT token generation and verification
- **Better Auth** - Authentication integration

## Setup

1. Create virtual environment:
```bash
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Configure environment variables in `.env`:
```env
DATABASE_URL=postgresql://...
BETTER_AUTH_SECRET=your-secret-key-here
```

## Running

```bash
uvicorn main:app --reload --port 8000
```

API will be available at: http://localhost:8000

## API Documentation

- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## Authentication

Uses JWT tokens for API authentication:
- Frontend generates JWT from Better Auth session
- Backend verifies JWT signature and user ownership
- All `/api/{user_id}/*` endpoints require valid JWT
- User ID in URL must match JWT claims

## Project Structure

```
backend/
├── main.py              # FastAPI app entry point
├── models.py            # SQLModel database models
├── db.py                # Database connection
├── routes/
│   └── tasks.py         # Task CRUD endpoints
├── schemas/             # Pydantic request/response models
├── services/            # Business logic
└── utils/
    └── jwt_auth.py      # JWT verification
```

## API Endpoints

### Tasks
- `GET /api/{user_id}/tasks` - List user's tasks
- `POST /api/{user_id}/tasks` - Create task
- `GET /api/{user_id}/tasks/{id}` - Get task
- `PUT /api/{user_id}/tasks/{id}` - Update task
- `DELETE /api/{user_id}/tasks/{id}` - Delete task
- `PATCH /api/{user_id}/tasks/{id}/complete` - Toggle completion

All endpoints require `Authorization: Bearer <JWT>` header.
