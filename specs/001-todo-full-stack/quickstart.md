# Quickstart Guide: Todo App Full-Stack Web Application

## Prerequisites

- Node.js 18+ (for frontend development)
- Python 3.11+ (for backend development)
- PostgreSQL-compatible database (Neon recommended)
- Docker and Docker Compose (optional, for containerized development)

## Setup Instructions

### 1. Clone the Repository

```bash
git clone <repository-url>
cd todo-full-stack-app
```

### 2. Backend Setup

Navigate to the backend directory:

```bash
cd backend
```

Create a virtual environment:

```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Set up environment variables:

```bash
cp .env.example .env
# Edit .env to include your database connection string and auth secrets
```

Run database migrations:

```bash
# If using alembic for migrations
alembic upgrade head
```

Start the backend server:

```bash
uvicorn main:app --reload --port 8000
```

### 3. Frontend Setup

Open a new terminal and navigate to the frontend directory:

```bash
cd frontend
```

Install dependencies:

```bash
npm install
```

Set up environment variables:

```bash
cp .env.example .env.local
# Edit .env.local to match your backend URL
```

Start the development server:

```bash
npm run dev
```

### 4. Alternative: Docker Setup

From the project root directory, use Docker Compose to start both services:

```bash
docker-compose up --build
```

## Development Commands

### Backend Commands

```bash
# Run backend with auto-reload
uvicorn main:app --reload

# Run tests
pytest

# Format code
black .

# Lint code
flake8 .

# Run rate limiter cleanup
python -m scripts.cleanup_rate_limits

# Run soft-delete cleanup (removes tasks older than 30 days)
python -m scripts.cleanup_soft_deletes
```

### Frontend Commands

```bash
# Start development server
npm run dev

# Build for production
npm run build

# Run tests
npm run test

# Run linting
npm run lint

# Run type checking
npm run type-check
```

## API Endpoints

Once running, the backend API will be available at:
- Local: `http://localhost:8000/api/v1`
- Docker: `http://localhost:8000/api/v1`

The frontend will be available at:
- Local: `http://localhost:3000`
- Docker: `http://localhost:3000`

## Database Configuration

Configure your database connection in `backend/.env`:

```bash
DATABASE_URL="postgresql://username:password@host:port/database_name"
```

For Neon PostgreSQL:
```bash
DATABASE_URL="postgresql://<user>:<password>@ep-<endpoint>.us-east-1.aws.neon.tech/<database>?sslmode=require"
```

## Authentication Setup

The application uses Better Auth for authentication. Configure the following in your environment files:

Backend (.env):
```bash
AUTH_SECRET="your-super-secret-jwt-key-here-make-sure-it-is-long-and-random"
RATE_LIMIT_REQUESTS_PER_HOUR=100
RATE_LIMIT_WINDOW_HOURS=1
```

Frontend (.env.local):
```bash
NEXT_PUBLIC_API_BASE_URL="http://localhost:8000/api/v1"
```

## Running Tests

### Backend Tests

```bash
cd backend
pytest  # Run all tests
pytest -v  # Verbose output
pytest tests/test_auth.py  # Run specific test file
```

### Frontend Tests

```bash
cd frontend
npm run test  # Run all tests
npm run test:watch  # Run tests in watch mode
npm run test:coverage  # Run tests with coverage report
```

## Security Features

### Rate Limiting
- Maximum 100 requests per hour per IP address
- Applied to all API endpoints
- Configurable via environment variables

### Better Auth Integration
- JWT tokens issued by Better Auth
- Token validation in backend API endpoints
- Session management handled by Better Auth

## Project Structure

```
todo-full-stack-app/
├── backend/                 # FastAPI backend
│   ├── main.py             # Application entry point
│   ├── models.py           # SQLModel database models
│   ├── db.py               # Database connection
│   ├── auth.py             # Authentication utilities and middleware
│   ├── routes/             # API route handlers
│   ├── schemas/            # Pydantic models
│   ├── services/           # Business logic
│   ├── middleware/         # Request processing (rate limiting, etc.)
│   ├── utils/              # Helper functions
│   └── tests/              # Backend tests
├── frontend/               # Next.js frontend
│   ├── app/                # App Router pages
│   ├── components/         # Reusable UI components
│   ├── lib/                # Utilities and API client
│   ├── utils/              # Helper functions (auth, etc.)
│   └── tests/              # Frontend tests
├── specs/                  # Feature specifications
│   └── 001-todo-full-stack/ # Current feature specs
├── scripts/                # Maintenance and cleanup scripts
├── docker-compose.yml      # Docker configuration
└── README.md               # Project documentation
```

## Common Issues and Solutions

### Port Already in Use
If ports 8000 or 3000 are already in use:
- Change ports in `uvicorn` command or `package.json`
- Kill processes using the ports: `lsof -ti:8000 | xargs kill` (macOS/Linux)

### Database Connection Issues
- Verify `DATABASE_URL` is correctly configured
- Check that your database server is running
- Ensure firewall rules allow connections

### Authentication Not Working
- Confirm `AUTH_SECRET` is identical in frontend and backend
- Verify JWT token is properly passed in authorization headers
- Check that access tokens are refreshed automatically

### Rate Limiting Issues
- Verify rate limit configuration in environment variables
- Check that rate limiting middleware is properly applied
- Monitor logs for rate limit violations

## Next Steps

1. Implement user authentication flow with security enhancements
2. Build task management features with soft delete
3. Add filtering and sorting capabilities
4. Implement responsive UI components
5. Add comprehensive test coverage
6. Set up monitoring for rate limiting and security events