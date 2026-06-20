"""
Centralized exception handlers.
Registers exception handlers with FastAPI.
"""
from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse
import structlog
from app.exceptions.base import (
    AppException,
    NotFoundException,
    ValidationException,
    AuthenticationException,
    AuthorizationException,
    ConflictException,
    RateLimitException
)


def register_exception_handlers(app: FastAPI):
    """
    Register exception handlers with FastAPI.
    Called from app.main during startup.
    """
    
    @app.exception_handler(NotFoundException)
    async def not_found_handler(request: Request, exc: NotFoundException):
        logger = structlog.get_logger()
        logger.error(exc.detail)
        return JSONResponse(
            status_code=exc.status_code,
            content={
                "error": "Not Found",
                "message": exc.message,
                "detail": exc.detail,
                "path": request.url.path
            }
        )
    
    @app.exception_handler(ValidationException)
    async def validation_handler(request: Request, exc: ValidationException):
        logger = structlog.get_logger()
        logger.warning(exc.detail)
        return JSONResponse(
            status_code=exc.status_code,
            content={
                "error": "Validation Error",
                "message": exc.message,
                "detail": exc.detail,
                "path": request.url.path
            }
        )
    
    @app.exception_handler(AuthenticationException)
    async def authentication_handler(request: Request, exc: AuthenticationException):
        return JSONResponse(
            status_code=exc.status_code,
            content={
                "error": "Authentication Error",
                "message": exc.message,
                "path": request.url.path
            }
        )
    
    @app.exception_handler(AuthorizationException)
    async def authorization_handler(request: Request, exc: AuthorizationException):
        return JSONResponse(
            status_code=exc.status_code,
            content={
                "error": "Authorization Error",
                "message": exc.message,
                "path": request.url.path
            }
        )
    
    @app.exception_handler(ConflictException)
    async def conflict_handler(request: Request, exc: ConflictException):
        return JSONResponse(
            status_code=exc.status_code,
            content={
                "error": "Conflict",
                "message": exc.message,
                "path": request.url.path
            }
        )
    
    @app.exception_handler(RateLimitException)
    async def rate_limit_handler(request: Request, exc: RateLimitException):
        return JSONResponse(
            status_code=exc.status_code,
            headers={"Retry-After": str(exc.detail.get("retry_after", 60))},
            content={
                "error": "Rate Limit Exceeded",
                "message": exc.message,
                "detail": exc.detail,
                "path": request.url.path
            }
        )
    
    @app.exception_handler(Exception)
    async def general_exception_handler(request: Request, exc: Exception):
        logger = structlog.get_logger()
        logger.error(
            "Unhandled exception",
            status_code=500,
            exc_info=True,
            path=request.url.path
        )
        return JSONResponse(
            status_code=500,
            content={
                "error": "Internal Server Error",
                "message": "An unexpected error occurred",
                "path": request.url.path
            }
        )
