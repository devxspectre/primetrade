# PrimeTrade API

Scalable REST API with Authentication & Role-Based Access Control

## Overview

PrimeTrade is a task management platform that allows businesses to efficiently manage tasks and assign them to team members. It provides a robust REST API with JWT authentication and role-based access control, enabling organizations to track work, assign tasks to specific users, and monitor completion status.

### What the Platform Does

- **Task Management**: Create, update, delete, and complete tasks
- **User Assignment**: Admins can assign tasks to specific team members
- **Role-Based Access**: Distinguish between regular users and administrators
- **Progress Tracking**: Mark tasks as complete and view completion status
- **Caching**: Redis-powered caching for fast data retrieval
- **Logging**: Comprehensive logging for monitoring and debugging

### Target Users

- **Team Members**: View and complete assigned tasks
- **Managers/Admins**: Create tasks, assign to team members, view all tasks, manage users

## Features

- **JWT Authentication**: Secure token-based auth with access & refresh tokens
- **Password Hashing**: bcrypt for secure password storage
- **Role-Based Access Control (RBAC)**:
  - **User**: View own tasks, mark tasks as complete
  - **Admin**: Create tasks for users, view all tasks, manage users
- **Task Assignment**: Admin can assign tasks to specific users
- **Redis Caching**: Class-based Redis service for caching tasks and users data
- **Logging**: Class-based logger service with configurable log levels
- **API Versioning**: All endpoints under `/api/v1` prefix
- **Swagger Documentation**: Auto-generated API docs
- **SQLite Database**: Persistent storage with SQLAlchemy ORM

## Tech Stack

| Layer | Technology |
|-------|------------|
| Backend Framework | FastAPI |
| Database | SQLite + SQLAlchemy (async) |
| Auth | JWT (python-jose) + bcrypt |
| Validation | Pydantic |
| Server | Uvicorn |
| Caching | Redis (async) |
| Logging | Python logging |
| Frontend | React + Vite |

## Project Structure

```
prime_trade/
├── config.py              # Settings (JWT, Redis, logging config)
├── main.py                # FastAPI app entry point
├── database/
│   └── model.py          # SQLAlchemy models (User, Task)
├── middlewares/
│   └── auth.py           # FastAPI auth middleware (get_current_user, require_role)
├── routes/
│   ├── __init__.py        # Route exports
│   ├── auth.py           # Authentication endpoints
│   ├── user.py           # User task endpoints
│   └── admin.py         # Admin endpoints
├── validations/
│   ├── user.py          # Pydantic schemas for user
│   └── task.py         # Pydantic schemas for task
├── utils/
│   ├── auth.py          # Pure auth utilities (JWT, password hashing)
│   ├── redis_service.py  # Redis caching service (singleton)
│   └── logger.py       # Logging service (singleton)
└── frontend/
    ├── src/
    │   ├── api.js          # Axios API client
    │   ├── App.jsx         # Main app component
    │   ├── App.css         # Styles
    │   └── pages/
    │       ├── Login.jsx    # Login page
    │       ├── Register.jsx  # Register page
    │       └── Dashboard.jsx # Dashboard page
    └── package.json
```

## Quick Start

### Prerequisites

- Python 3.13+
- Node.js 18+ (frontend)

### Backend Setup

```bash
# Navigate to project directory
cd prime_trade

# Install dependencies
uv sync

# Start the server
uv run uvicorn main:app --reload
```

Server runs at: `http://localhost:8000`

### Frontend Setup

```bash
cd frontend
npm install
npm run dev
```

Frontend runs at: `http://localhost:5173`

## Code Architecture

### Database Layer (`database/model.py`)

Defines SQLAlchemy ORM models:

- **User**: id, username, email, hashed_password, role (USER/ADMIN), is_active, timestamps
- **Task**: id, title, description, completed, user_id (assignee), timestamps

### Validation Layer (`validations/`)

Pydantic schemas for input validation and response serialization:

- **TaskCreate**: title (required), description (optional), assignee_id (optional for admin)
- **TaskResponse**: All task fields with timestamps
- **UserCreate**: username, email, password
- **UserResponse**: User info with role

### Auth Utilities (`utils/auth.py`)

Pure functions with no FastAPI dependencies:

