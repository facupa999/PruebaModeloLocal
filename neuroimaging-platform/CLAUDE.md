# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

# Project Overview

**NeuroImaging Platform** - A robust and scalable platform for managing neuroimaging studies with async processing, JWT authentication, and clean architecture.

**Current State (May 2026):** Backend is complete with models, repositories, services, routers, and Celery async tasks. Frontend is not yet implemented.

**Tech Stack:**
- Backend: FastAPI + Pydantic v2 + SQLAlchemy 2.0 (async)
- Database: PostgreSQL 16 with Alembic migrations
- Task Queue: Celery with Redis (broker + result backend)
- Authentication: JWT (access tokens 15 min, refresh tokens 7 days via Redis)
- File Storage: Local storage (/app/uploads)
- Containerization: Docker Compose

# Architecture

## Clean Architecture Layers

```
backend/app/
├── main.py                    # FastAPI entry point, middleware, lifespan
├── config.py                  # Pydantic Settings (env variables)
├── database/
│   ├── engine.py              # Async PostgreSQL engine
│   └── session.py             # Session management
├── models/                    # SQLAlchemy models (Base subclass)
│   ├── user.py                # User, Role, Permission, AuditLog
│   ├── study.py               # Study, StudySeries, StudyImage
│   ├── job.py                 # ProcessingJob, JobStatus
│   └── audit.py               # AuditLog
├── repositories/              # Repository pattern layer
│   ├── base.py                # Abstract BaseRepository
│   ├── user_repository.py
│   ├── study_repository.py
│   └── job_repository.py
├── services/                  # Business logic layer
│   ├── auth_service.py        # Authentication, token management
│   ├── study_service.py       # Study CRUD operations
│   ├── job_service.py         # Job processing orchestration
│   ├── file_service.py        # File upload/download handling
│   └── processing_service.py  # Image processing pipeline
├── schemas/                   # Pydantic v2 DTOs (response/request models)
│   ├── auth.py
│   ├── study.py
│   ├── job.py
│   └── file.py
├── routers/                   # FastAPI route handlers
│   ├── auth.py
│   ├── studies.py
│   ├── jobs.py
│   ├── files.py
│   └── user.py
├── exceptions/                # Custom exceptions
│   ├── base.py
│   ├── errors.py
│   └── handler.py             # Exception handlers mapping to HTTP responses
├── utils/                     # Utilities
│   ├── logging.py             # Structured logging with structlog
│   ├── security.py            # JWT encoding, password hashing
│   └── file_utils.py          # File handling utilities
└── tasks/                     # Celery async tasks
    ├── processing.py          # Image processing tasks
    └── celery_app.py          # Celery app configuration
```

## Data Models

**Users & Auth:**
- `users`: id, username, email, password_hash, full_name, is_active, roles (junction table)
- `roles`: id, name (admin, doctor, technician), description
- `permissions`: id, name, description
- `audit_logs`: id, user_id, action, entity_type, entity_id, ip_address, created_at

**Studies:**
- `studies`: id, patient_id, study_instance_uid, series_instance_uid, modality, acquisition_date, referring_physician, institution_name, description
- `study_series`: id, study_id, series_number, modality, protocol_name, instance_uid
- `study_images`: id, series_id, image_index, sop_instance_uid, sop_class_uid, media_type, file_path, file_size

**Jobs:**
- `processing_jobs`: id, study_id, user_id, status (pending/processing/completed/failed), priority, algorithm_version, parameters_json, started_at, completed_at, error_message, result_path

## Async Patterns

1. **Database operations** use async/await with asyncpg
2. **Celery tasks** handle CPU-intensive image processing (segmentation, normalization, etc.)
3. **Redis** stores refresh tokens and acts as Celery broker/result backend
4. **JWT flow**: Access token (15 min) + Refresh token (7 days in Redis)

# Common Commands

## Backend

### Setup
```bash
# Install dependencies
cd backend
pip install -r requirements.txt
pip install -r requirements-dev.txt

# Setup environment (skip if .env already exists)
cp .env.example .env
# Edit .env with your DB credentials
```

