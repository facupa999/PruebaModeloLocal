"""Exceptions package - Custom exceptions."""
from .base import BaseException
from .errors import (
    AuthenticationError,
    AuthorizationError,
    ResourceNotFoundError,
    ValidationError,
    ProcessingError,
)

__all__ = [
    'BaseException',
    'AuthenticationError',
    'AuthorizationError',
    'ResourceNotFoundError',
    'ValidationError',
    'ProcessingError',
]
