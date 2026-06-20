# ============================================================================
# NEUROIMAGING PLATFORM - MULTI-STAGE DOCKERFILE
# ============================================================================

# ============================================================================
# STAGE 1: Build dependencies (cached layer)
# ============================================================================
FROM python:3.11-slim as python-deps

# Set environment variables
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    libpq-dev \
    build-essential \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Create app directory
WORKDIR /app

# Copy requirements and install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# ============================================================================
# STAGE 2: Development environment
# ============================================================================
FROM python-deps as development

# Create app directory
WORKDIR /app

# Copy application code
COPY . .

# Create uploads directory
RUN mkdir -p uploads

# Set environment for development
ENV FLASK_ENV=development \
    DEBUG=True

# Expose port
EXPOSE 8000

# Run with uvicorn in development mode
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--reload"]

# ============================================================================
# STAGE 3: Production environment (optimized)
# ============================================================================
FROM python-deps as production

# Create app directory
WORKDIR /app

# Create non-root user for security
RUN addgroup --system --gid 1001 appgroup && \
    adduser --system --uid 1001 --gid appgroup appuser

# Copy application code
COPY . .

# Create necessary directories
RUN mkdir -p uploads && \
    chown -R appuser:appgroup uploads

# Set environment for production
ENV FLASK_ENV=production \
    DEBUG=False \
    ENVIRONMENT=production

# Switch to non-root user
USER appuser

# Expose port
EXPOSE 8000

# Health check
HEALTHCHECK --interval=30s --timeout=3s --start-period=5s --retries=3 \
    CMD curl --fail http://localhost:8000/health || exit 1

# Run with uvicorn in production mode
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]

# ============================================================================
# STAGE 4: Docker Compose (includes Redis, PostgreSQL, Celery)
# ============================================================================
# Note: Use docker-compose.backend.yml for full stack deployment
# ============================================================================
