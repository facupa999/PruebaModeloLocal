"""Authentication service."""
from datetime import datetime
from typing import Optional, Tuple
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.models.user import User, user_roles
from app.models.role import Role
from app.schemas.auth import UserCreate, UserResponse, TokenPair, LoginResponse, TokenRefresh, TokenResponse
from app.schemas.user import UserDetailResponse
from app.utils.security import (
    verify_password, get_password_hash,
    create_access_token, create_refresh_token,
    create_user_token_pair, verify_refresh_token
)
from app.utils.security import get_current_user_id
from app.exceptions.base import NotFoundException, ValidationException, ConflictException, AuthenticationException
import structlog

logger = structlog.get_logger()


class AuthService:
    """
    Authentication service.
    Handles user registration, login, and token management.
    """

    def __init__(self, db: AsyncSession):
        self.db = db
        self.logger = logger

    async def create_user(self, user_data: UserCreate) -> User:
        """
        Create a new user.

        Args:
            user_data: User creation data

        Returns:
            Created User object

        Raises:
            ValidationException: If user already exists
        """
        # Check if user exists by username
        existing_user = await self.get_user_by_username(user_data.username)
        if existing_user:
            raise ConflictException(
                "User already exists",
                errors=["Username already taken"]
            )

        # Check email
        existing_user = await self.get_user_by_email(user_data.email)
        if existing_user:
            raise ConflictException(
                "User already exists",
                errors=["Email already registered"]
            )

        # Create user
        user = User(
            username=user_data.username,
            email=user_data.email,
            password_hash=get_password_hash(user_data.password),
            full_name=user_data.full_name,
            is_active=True,
            is_verified=False
        )

        # Add to database
        self.db.add(user)
        await self.db.flush()
        await self.db.refresh(user)

        self.logger.info(
            "user_created",
            user_id=user.id,
            username=user.username
        )

        return user

    async def authenticate(
        self,
        username: str,
        password: str
    ) -> Optional[User]:
        """
        Authenticate user with username and password.

        Args:
            username: Username
            password: Password

        Returns:
            User object or None

        Raises:
            ValidationException: If credentials are invalid
        """
        # Get user
        user = await self.get_user_by_username(username)

        if not user:
            # Don't reveal if user exists (prevent user enumeration)
            return None

        # Verify password
        if not verify_password(password, user.password_hash):
            self.logger.warning(
                "invalid_credentials",
                username=username
            )
            return None

        # Update last login
        user.last_login = datetime.utcnow()
        await self.db.flush()

        self.logger.info(
            "user_authenticated",
            user_id=user.id,
            username=username
        )

        return user

    async def create_tokens(
        self,
        user_id: int,
        username: str,
        email: str
    ) -> Tuple[str, str]:
        """
        Create access and refresh tokens.

        Args:
            user_id: User ID
            username: Username
            email: Email

        Returns:
            Tuple of (access_token, refresh_token)
        """
        access_token, refresh_token = create_user_token_pair(
            user_id=user_id,
            username=username,
            email=email
        )

        return (access_token, refresh_token)

    async def get_user_by_id(self, user_id: int) -> Optional[User]:
        """
        Get user by ID.

        Args:
            user_id: User ID

        Returns:
            User or None
        """
        result = await self.db.execute(
            select(User).where(User.id == user_id)
        )
        return result.scalar_one_or_none()

    async def get_user_by_username(self, username: str) -> Optional[User]:
        """
        Get user by username.

        Args:
            username: Username

        Returns:
            User or None
        """
        result = await self.db.execute(
            select(User).where(User.username == username)
        )
        return result.scalar_one_or_none()

    async def get_user_by_email(self, email: str) -> Optional[User]:
        """
        Get user by email.

        Args:
            email: Email address

        Returns:
            User or None
        """
        result = await self.db.execute(
            select(User).where(User.email == email)
        )
        return result.scalar_one_or_none()

    async def get_current_user_from_token(self, token: str) -> Optional[User]:
        """
        Get current authenticated user from token.

        Args:
            token: JWT access token

        Returns:
            User or None
        """
        user_id = get_current_user_id(token)
        if user_id is None:
            return None
        return await self.get_user_by_id(user_id)

    async def update(self, user_id: int, user_data) -> Optional[User]:
        """
        Update user.

        Args:
            user_id: User ID
            user_data: Update data

        Returns:
            Updated User or None
        """
        user = await self.get_user_by_id(user_id)

        if not user:
            return None

        # Update fields
        if user_data.email is not None:
            user.email = user_data.email
        if user_data.full_name is not None:
            user.full_name = user_data.full_name
        if user_data.password is not None and user_data.password:
            user.password_hash = get_password_hash(user_data.password)

        await self.db.flush()
        await self.db.refresh(user)

        self.logger.info(
            "user_updated",
            user_id=user_id
        )

        return user

    async def delete(self, user_id: int) -> bool:
        """
        Delete user.

        Args:
            user_id: User ID

        Returns:
            True if deleted
        """
        user = await self.get_user_by_id(user_id)

        if not user:
            return False

        await self.db.delete(user)
        await self.db.flush()

        self.logger.info(
            "user_deleted",
            user_id=user_id
        )

        return True
