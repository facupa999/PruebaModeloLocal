# AGENTS.md

This file provides guidance to agents when working with code in this repository.

## Build/Test Commands (Backend)

```bash
cd backend
pip install -r requirements.txt          # Install production deps
pip install -r requirements-dev.txt      # Include dev tools (black, ruff, mypy)
pytest                                   # Run all tests
pytest tests/test_auth.py::test_login    # Single test with path prefix required
pytest --cov=app --cov-report=html       # Coverage report
alembic revision --autogenerate -m "msg" # Create migration
```

## Critical Architecture Patterns

### Clean Layers Order (MUST follow)
1. `models/` → 2. `schemas/` → 3. `repositories/` → 4. `services/` → 5. `routers/`

**Non-obvious**: Repositories are abstract base classes; services implement business logic using them directly (no DAO pattern).

### Celery Task Flow
- Upload triggers job creation with `status='pending'` in database
- Backend calls Celery task immediately via Redis broker
- Worker processes CPU-intensive tasks (segmentation, normalization)
- Frontend polls `/api/jobs/{job_id}` every 5s for status updates

**Gotcha**: Workers must run separately (`celery -A app.tasks worker`) or jobs queue indefinitely.

### JWT Token Rotation
Access token expires in 15 min; refresh tokens stored in Redis with rotation on each use (old revoked, new issued). Refresh endpoint at `/api/auth/refresh` handles this automatically.

## Database & Migrations

- Models inherit from `app/models/base.py` which provides: id, created_at, updated_at, deleted_at
- Soft delete is enabled by default; check `deleted_at` before returning records
- Always run migrations after model changes: `alembic upgrade head`

## Structured Logging (structlog)

```python
from app.utils.logging import logger  # Import from utils, not directly structlog

logger.info("event", key1=value1, job_id=job.id)  # Add context as keyword args
# Never use print() - all logs go to configured handler via config.py
```

## File Upload Constraints

- Allowed: `.nii`, `.nii.gz`, `.mgz`, `.nifti` (case-sensitive extensions matter)
- Max size: `FILES_MAX_SIZE_MB=500` in .env
- Storage path configurable via `FILES_STORAGE_PATH` (default `/app/uploads`)

## Frontend Build

```bash
cd frontend
npm install                              # Install deps from package.json
npm run build                            # Vite production bundle
# No test script defined - tests not configured yet
```

## Environment Variables (.env in backend/)

Required: `DATABASE_URL`, `REDIS_URL`, `SECRET_KEY`  
Optional but critical for dev: `LOG_LEVEL=DEBUG` (default INFO hides errors)  

**Never commit `.env`**. Use `.env.example` as template. Generate strong random key for production JWT signing.

## CORS Configuration

- Default origins in config.py allow localhost ports 5173, 3000, 8000
- Modify `ALLOWED_ORIGINS` env var or settings to restrict/expand
- Production: Set single trusted origin only; enable credentials carefully
