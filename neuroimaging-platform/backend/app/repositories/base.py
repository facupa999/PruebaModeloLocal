"""
Base repository pattern implementation.
All repositories inherit from this base class.
"""
from abc import ABC, abstractmethod
from typing import Generic, TypeVar, List, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update, delete
from app.models.base import Base
import structlog

T = TypeVar('T', bound=Base)


class BaseRepository(ABC, Generic[T]):
    """
    Abstract base repository for data access.
    Implements common CRUD operations.
    """
    
    model: Optional[type] = None
    
    def __init__(self, db: AsyncSession):
        self.db = db
        self.logger = structlog.get_logger()
    
    @abstractmethod
    async def get_by_id(self, id: int) -> Optional[T]:
        """
        Get entity by ID.
        
        Args:
            id: Entity ID
        
        Returns:
            Entity or None
        """
        pass
    
    @abstractmethod
    async def get_all(self) -> List[T]:
        """
        Get all entities.
        
        Returns:
            List of entities
        """
        pass
    
    @abstractmethod
    async def create(self, **kwargs) -> T:
        """
        Create new entity.
        
        Args:
            **kwargs: Entity fields
        
        Returns:
            Created entity
        """
        pass
    
    @abstractmethod
    async def update(self, id: int, **kwargs) -> Optional[T]:
        """
        Update entity by ID.
        
        Args:
            id: Entity ID
            **kwargs: Fields to update
        
        Returns:
            Updated entity or None
        """
        pass
    
    @abstractmethod
    async def delete(self, id: int) -> bool:
        """
        Delete entity by ID.
        
        Args:
            id: Entity ID
        
        Returns:
            True if deleted
        """
        pass
    
    async def get_by_field(self, field: str, value) -> Optional[T]:
        """
        Get entity by field value.
        
        Args:
            field: Field name
            value: Field value
        
        Returns:
            Entity or None
        """
        stmt = select(self.model).where(getattr(self.model, field) == value)
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()
    
    async def get_by_fields(self, **filters) -> Optional[T]:
        """
        Get entity by multiple fields.
        
        Args:
            **filters: Field=value pairs
        
        Returns:
            Entity or None
        """
        stmt = select(self.model)
        for field, value in filters.items():
            stmt = stmt.where(getattr(self.model, field) == value)
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()
    
    async def count(self) -> int:
        """
        Count all entities.
        
        Returns:
            Count of entities
        """
        stmt = select(Base).where(Base.deleted_at.is_(None))
        result = await self.db.execute(stmt)
        return result.scalar() or 0
    
    async def exists(self, **filters) -> bool:
        """
        Check if entity exists with filters.
        
        Args:
            **filters: Field=value pairs
        
        Returns:
            True if exists
        """
        stmt = select(Base).where(Base.deleted_at.is_(None))
        for field, value in filters.items():
            stmt = stmt.where(getattr(Base, field) == value)
        result = await self.db.execute(stmt)
        return result.scalar() is not None
