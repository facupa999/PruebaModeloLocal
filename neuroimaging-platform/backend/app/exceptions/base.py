"""
Base exception class for custom errors.
"""
from fastapi import HTTPException
from typing import Optional


class AppException(HTTPException):
    """
    Base exception for application errors.
    Provides consistent error responses.
    """
    
    def __init__(
        self,
        status_code: int,
        message: str,
        detail: Optional[str] = None,
        headers: Optional[dict] = None
    ):
        self.status_code = status_code
        self.message = message
        self.detail = detail
        self.headers = headers
        super().__init__(
            status_code=status_code,
            detail=detail or message
        )


class NotFoundException(AppException):
    """Resource not found."""
    def __init__(self, resource: str, id: Optional[int] = None):
        message = f"{resource} not found"
        detail = f"Resource: {resource}, ID: {id}" if id else f"Resource: {resource}"
        super().__init__(status_code=404, message=message, detail=detail)


class ValidationException(AppException):
    """Validation error."""
    def __init__(self, message: str, errors: Optional[list] = None):
        detail = "; ".join(errors) if errors else message
        super().__init__(status_code=422, message=message, detail=detail)


class AuthenticationException(AppException):
    """Authentication error."""
    def __init__(self, message: str = "Authentication failed"):
        super().__init__(status_code=401, message=message)


class AuthorizationException(AppException):
    """Authorization error."""
    def __init__(self, message: str = "Not authorized"):
        super().__init__(status_code=403, message=message)


class ConflictException(AppException):
    """Resource already exists."""
    def __init__(self, resource: str):
        super().__init__(status_code=409, message=f"{resource} already exists")


class RateLimitException(AppException):
    """Rate limit exceeded."""
    def __init__(self, retry_after: int):
        super().__init__(
            status_code=429,
            message="Rate limit exceeded",
            detail=f"Retry after {retry_after} seconds"
        )
