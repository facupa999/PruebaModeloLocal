"""User management routes."""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.database.session import get_db_session
from app.schemas.user import (
    UserCreate, UserUpdate, UserResponse, UserDetailResponse, UserListResponse,
    PasswordResetRequest
)
from app.services.auth_service import AuthService
from app.repositories.user_repository import UserRepository
import structlog

router = APIRouter(prefix="/users", tags=["Users"])

logger = structlog.get_logger()


@router.post("/", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def register(
    user_data: UserCreate,
    db: AsyncSession = Depends(get_db_session)
):
    """
    Register a new user.

    - **username**: Username (alphanumeric, 3-100 chars)
    - **email**: Email address
    - **password**: Password (min 8 chars, 1 uppercase, 1 digit)
    - **full_name**: Optional full name
    - **roles**: User roles (admin, doctor, technician)

    Returns:
        Created user object
    """
    try:
        auth_service = AuthService(db)
        user = await auth_service.create_user(user_data)
        return user
    except Exception as e:
        logger.error(f"Registration failed: {e}")
        raise


@router.get("/", response_model=UserListResponse)
async def list_users(
    page: int = 1,
    page_size: int = 20,
    active: bool = None,
    db: AsyncSession = Depends(get_db_session)
):
    """
    List all users with pagination.

    - **page**: Page number (default: 1)
    - **page_size**: Items per page (default: 20)
    - **active**: Filter by active status

    Returns:
        Paginated list of users
    """
    try:
        user_repo = UserRepository(db)
        users, total = await user_repo.list(
            page=page,
            page_size=page_size,
            active=active
        )
        return UserListResponse(
            users=users,
            total=total,
            page=page,
            page_size=page_size,
            total_pages=(total + page_size - 1) // page_size
        )
    except Exception as e:
        logger.error(f"Failed to list users: {e}")
        raise


@router.get("/{user_id}", response_model=UserDetailResponse)
async def get_user(
    user_id: int,
    db: AsyncSession = Depends(get_db_session)
):
    """
    Get user by ID.

    - **user_id**: User ID

    Returns:
        User information
    """
    try:
        auth_service = AuthService(db)
        user = await auth_service.get_user_by_id(user_id)

        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found",
            )

        return UserDetailResponse.model_validate(user)
    except Exception as e:
        logger.error(f"Failed to get user: {e}")
        raise


@router.put("/{user_id}", response_model=UserResponse)
async def update_user(
    user_id: int,
    user_data: UserUpdate,
    db: AsyncSession = Depends(get_db_session)
):
    """
    Update user.

    - **user_id**: User ID
    - **email**: Optional new email
    - **full_name**: Optional new full name
    - **password**: Optional new password

    Returns:
        Updated user
    """
    try:
        auth_service = AuthService(db)
        user = await auth_service.update(user_id, user_data)

        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found",
            )

        return user
    except Exception as e:
        logger.error(f"Failed to update user: {e}")
        raise


@router.delete("/{user_id}", response_model=dict)
async def delete_user(
    user_id: int,
    db: AsyncSession = Depends(get_db_session)
):
    """
    Delete user.

    - **user_id**: User ID

    Returns:
        Deletion confirmation
    """
    try:
        auth_service = AuthService(db)
        result = await auth_service.delete(user_id)

        if not result:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found",
            )

        return {"message": "User deleted successfully"}
    except Exception as e:
        logger.error(f"Failed to delete user: {e}")
        raise