- `hash_password(password)` - bcrypt hashing
- `verify_password(plain, hashed)` - bcrypt verification
- `create_access_token(data)` - JWT access token
- `create_refresh_token(data)` - JWT refresh token
- `decode_token(token)` - Decode and validate JWT

### Auth Middleware (`middlewares/auth.py`)

FastAPI-specific auth logic:

- `oauth2_scheme` - OAuth2 password bearer
- `get_current_user(token, db)` - Get current user from token
- `require_role(allowed_roles)` - Role-based dependency

### Routes (`routes/`)

- **auth.py**: /auth/register, /auth/register-admin, /auth/login, /auth/me, /auth/refresh
- **user.py**: /tasks/ (list), /tasks/{id} (get), /tasks/{id}/complete
- **admin.py**: /admin/tasks (CRUD), /admin/users (list/delete)

## User Flows

### Admin Flow

1. Register as admin (check "Register as Admin" on frontend or use `/auth/register-admin`)
2. Login
3. View all tasks from all users
4. Create task (optionally assign to specific user)
5. Complete any task

### User Flow

1. Register as user
2. Login
3. View own tasks
4. Complete own tasks

## API Documentation

Once the server is running:

| Endpoint | URL |
|----------|-----|
| Swagger UI | http://localhost:8000/docs |
| ReDoc | http://localhost:8000/redoc |
| Health Check | http://localhost:8000/ |

## API Endpoints

### Authentication

| Method | Endpoint | Description | Auth Required |
|--------|----------|-------------|---------------|
| POST | `/api/v1/auth/register` | Register new user (role=USER) | No |
| POST | `/api/v1/auth/register-admin` | Register admin (role=ADMIN) | No |
| POST | `/api/v1/auth/login` | Login & get tokens | No |
| GET | `/api/v1/auth/me` | Get current user | Yes |
| POST | `/api/v1/auth/refresh` | Refresh access token | Yes |

### Tasks (User Role)

| Method | Endpoint | Description | Auth Required |
|--------|----------|-------------|---------------|
| GET | `/api/v1/tasks/` | List user's tasks | Yes |
| GET | `/api/v1/tasks/{id}` | Get single task | Yes |
| PATCH | `/api/v1/tasks/{id}/complete` | Mark task complete | Yes |

### Admin

| Method | Endpoint | Description | Auth Required |
|--------|----------|-------------|---------------|
| POST | `/api/v1/admin/tasks` | Create task (supports assignee_id) | Yes (Admin) |
| GET | `/api/v1/admin/tasks` | List all tasks | Yes (Admin) |
| PUT | `/api/v1/admin/tasks/{id}` | Update task | Yes (Admin) |
| DELETE | `/api/v1/admin/tasks/{id}` | Delete task | Yes (Admin) |
| GET | `/api/v1/admin/users` | List all users | Yes (Admin) |
| DELETE | `/api/v1/admin/users/{id}` | Delete user | Yes (Admin) |

## Task Assignment

Admin can assign tasks to specific users:

```bash
# Create task for specific user (user_id=2)
curl -X POST http://localhost:8000/api/v1/admin/tasks \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"title":"Review PR","assignee_id":2}'
```

## Authentication Flow

### Register a User

```bash
curl -X POST http://localhost:8000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{"username":"john","email":"john@example.com","password":"secret123"}'
```

Response:
```json
{
  "username": "john",
  "email": "john@example.com",
  "id": 1,
  "role": "user",
  "is_active": true,
  "created_at": "2026-04-14T19:00:00"
}
```

### Login

```bash
curl -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=john&password=secret123"
```

Response:
```json
{
  "access_token": "eyJhbGc...",
  "refresh_token": "eyJhbGc...",
  "token_type": "bearer"
}
```

### Using the API

Include the access token in the `Authorization` header:

```bash
curl -X GET http://localhost:8000/api/v1/tasks/ \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

### Swagger UI Auth

1. Go to `http://localhost:8000/docs`
2. Click the **Authorize** button (top-right)
3. Enter username & password
4. Click "Authorize"

## Frontend Pages

### Login (`/login`)
- Username/password form
- Links to register page

### Register (`/register`)
- Username/email/password form
- "Register as Admin" checkbox
- Links to login page

