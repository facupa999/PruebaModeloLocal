"""
FastAPI application entry point.
Configures middleware, lifespan events, and routes.
"""
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import structlog
from app.config import settings
from app.database.engine import create_db_and_tables
from app.exceptions.handler import register_exception_handlers


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Application lifespan events.
    Runs on startup and shutdown.
    """
    # Startup
    print(f"Starting {settings.app_name} v{settings.app_version}")
    print(f"Environment: {settings.app_env}")
    
    # Create database tables
    await create_db_and_tables()
    
    # Initialize logging
    structlog.configure(
        wrapper_class=structlog.stdlib.BoundLogger,
        cache_logger_on_first_use=True,
    )
    
    yield
    
    # Shutdown
    print(f"Shutting down {settings.app_name}")


# Create FastAPI application
app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="Platform for managing medical neuroimaging studies",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Request logging middleware
@app.middleware("http")
async def log_requests(request: Request, call_next):
    """
    Log all incoming requests.
    """
    logger = structlog.get_logger()
    
    logger.info(
        "request",
        method=request.method,
        path=request.url.path,
        query=request.query_string,
    )
    
    response = await call_next(request)
    
    logger.info(
        "response",
        status_code=response.status_code,
    )
    
    return response


# Register exception handlers
register_exception_handlers(app)

# Import and register routers
from app import routers
from app.routers import user, role, studies, jobs, auth, files
from app.routers import roles as roles_router

app.include_router(user.router, prefix="/api", tags=["Users"])
app.include_router(roles_router.router, prefix="/api", tags=["Roles"])
app.include_router(studies.router, prefix="/api", tags=["Studies"])
app.include_router(jobs.router, prefix="/api", tags=["Jobs"])
app.include_router(auth.router, prefix="/api", tags=["Authentication"])
app.include_router(files.router, prefix="/api", tags=["Files"])

@app.get("/health", tags=["Health"])
async def health_check():
    """
    Health check endpoint.
    Used by load balancers and monitoring systems.
    """
    return {
        "status": "healthy",
        "app": settings.app_name,
        "version": settings.app_version,
    }


# Root endpoint
@app.get("/", tags=["Root"])
async def root():
    """
    Root endpoint with API information.
    """
    return {
        "app": settings.app_name,
        "version": settings.app_version,
        "docs": "/docs",
        "redoc": "/redoc",
        "openapi": "/openapi.json",
    }