### Start services
```bash
cd ..
# Start database and cache
docker-compose up postgres redis

# Run migrations
cd backend
alembic upgrade head

# Start backend with uvicorn
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Start with Docker Compose
```bash
cd ..
docker-compose up --build
# or run specific services
docker-compose up postgres redis backend celery-worker
```

### Celery Worker
```bash
# Local development
cd backend
celery -A app.tasks worker --loglevel=info -c 4 -Q default

# Or via docker-compose
docker-compose up celery-worker
```

### Celery Beat (scheduled tasks)
```bash
cd backend
celery -A app.tasks beat --loglevel=info
```

### Docker Flower (monitoring)
```bash
# Access at http://localhost:5555
docker-compose up flower
```

## Database Migrations

```bash
cd backend

# Create new migration
alembic revision --autogenerate -m "description of changes"

# View migrations
alembic current
alembic history

# Apply migrations
alembic upgrade head

# Rollback last migration
alembic downgrade -1
```

## Testing

```bash
cd backend

# Run all tests
pytest

# Run with coverage
pytest --cov=app --cov-report=html

# Run single test
pytest tests/test_auth.py::test_login -v

# Run parallel tests (requires pytest-xdist)
pytest -n auto

# Run specific test file
pytest tests/test_studies.py -v
```

## Linting & Formatting

```bash
cd backend

# Format code
black app/ tests/

# Run linting
ruff check app/
ruff format --check app/

# Type checking
mypy app/
```

## Run Single Test (Detailed)

```bash
cd backend
pytest tests/test_auth.py::test_login -v -s --tb=short
```

## Lint & Format

```bash
cd backend
black app/ tests/
ruff check app/
ruff format app/
```

# Development Workflow

## 1. Initial Setup

1. Clone to `neuroimaging-platform/`
2. Create environment files:
   ```bash
   cd backend
   cp .env.example .env
   # Edit DATABASE_URL, REDIS_URL, SECRET_KEY
   ```
3. Start infrastructure:
   ```bash
   cd ..
   docker-compose up postgres redis
   ```
4. Run migrations:
   ```bash
   cd backend
   alembic upgrade head
   ```
5. Start backend:
   ```bash
   uvicorn app.main:app --reload
   ```
6. Start Celery worker (for processing):
   ```bash
   celery -A app.tasks worker --loglevel=info -c 4 -Q default
   ```

## 2. Adding New Features

**Standard implementation order:**
1. Add model to `app/models/<name>.py`
2. Add Pydantic schema in `app/schemas/`
3. Add repository in `app/repositories/`
4. Add service business logic in `app/services/`
5. Add router endpoints in `app/routers/`
6. Generate migration: `alembic revision --autogenerate -m "message"`

**Example: Adding new study field:**
```python
# 1. Model
app/models/study.py: add Column(Text, ForeignKey(...), name='new_field')

# 2. Schema
app/schemas/study.py: add field to StudyResponse/StudyCreate

# 3. Repository
app/repositories/study_repository.py: add query methods if needed

# 4. Service
app/services/study_service.py: implement business logic

