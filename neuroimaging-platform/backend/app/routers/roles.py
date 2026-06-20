"""Role management routes."""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.database.session import get_db_session
from app.models.role import Role
from app.models.user import User, user_roles
from app.schemas.user import UserResponse
import structlog

router = APIRouter(prefix="/roles", tags=["Roles"])

logger = structlog.get_logger()


@router.get("/", response_model=list)
async def list_roles(
    db: AsyncSession = Depends(get_db_session)
):
    """
    List all roles.

    Returns:
        List of roles
    """
    try:
        result = await db.execute(select(Role))
        roles = result.scalars().all()
        return [role.name for role in roles]
    except Exception as e:
        logger.error(f"Failed to list roles: {e}")
        raise


@router.post("/", response_model=Role, status_code=status.HTTP_201_CREATED)
async def create_role(
    name: str,
    description: str = None,
    db: AsyncSession = Depends(get_db_session)
):
    """
    Create a new role.

    - **name**: Role name (admin, doctor, technician)
    - **description**: Role description

    Returns:
        Created role
    """
    try:
        # Check if role already exists
        existing = await db.execute(
            select(Role).where(Role.name == name)
        )
        if existing.scalar_one_or_none():
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"Role '{name}' already exists"
            )

        role = Role(name=name, description=description)
        db.add(role)
        await db.flush()
        await db.refresh(role)

        logger.info(
            "role_created",
            role_id=role.id,
            name=role.name
        )

        return role
    except Exception as e:
        logger.error(f"Failed to create role: {e}")
        raise


@router.get("/{role_id}", response_model=Role)
async def get_role(
    role_id: int,
    db: AsyncSession = Depends(get_db_session)
):
    """
    Get role by ID.

    - **role_id**: Role ID

    Returns:
        Role information
    """
    try:
        role = await db.get(Role, role_id)
        if not role:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Role not found"
            )
        return role
    except Exception as e:
        logger.error(f"Failed to get role: {e}")
        raise


@router.put("/{role_id}", response_model=Role)
async def update_role(
    role_id: int,
    name: str,
    description: str = None,
    db: AsyncSession = Depends(get_db_session)
):
    """
    Update role.

    - **role_id**: Role ID
    - **name**: New role name
    - **description**: New description

    Returns:
        Updated role
    """
    try:
        role = await db.get(Role, role_id)
        if not role:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Role not found"
            )

        role.name = name
        role.description = description
        await db.flush()
        await db.refresh(role)

        logger.info(
            "role_updated",
            role_id=role_id
        )

        return role
    except Exception as e:
        logger.error(f"Failed to update role: {e}")
        raise


@router.delete("/{role_id}", response_model=dict)
async def delete_role(
    role_id: int,
    db: AsyncSession = Depends(get_db_session)
):
    """
    Delete role.

    - **role_id**: Role ID

    Returns:
        Deletion confirmation
    """
    try:
        role = await db.get(Role, role_id)
        if not role:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Role not found"
            )

        await db.delete(role)
        await db.flush()

        logger.info(
            "role_deleted",
            role_id=role_id
        )

        return {"message": "Role deleted successfully"}
    except Exception as e:
        logger.error(f"Failed to delete role: {e}")
        raise
