"""
Authentication routes for user registration, login, and token management.
"""

from datetime import timedelta
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from pydantic import BaseModel, EmailStr

from app.core.database import get_db
from app.core.security import (
    verify_password,
    get_password_hash,
    create_access_token,
    decode_access_token,
    generate_anonymous_user_id
)
from app.core.config import settings
from app.models.user import User
import uuid

router = APIRouter()
security = HTTPBearer(auto_error=False)


class TokenResponse(BaseModel):
    """Token response model."""
    access_token: str
    token_type: str = "bearer"
    user_id: str
    is_anonymous: bool


class UserRegister(BaseModel):
    """User registration model."""
    username: str
    email: EmailStr
    password: str


class UserLogin(BaseModel):
    """User login model."""
    email: EmailStr
    password: str


class AnonymousUserResponse(BaseModel):
    """Response for anonymous user creation."""
    access_token: str
    token_type: str = "bearer"
    user_id: str


@router.post("/register", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
async def register(
    user_data: UserRegister,
    db: AsyncSession = Depends(get_db)
):
    """
    Register a new user.
    """
    import logging
    logger = logging.getLogger(__name__)
    
    try:
        # Check if user already exists
        result = await db.execute(
            select(User).where(
                (User.email == user_data.email) | (User.username == user_data.username)
            )
        )
        existing_user = result.scalar_one_or_none()
        
        if existing_user:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email or username already registered"
            )
        
        # Create new user
        new_user = User(
            id=uuid.uuid4(),
            username=user_data.username,
            email=user_data.email,
            hashed_password=get_password_hash(user_data.password),
            is_anonymous=False,
            is_active=True
        )
        
        db.add(new_user)
        await db.commit()
        await db.refresh(new_user)
        
        # Generate access token
        access_token = create_access_token(
            data={"sub": str(new_user.id), "is_anonymous": False}
        )
        
        return TokenResponse(
            access_token=access_token,
            user_id=str(new_user.id),
            is_anonymous=False
        )
    except HTTPException:
        raise
    except Exception as e:
        import traceback
        logger.error(f"Error registering user: {str(e)}")
        logger.error(traceback.format_exc())
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error registering user: {str(e)}"
        )


@router.post("/login", response_model=TokenResponse)
async def login(
    credentials: UserLogin,
    db: AsyncSession = Depends(get_db)
):
    """
    Authenticate user and return access token.
    """
    # Find user by email
    result = await db.execute(select(User).where(User.email == credentials.email))
    user = result.scalar_one_or_none()
    
    if not user or not user.hashed_password:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password"
        )
    
    # Verify password
    if not verify_password(credentials.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password"
        )
    
    # Update last login
    from datetime import datetime
    user.last_login = datetime.utcnow()
    await db.commit()
    
    # Generate access token
    access_token = create_access_token(
        data={"sub": str(user.id), "is_anonymous": False}
    )
    
    return TokenResponse(
        access_token=access_token,
        user_id=str(user.id),
        is_anonymous=False
    )


@router.post("/anonymous", response_model=AnonymousUserResponse)
async def create_anonymous_user(
    db: AsyncSession = Depends(get_db)
):
    """
    Create an anonymous user session for first-time visitors.
    Anonymous users can still persist chat history.
    """
    # Create anonymous user
    anonymous_user = User(
        id=uuid.uuid4(),
        is_anonymous=True,
        is_active=True
    )
    
    db.add(anonymous_user)
    await db.commit()
    await db.refresh(anonymous_user)
    
    # Generate access token
    access_token = create_access_token(
        data={"sub": str(anonymous_user.id), "is_anonymous": True}
    )
    
    return AnonymousUserResponse(
        access_token=access_token,
        user_id=str(anonymous_user.id)
    )


@router.get("/me")
async def get_current_user_info(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(security),
    db: AsyncSession = Depends(get_db)
):
    """
    Get current user information.
    """
    if not credentials:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required"
        )
    
    token = credentials.credentials
    payload = decode_access_token(token)
    
    if payload is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token"
        )
    
    user_id = payload.get("sub")
    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    return {
        "user_id": str(user.id),
        "username": user.username,
        "email": user.email,
        "is_anonymous": user.is_anonymous,
        "created_at": user.created_at.isoformat()
    }