### Dashboard (`/dashboard`)
**Admin view:**
- Top navbar with username and role badge
- Create task form (with user dropdown)
- All tasks list
- Help section

**User view:**
- Top navbar with username and role badge
- My tasks list
- Complete button for each task
- Help section

## Response Codes

| Code | Meaning |
|------|---------|
| 200 | Success |
| 201 | Created |
| 204 | No Content |
| 400 | Bad Request |
| 401 | Unauthorized |
| 403 | Forbidden |
| 404 | Not Found |
| 500 | Internal Server Error |

## Configuration

Edit `config.py` or set environment variables (`.env` file) to customize:

```python
class Settings(BaseSettings):
    # JWT Settings
    SECRET_KEY: str = "your-super-secret-key-change-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    # Redis Settings (for caching)
    REDIS_HOST: str = "localhost"
    REDIS_PORT: int = 6379
    REDIS_PASSWORD: Optional[str] = None

    # Logging
    LOG_LEVEL: str = "INFO"
```

### Redis Configuration

The API uses Redis for caching. Set environment variables:

```bash
REDIS_HOST=localhost
REDIS_PORT=6379
REDIS_PASSWORD=  # Optional
```

Start Redis with Docker:
```bash
docker run -d -p 6379:6379 redis:alpine
```

### Cache Keys

| Key Pattern | Description | TTL |
|-------------|-------------|-----|
| `tasks:user:{id}` | User's task list | 5 min |
| `task:{id}:user:{id}` | Single task | 5 min |
| `admin:users` | All users (admin) | 5 min |
| `admin:tasks` | All tasks (admin) | 5 min |

Cache is invalidated on create/update/delete operations.

### Logger Service (`utils/logger.py`)

Class-based singleton logger:

```python
from utils.logger import logger

logger.info("Task created")
logger.debug("Cache hit")
logger.error("Failed to connect")
```

Log levels: DEBUG, INFO, WARNING, ERROR, CRITICAL (configurable via `LOG_LEVEL`)### Redis Service (`utils/redis_service.py`)

Class-based singleton Redis client:

```python
from utils.redis_service import redis_service

# Get cached data
data = await redis_service.get("key")

# Set cache (TTL in seconds)
await redis_service.set("key", {"foo": "bar"}, expire=300)

# Delete cache
await redis_service.delete("key")

# Delete by pattern
await redis_service.delete_pattern("tasks:*")
```

## Security Features

- Passwords hashed with bcrypt (not stored in plain text)
- JWT tokens with expiration
- Role-based access control
- SQL injection prevention (via SQLAlchemy ORM)
- Input validation (via Pydantic)

## Scalability Notes

For production deployment:

1. **Database**: Switch from SQLite to PostgreSQL/MySQL
   ```python
   DATABASE_URL = "postgresql+asyncpg://user:pass@localhost/dbname"
   ```

2. **Redis**: Already integrated - use cluster mode or sentinel for HA

3. **Load Balancing**: Use nginx for horizontal scaling

4. **Docker**: Add Dockerfile for containerization

5. **Environment Variables**: Use `.env` file for secrets

## Testing Complete Flow

### Step 1: Register Admin
```bash
curl -X POST http://localhost:8000/api/v1/auth/register-admin \
  -H "Content-Type: application/json" \
  -d '{"username":"admin","email":"admin@test.com","password":"admin123"}'
```

### Step 2: Register Regular User
```bash
curl -X POST http://localhost:8000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{"username":"alice","email":"alice@test.com","password":"pass123"}'
```

### Step 3: Admin Login
```bash
TOKEN=$(curl -s -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=admin&password=admin123" | jq -r '.access_token')
```

### Step 4: Admin Create Task for User
```bash
curl -X POST http://localhost:8000/api/v1/admin/tasks \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"title":"Complete onboarding","description":"Finish setup","assignee_id":2}'
```

### Step 5: User Login and View Tasks
```bash
# Login as user
TOKEN=$(curl -s -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=alice&password=pass123" | jq -r '.access_token')

# View tasks
curl -X GET http://localhost:8000/api/v1/tasks/ \
  -H "Authorization: Bearer $TOKEN"

# Complete task
curl -X PATCH http://localhost:8000/api/v1/tasks/1/complete \
  -H "Authorization: Bearer $TOKEN"
```

## License

MIT License