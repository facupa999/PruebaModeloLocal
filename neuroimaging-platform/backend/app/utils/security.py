"""
JWT token utilities for authentication.
"""
from datetime import datetime, timedelta
from typing import Optional
from jose import JWTError, jwt
from passlib.context import CryptContext
from app.config import settings
import structlog


# Password hashing context
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    Verify a password against its hash.
    
    Args:
        plain_password: Plain text password
        hashed_password: Hashed password from database
    
    Returns:
        True if password matches, False otherwise
    """
    return pwd_context.verify(plain_password, hashed_password)


def get_password_hash(password: str) -> str:
    """
    Hash a password using bcrypt.
    
    Args:
        password: Plain text password
    
    Returns:
        Hashed password
    """
    return pwd_context.hash(password)


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    """
    Create a JWT access token.
    
    Args:
        data: Token payload data
        expires_delta: Optional additional expiration time
    
    Returns:
        JWT access token string
    """
    to_encode = data.copy()
    
    # Set expiration
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(
            minutes=settings.access_token_expire_minutes
        )
    
    to_encode.update({
        "exp": expire,
        "iat": datetime.utcnow(),
        "type": "access"
    })
    
    return jwt.encode(
        to_encode,
        key=settings.secret_key,
        algorithm="HS256"
    )


def create_refresh_token(data: dict) -> str:
    """
    Create a JWT refresh token.
    
    Args:
        data: Token payload data
    
    Returns:
        JWT refresh token string
    """
    to_encode = data.copy()
    
    # Set expiration (7 days)
    expire = datetime.utcnow() + timedelta(days=settings.refresh_token_expire_days)
    
    to_encode.update({
        "exp": expire,
        "iat": datetime.utcnow(),
        "type": "refresh"
    })
    
    return jwt.encode(
        to_encode,
        key=settings.secret_key,
        algorithm="HS256"
    )


def verify_access_token(token: str) -> Optional[dict]:
    """
    Verify and decode an access token.
    
    Args:
        token: JWT access token
    
    Returns:
        Decoded token payload or None if invalid
    """
    try:
        payload = jwt.decode(
            token,
            key=settings.secret_key,
            algorithms=["HS256"]
        )
        return payload
    except JWTError:
        logger = structlog.get_logger()
        logger.warning("Invalid access token")
        return None


def verify_refresh_token(token: str) -> Optional[dict]:
    """
    Verify and decode a refresh token.
    
    Args:
        token: JWT refresh token
    
    Returns:
        Decoded token payload or None if invalid
    """
    try:
        payload = jwt.decode(
            token,
            key=settings.secret_key,
            algorithms=["HS256"]
        )
        # Check token type
        if payload.get("type") != "refresh":
            logger = structlog.get_logger()
            logger.warning("Invalid refresh token type")
            return None
        return payload
    except JWTError:
        logger = structlog.get_logger()
        logger.warning("Invalid refresh token")
        return None


def create_user_token_pair(user_id: int, username: str, email: str) -> tuple:
    """
    Create access and refresh token pair for a user.
    
    Args:
        user_id: User ID
        username: User username
        email: User email
    
    Returns:
        Tuple of (access_token, refresh_token)
    """
    access_token = create_access_token(
        data={"sub": user_id, "username": username, "email": email}
    )
    refresh_token = create_refresh_token(
        data={"sub": user_id, "username": username, "email": email}
    )
    return (access_token, refresh_token)


def get_current_user_id(token: str) -> Optional[int]:
    """
    Extract user ID from access token.
    
    Args:
        token: JWT access token
    
    Returns:
        User ID or None if invalid
    """
    payload = verify_access_token(token)
    return payload.get("sub") if payload else None
