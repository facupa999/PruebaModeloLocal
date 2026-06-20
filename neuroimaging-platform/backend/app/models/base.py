"""
Base model for SQLAlchemy.
Provides common fields and methods.
"""
from datetime import datetime
from typing import Optional
from sqlalchemy import Column, Integer, DateTime, String, Text, ForeignKey, func
from sqlalchemy.ext.asyncio import DeclarativeBase


class Base(DeclarativeBase):
    """
    Base class for all models.
    Provides common fields and behaviors.
    """
    
    __abstract__ = True
    
    # Common timestamp columns
    created_at = Column(
        DateTime,
        server_default=func.now(),
        nullable=False
    )
    updated_at = Column(
        DateTime,
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False
    )
    
    # Common ID column
    id = Column(
        Integer,
        primary_key=True,
        autoincrement=True
    )
    
    # Common soft delete
    deleted_at = Column(
        DateTime,
        nullable=True
    )
    
    def to_dict(self) -> dict:
        """
        Convert model to dictionary.
        Excludes deleted records.
        """
        if self.deleted_at:
            return {}
        return {
            column.key: getattr(self, column.key)
            for column in self.__table__.columns
        }
