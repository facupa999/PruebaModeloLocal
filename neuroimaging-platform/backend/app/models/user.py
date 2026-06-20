"""User models for authentication and authorization."""
from datetime import datetime
from typing import List, Optional
from sqlalchemy import Column, Integer, String, Boolean, Text, ForeignKey, Table, DateTime, func
from sqlalchemy.orm import relationship
from app.models.base import Base


# Association table for many-to-many user-role relationship
user_roles = Table(
    'user_roles',
    Base.metadata,
    Column('user_id', Integer, ForeignKey('users.id'), primary_key=True),
    Column('role_id', Integer, ForeignKey('roles.id'), primary_key=True)
)


class Role(Base):
    """
    User role definition.
    Controls access permissions.
    """
    __tablename__ = 'roles'

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(50), unique=True, nullable=False, index=True)
    description = Column(Text, nullable=True)
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

    # Relationships
    users = relationship("User", secondary=user_roles, back_populates="roles")

    def __repr__(self) -> str:
        return f"<Role(id={self.id}, name='{self.name}')>"


class Permission(Base):
    """
    Permission definitions.
    Granular access control.
    """
    __tablename__ = 'permissions'

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(100), unique=True, nullable=False, index=True)
    description = Column(Text, nullable=True)
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

    def __repr__(self) -> str:
        return f"<Permission(id={self.id}, name='{self.name}')>"


class User(Base):
    """
    User authentication model.
    Stores user credentials and profile.
    """
    __tablename__ = 'users'

    id = Column(Integer, primary_key=True, autoincrement=True)
    username = Column(String(100), unique=True, nullable=False, index=True)
    email = Column(String(255), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    full_name = Column(String(255), nullable=True)
    is_active = Column(Boolean, default=True, nullable=False)
    is_superuser = Column(Boolean, default=False, nullable=False)
    is_verified = Column(Boolean, default=False, nullable=False)
    last_login = Column(DateTime, nullable=True)
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

    # Relationships
    roles = relationship("Role", secondary=user_roles, back_populates="users")
    studies = relationship("Study", back_populates="created_by_user")
    jobs = relationship("ProcessingJob", back_populates="created_by_user")
    audit_logs = relationship("AuditLog", back_populates="user")

    def __repr__(self) -> str:
        return f"<User(id={self.id}, username='{self.username}')>"

    def has_permission(self, permission_name: str) -> bool:
        """
        Check if user has specific permission.
        """
        for role in self.roles:
            # Check if role has permission (simplified - implement full logic later)
            if role.name == "admin":
                return True
            # Check specific permission
            if hasattr(role, 'name') and permission_name.replace('_', '-') in role.name.lower():
                return True
        return False

    def has_role(self, role_name: str) -> bool:
        """
        Check if user has specific role.
        """
        return any(role.name == role_name for role in self.roles)

    @property
    def is_admin(self) -> bool:
        """Check if user is admin."""
        return any(role.name == "admin" for role in self.roles)

    @property
    def is_doctor(self) -> bool:
        """Check if user is doctor."""
        return any(role.name == "doctor" for role in self.roles)

    @property
    def is_technician(self) -> bool:
        """Check if user is technician."""
        return any(role.name == "technician" for role in self.roles)