# 5. Router
app/routers/studies.py: add endpoint if exposing via API
```

## 3. File Upload

1. Create/updating study via `/api/studies/`
2. Upload file: `POST /api/studies/{study_id}/upload`
3. Celery processes image automatically
4. Poll job status: `GET /api/jobs/{job_id}`

**Allowed extensions:** `.nii`, `.nii.gz`, `.mgz`, `.nifti`, `.nifti.gz`
**Max size:** 500 MB (configurable via `FILES_MAX_SIZE_MB`)

# Environment Variables

## Backend (.env in neuroimaging-platform/backend/)

| Variable | Example | Required | Description |
|----------|---------|----------|-------------|
| DATABASE_URL | `postgresql+asyncpg://user:pass@localhost:5432/neuroimaging` | Yes | PostgreSQL sync connection |
| DATABASE_ASYNC_URL | Same as DATABASE_URL | Yes | PostgreSQL async connection |
| REDIS_URL | `redis://localhost:6379/0` | Yes | Redis connection |
| SECRET_KEY | `your-secure-key-here` | Yes | JWT signing key |
| SERVER_PORT | `8000` | No | Backend API port |
| FILES_STORAGE_PATH | `/app/uploads` | No | File storage path |
| CELERY_BROKER_URL | `redis://redis:6379/0` | Yes | Celery broker |
| CELERY_RESULT_BACKEND | `redis://redis:6379/0` | Yes | Celery result backend |
| ALLOWED_ORIGINS | `http://localhost:5173` | No | CORS origins |
| LOG_LEVEL | `INFO` | No | Logging level (DEBUG/INFO/WARNING) |

## Frontend (.env in neuroimaging-platform/frontend/)

| Variable | Example | Required | Description |
|----------|---------|----------|-------------|
| VITE_API_URL | `http://localhost:8000/api` | Yes | Backend API URL |
| VITE_API_TIMEOUT | `30000` | No | API request timeout (ms) |

# Authentication Flow

1. `POST /api/auth/login` with credentials
2. Backend validates, creates JWT access token (15 min)
3. Creates refresh token, stores in Redis with revocation support
4. Returns `{ access_token, refresh_token, token_type: "bearer" }`
5. Client stores access token in memory, refresh token in localStorage
6. On expiry: `POST /api/auth/refresh` with refresh token
7. Backend generates new access token + new refresh token, revokes old one

**Endpoints:**
- `POST /api/auth/login` - Login
- `POST /api/auth/logout` - Logout
- `POST /api/auth/refresh` - Refresh tokens
- `POST /api/auth/register` - Register new user

**Refresh token rotation:** Each refresh creates a new token and revokes the old one for security.

# Celery Task Flow

1. Client uploads file → Backend creates `ProcessingJob` with `status='pending'`
2. Backend calls Celery task to process image
3. Celery worker processes: normalization, segmentation, etc.
4. Worker saves result, updates job status to `completed`/`failed`
5. Frontend polls `/api/jobs/{job_id}` every 5s for status updates

**Task endpoints:**
- Flower monitoring: `http://localhost:5555`

**Processing algorithms:**
- segmentation
- normalization
- registration
- filtering

# Roles and Permissions

**Defined roles:**
- `admin`: Full access to all features
- `doctor`: Access to assigned patients' studies
- `technician`: Limited access for image processing

**Permission check pattern:**
```python
# Check if user has permission
if user.is_admin or user.has_role('technician'):
    # grant access
```

# Error Handling

1. Custom exceptions in `app/exceptions/`
2. Handlers in `app/exceptions/handler.py`
3. Standard HTTP codes: 200, 400, 401, 403, 404, 500
4. Response format: `{ "detail": "error message", "status_code": 400 }`

**Common exceptions:**
- `AuthenticationError` - Invalid credentials
- `ValidationError` - Pydantic validation failed
- `StudyNotFoundError` - Study not found
- `JobNotFoundError` - Job not found

# Database Schema

**Tables:**
- `users`: id, username, email, password_hash, full_name, is_active, is_superuser, last_login
- `roles`: id, name, description
- `permissions`: id, name, description
- `user_roles`: user_id, role_id (junction for many-to-many)
- `studies`: id, patient_id, study_instance_uid, series_instance_uid, modality, acquisition_date, study_date, referring_physician, institution_name, description, created_by, created_at
- `study_series`: id, study_id, series_number, modality, protocol_name, description, instance_uid
- `study_images`: id, series_id, image_index, sop_instance_uid, sop_class_uid, media_type, file_path, file_size, file_checksum, created_at
- `processing_jobs`: id, study_id, user_id, status, priority, algorithm_version, parameters_json, started_at, completed_at, error_message, result_path
- `audit_logs`: id, user_id, action, entity_type, entity_id, old_values_json, new_values_json, ip_address, user_agent, created_at

