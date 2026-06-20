"""
Error codes and constants.
"""
from enum import Enum
from typing import Literal


class ErrorCode(Enum):
    """Error code enumeration."""
    # Authentication
    INVALID_CREDENTIALS = "AUTH_INVALID_CREDENTIALS"
    TOKEN_EXPIRED = "AUTH_TOKEN_EXPIRED"
    INVALID_TOKEN = "AUTH_INVALID_TOKEN"
    
    # Authorization
    INSUFFICIENT_PERMISSIONS = "AUTHZ_INSUFFICIENT_PERMISSIONS"
    
    # Validation
    INVALID_INPUT = "VALIDATION_INVALID_INPUT"
    MISSING_FIELD = "VALIDATION_MISSING_FIELD"
    INVALID_FORMAT = "VALIDATION_INVALID_FORMAT"
    
    # Resource
    NOT_FOUND = "RESOURCE_NOT_FOUND"
    ALREADY_EXISTS = "RESOURCE_ALREADY_EXISTS"
    
    # Processing
    PROCESSING_FAILED = "PROCESSING_FAILED"
    PROCESSING_TIMEOUT = "PROCESSING_TIMEOUT"
    INVALID_FILE = "FILE_INVALID"
    
    # System
    INTERNAL_ERROR = "SYSTEM_INTERNAL_ERROR"
    RATE_LIMITED = "SYSTEM_RATE_LIMITED"


class ErrorMessages:
    """Error message templates."""
    
    # Authentication
    AUTH_INVALID_CREDENTIALS = "Invalid username or password"
    AUTH_TOKEN_EXPIRED = "Access token has expired. Please login again."
    AUTH_INVALID_TOKEN = "Invalid or malformed access token"
    
    # Authorization
    AUTHZ_INSUFFICIENT_PERMISSIONS = "You do not have permission to perform this action"
    
    # Validation
    VALIDATION_INVALID_INPUT = "Invalid input data"
    VALIDATION_MISSING_FIELD = "Required field is missing"
    VALIDATION_INVALID_FORMAT = "Invalid format for field"
    
    # Resource
    RESOURCE_NOT_FOUND = "Resource not found"
    RESOURCE_ALREADY_EXISTS = "Resource already exists"
    
    # Processing
    PROCESSING_FAILED = "Processing failed: {error}"
    PROCESSING_TIMEOUT = "Processing timed out"
    FILE_INVALID = "Invalid file format or corrupted file"
    
    # System
    SYSTEM_INTERNAL_ERROR = "An internal error occurred"
    SYSTEM_RATE_LIMITED = "Too many requests. Please try again later."
