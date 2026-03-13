"""
Authentication endpoints - Registration, Login
"""
import logging
from typing import Dict, Any
from datetime import timedelta

from fastapi import APIRouter, HTTPException, status, Depends
from sqlalchemy.orm import Session
from pydantic import BaseModel, EmailStr, Field

from app.api.deps import get_db
from app.core.config import settings
from app.core.security import hash_password, verify_password, create_access_token
from app.models.user import User
from app.services.workspace_service import WorkspaceService
from app.schemas.workspace import WorkspaceCreate

logger = logging.getLogger(__name__)
router = APIRouter()


# ==========================================
# Request/Response Schemas
# ==========================================

class RegisterRequest(BaseModel):
    """User registration request."""
    email: EmailStr
    password: str = Field(..., min_length=8, max_length=100)
    name: str = Field(..., min_length=1, max_length=100)
    language: str = Field(default="en", max_length=10)


class LoginRequest(BaseModel):
    """User login request."""
    email: EmailStr
    password: str


class AuthResponse(BaseModel):
    """Authentication response."""
    access_token: str
    token_type: str = "bearer"
    user: Dict[str, Any]


# ==========================================
# Endpoints
# ==========================================

@router.post(
    "/register",
    response_model=AuthResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Register new user",
    description="Create a new user account with email and password"
)
async def register(
    data: RegisterRequest,
    db: Session = Depends(get_db)
):
    """
    Register a new user.
    
    Args:
        data: Registration data (email, password, name)
        db: Database session
        
    Returns:
        Auth response with JWT token and user data
        
    Raises:
        HTTPException: If email already exists
    """
    # Check if user already exists
    existing_user = db.query(User).filter(User.email == data.email).first()
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )
    
    # Hash password
    password_hash = hash_password(data.password)
    
    # Create user
    user = User(
        email=data.email,
        name=data.name,
        password_hash=password_hash,
        language=data.language
    )
    
    db.add(user)
    db.commit()
    db.refresh(user)
    
    logger.info(f"Created user: {user.email} ({user.id})")
    
    # Create default workspace
    try:
        workspace_service = WorkspaceService(db)
        workspace = workspace_service.create_workspace(
            user_id=user.id,
            data=WorkspaceCreate(name="My Workspace")
        )
        logger.info(f"Created default workspace for user {user.email}: {workspace.id}")
    except Exception as e:
        logger.error(f"Failed to create default workspace: {e}")
        # Don't fail registration if workspace creation fails
    
    # Generate JWT token
    access_token = create_access_token(
        data={
            "sub": str(user.id),
            "email": user.email,
            "name": user.name,
        },
        expires_delta=timedelta(seconds=settings.JWT_EXPIRATION)
    )
    
    return AuthResponse(
        access_token=access_token,
        user={
            "id": str(user.id),
            "email": user.email,
            "name": user.name,
            "plan": user.plan.value,
            "language": user.language,
        }
    )


@router.post(
    "/login",
    response_model=AuthResponse,
    status_code=status.HTTP_200_OK,
    summary="Login user",
    description="Authenticate user with email and password"
)
async def login(
    data: LoginRequest,
    db: Session = Depends(get_db)
):
    """
    Login user with email and password.
    
    Args:
        data: Login credentials (email, password)
        db: Database session
        
    Returns:
        Auth response with JWT token and user data
        
    Raises:
        HTTPException: If credentials are invalid
    """
    # Find user
    user = db.query(User).filter(User.email == data.email).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password"
        )
    
    # Check if user has password (OAuth users don't)
    if not user.password_hash:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="This account uses OAuth login. Please sign in with Google."
        )
    
    # Verify password
    if not verify_password(data.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password"
        )
    
    logger.info(f"User logged in: {user.email}")
    
    # Generate JWT token
    access_token = create_access_token(
        data={
            "sub": str(user.id),
            "email": user.email,
            "name": user.name,
        },
        expires_delta=timedelta(seconds=settings.JWT_EXPIRATION)
    )
    
    return AuthResponse(
        access_token=access_token,
        user={
            "id": str(user.id),
            "email": user.email,
            "name": user.name,
            "plan": user.plan.value,
            "language": user.language,
        }
    )


@router.post(
    "/google",
    response_model=AuthResponse,
    status_code=status.HTTP_200_OK,
    summary="Google OAuth callback",
    description="Handle Google OAuth sign-in (called by NextAuth)"
)
async def google_oauth(
    email: EmailStr,
    name: str,
    google_id: str,
    db: Session = Depends(get_db)
):
    """
    Handle Google OAuth sign-in.
    
    This endpoint is called by NextAuth after successful Google OAuth.
    It creates or updates the user in the database.
    
    Args:
        email: User's email from Google
        name: User's name from Google
        google_id: Google user ID
        db: Database session
        
    Returns:
        Auth response with JWT token and user data
    """
    # Find existing user by email or google_id
    user = db.query(User).filter(
        (User.email == email) | (User.google_id == google_id)
    ).first()
    
    if user:
        # Update existing user
        if not user.google_id:
            user.google_id = google_id
        if user.email != email:
            user.email = email
        if user.name != name:
            user.name = name
        db.commit()
        db.refresh(user)
        logger.info(f"Updated user from Google OAuth: {user.email}")
    else:
        # Create new user
        user = User(
            email=email,
            name=name,
            google_id=google_id,
            language="en"
        )
        db.add(user)
        db.commit()
        db.refresh(user)
        logger.info(f"Created user from Google OAuth: {user.email}")
        
        # Create default workspace
        try:
            workspace_service = WorkspaceService(db)
            workspace = workspace_service.create_workspace(
                user_id=user.id,
                data=WorkspaceCreate(name="My Workspace")
            )
            logger.info(f"Created default workspace for user {user.email}: {workspace.id}")
        except Exception as e:
            logger.error(f"Failed to create default workspace: {e}")
    
    # Generate JWT token
    access_token = create_access_token(
        data={
            "sub": str(user.id),
            "email": user.email,
            "name": user.name,
        },
        expires_delta=timedelta(seconds=settings.JWT_EXPIRATION)
    )
    
    return AuthResponse(
        access_token=access_token,
        user={
            "id": str(user.id),
            "email": user.email,
            "name": user.name,
            "plan": user.plan.value,
            "language": user.language,
        }
    )
