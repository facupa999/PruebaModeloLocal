"""User repository for user data access."""
from typing import List, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from app.repositories.base import BaseRepository
from app.models.user import User


class UserRepository(BaseRepository[User]):
    """Repository for user operations."""

    model = User

    async def get(self, id: int) -> Optional[User]:
        """Get user by ID."""
        stmt = select(self.model).where(self.model.id == id)
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def get_by_username(self, username: str) -> Optional[User]:
        """Get user by username."""
        stmt = select(self.model).where(self.model.username == username)
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def get_by_email(self, email: str) -> Optional[User]:
        """Get user by email."""
        stmt = select(self.model).where(self.model.email == email)
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def get_all(self, active: bool = None, limit: int = None, offset: int = None) -> List[User]:
        """Get all users with optional filtering."""
        stmt = select(self.model)

        if active is not None:
            stmt = stmt.where(self.model.is_active == active)

        result = await self.db.execute(stmt)
        users = result.scalars().all()

        if limit is not None:
            users = users[:limit]
        if offset is not None:
            users = users[offset:]

        return users

    async def create(self, username: str, email: str, password_hash: str, **kwargs) -> User:
        """Create a new user."""
        user = self.model(
            username=username,
            email=email,
            password_hash=password_hash,
            **kwargs
        )
        self.db.add(user)
        await self.db.flush()
        await self.db.refresh(user)
        return user

    async def update(self, id: int, **kwargs) -> Optional[User]:
        """Update user by ID."""
        user = await self.get(id)
        if user:
            for key, value in kwargs.items():
                if hasattr(user, key):
                    setattr(user, key, value)
            await self.db.flush()
            await self.db.refresh(user)
        return user

    async def delete(self, id: int) -> bool:
        """Delete user by ID."""
        user = await self.get(id)
        if user:
            await self.db.delete(user)
            await self.db.flush()
            return True
        return False