# Logging

Backend uses `structlog` for structured logging:
```python
from app.utils.logging import logger

logger = logger

logger.info("Processing started", job_id=job_id, study_id=study_id)
logger.warning("File too large", file_size=file_size, max_size=max_size)
logger.error("Processing failed", job_id=job_id, error=str(error))
```

**Log levels:** DEBUG, INFO, WARNING, ERROR, CRITICAL

# Security Considerations

1. **Never commit `.env` files** - Use `.env.example` as template
2. **Change default SECRET_KEY** - Generate strong random key for production
3. **Use strong database passwords** - At least 12 characters with mixed types
4. **JWT secret key** - Must be strong and unique in production
5. **CORS origins** - Restrict to trusted domains in production
6. **Password hashing** - Uses bcrypt with proper work factor
7. **Refresh token rotation** - New token replaces old one on each refresh

# Migration Guide

When adding new models or modifying existing:

1. Add model to `app/models/<name>.py`
2. Add corresponding Pydantic schema in `app/schemas/`
3. Add repository in `app/repositories/`
4. Add service business logic in `app/services/`
5. Add router endpoints in `app/routers/`
6. Generate migration: `alembic revision --autogenerate -m "message"`
7. Apply migration: `alembic upgrade head`
8. Test with: `pytest`

# Async Best Practices

1. **Use async/await** throughout for database operations with asyncpg
2. **Celery tasks** handle CPU-intensive image processing
3. **Use `asyncio.run()`** for top-level async operations
4. **Connection pooling** - SQLAlchemy handles pool management automatically
5. **Don't block** the event loop with synchronous CPU tasks
6. **Use Redis** for temporary data, not for blocking operations

# Troubleshooting

## Backend won't start
```bash
# Check PostgreSQL
docker-compose exec postgres pg_isready

# Check Redis
docker-compose exec redis redis-cli ping

# Verify migrations
cd backend
alembic current

# Check environment
cat backend/.env
```

## Celery tasks not processing
```bash
# Verify worker is running
docker-compose ps | grep celery-worker

# Check Redis connectivity
docker-compose exec redis redis-cli ping

# Review Celery logs
docker-compose logs celery-worker

# Check task queue
docker-compose exec redis redis-cli LLEN celery

# Restart worker
docker-compose restart celery-worker
```

## Database connection errors
```bash
# Ensure PostgreSQL is healthy
docker-compose exec postgres pg_isready

# Verify credentials
docker-compose exec postgres psql -U neuroimaging -c "\dn"

# Check connection string
cat backend/.env | grep DATABASE_URL
```

## Frontend CORS errors
```bash
# Verify backend allows frontend origin
cat backend/.env | grep ALLOWED_ORIGINS

# Restart backend
docker-compose restart backend
```

## Job stuck in PENDING
```bash
# Check job status
curl http://localhost:8000/api/jobs/{job_id}

# Check Celery worker logs
docker-compose logs celery-worker | grep -i error

# Restart worker
docker-compose restart celery-worker
```

## View API Documentation
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

# Project Structure Summary

```
neuroimaging-platform/
├── backend/
│   ├── app/
│   │   ├── main.py                    # Entry point
│   │   ├── config.py                  # Pydantic settings
│   │   ├── database/
│   │   ├── models/                    # SQLAlchemy models
│   │   ├── repositories/              # Repository pattern
│   │   ├── services/                  # Business logic
│   │   ├── schemas/                   # Pydantic DTOs
│   │   ├── routers/                   # API endpoints
│   │   ├── exceptions/                # Custom exceptions
│   │   ├── utils/                     # Utilities
│   │   └── tasks/                     # Celery tasks
│   ├── tests/
│   ├── alembic/                       # Database migrations
│   ├── requirements.txt
│   ├── requirements-dev.txt
│   └── Dockerfile
├── docker-compose.yml                 # All services
├── docker-compose.backend.yml         # Backend + workers
└── .env.example
```
