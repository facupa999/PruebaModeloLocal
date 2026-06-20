"""
Authentication routes.
"""
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.ext.asyncio import AsyncSession
from app.database.session import get_db_session
from app.schemas.auth import (
    UserCreate, UserUpdate, UserResponse, TokenPair,
    TokenRefresh, TokenResponse, LoginResponse, PasswordResetRequest, PasswordReset
)
from app.schemas.user import UserDetailResponse
from app.services.auth_service import AuthService
from app.utils.security import verify_refresh_token
import structlog

router = APIRouter(prefix="/auth", tags=["Authentication"])

logger = structlog.get_logger()


@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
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


@router.post("/login", response_model=LoginResponse)
async def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: AsyncSession = Depends(get_db_session)
):
    """
    Login and get access/refresh tokens.
    
    - **username**: Username
    - **password**: Password
    
    Returns:
        Access token, refresh token, and user info
    """
    try:
        auth_service = AuthService(db)
        user = await auth_service.authenticate(
            username=form_data.username,
            password=form_data.password
        )
        
        if not user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Incorrect username or password",
                headers={"WWW-Authenticate": "Bearer"},
            )
        
        access_token, refresh_token = await auth_service.create_tokens(
            user_id=user.id,
            username=user.username,
            email=user.email
        )
        
        return LoginResponse(
            access_token=access_token,
            refresh_token=refresh_token,
            token_type="bearer",
            expires_in=900,  # 15 minutes * 60
            user=UserResponse.model_validate(user)
        )
    except Exception as e:
        logger.error(f"Login failed: {e}")
        raise


@router.post("/refresh", response_model=TokenResponse)
async def refresh_token(
    token_data: TokenRefresh,
    db: AsyncSession = Depends(get_db_session)
):
    """
    Refresh access token using refresh token.
    
    - **refresh_token**: Valid refresh token
    
    Returns:
        New access token and expiration
    """
    try:
        payload = verify_refresh_token(token_data.refresh_token)
        
        if not payload:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid or expired refresh token",
            )
        
        auth_service = AuthService(db)
        user = await auth_service.get_user_by_id(payload["sub"])
        
        if not user or not user.is_active:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="User not found or inactive",
            )
        
        access_token, new_refresh_token = await auth_service.create_tokens(
            user_id=user.id,
            username=user.username,
            email=user.email
        )
        
        return TokenResponse(
            access_token=access_token,
            token_type="bearer",
            expires_in=900
        )
    except Exception as e:
        logger.error(f"Token refresh failed: {e}")
        raise


@router.get("/me", response_model=UserDetailResponse)
async def get_current_user(
    db: AsyncSession = Depends(get_db_session)
):
    """
    Get current authenticated user.
    
    Requires valid access token in Authorization header.
    
    Returns:
        Current user information
    """
    # This would need dependency injection for current user
    # For now, returning placeholder
    raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Authentication required",
    )


@router.get("/users/{user_id}", response_model=UserDetailResponse)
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
    auth_service = AuthService(db)
    user = await auth_service.get_user_by_id(user_id)
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
        )
    
    return UserDetailResponse.model_validate(user)
