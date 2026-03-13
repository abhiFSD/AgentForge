"""
User API endpoints.
Handles user profile, settings, and usage tracking.
"""
from datetime import datetime, timezone
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, EmailStr
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, get_db
from app.models.user import User


router = APIRouter()


# Response schemas
class UserResponse(BaseModel):
    """User profile response."""
    id: str
    email: EmailStr
    name: Optional[str] = None
    image: Optional[str] = None
    created_at: datetime
    
    class Config:
        from_attributes = True


class UsageResponse(BaseModel):
    """User usage statistics."""
    tokens_used: int = 0
    tokens_limit: int = 100000  # Default free tier
    messages_sent: int = 0
    agents_created: int = 0
    files_uploaded: int = 0
    storage_used_mb: float = 0.0
    storage_limit_mb: float = 100.0  # Default free tier
    billing_period_start: datetime
    billing_period_end: datetime


class UpdateProfileRequest(BaseModel):
    """Request to update user profile."""
    name: Optional[str] = None
    image: Optional[str] = None


@router.get("/me", response_model=UserResponse)
async def get_current_user_profile(
    current_user: User = Depends(get_current_user)
) -> UserResponse:
    """
    Get the current user's profile.
    """
    return UserResponse(
        id=str(current_user.id),
        email=current_user.email,
        name=current_user.name,
        image=getattr(current_user, 'image', None),
        created_at=current_user.created_at
    )


@router.patch("/me", response_model=UserResponse)
async def update_current_user_profile(
    request: UpdateProfileRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
) -> UserResponse:
    """
    Update the current user's profile.
    """
    if request.name is not None:
        current_user.name = request.name
    if request.image is not None and hasattr(current_user, 'image'):
        current_user.image = request.image
    
    current_user.updated_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(current_user)
    
    return UserResponse(
        id=str(current_user.id),
        email=current_user.email,
        name=current_user.name,
        image=getattr(current_user, 'image', None),
        created_at=current_user.created_at
    )


@router.get("/usage", response_model=UsageResponse)
async def get_current_user_usage(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
) -> UsageResponse:
    """
    Get the current user's usage statistics.
    """
    # Calculate billing period (monthly, starting from user creation)
    now = datetime.now(timezone.utc)
    created = current_user.created_at
    
    # Find current billing period start (same day of month as creation)
    if now.day >= created.day:
        period_start = now.replace(day=created.day, hour=0, minute=0, second=0, microsecond=0)
    else:
        # Go back a month
        if now.month == 1:
            period_start = now.replace(year=now.year - 1, month=12, day=created.day, hour=0, minute=0, second=0, microsecond=0)
        else:
            period_start = now.replace(month=now.month - 1, day=created.day, hour=0, minute=0, second=0, microsecond=0)
    
    # Period end is one month after start
    if period_start.month == 12:
        period_end = period_start.replace(year=period_start.year + 1, month=1)
    else:
        period_end = period_start.replace(month=period_start.month + 1)
    
    # TODO: Query actual usage from database when usage tracking is implemented
    # For now, return default values
    return UsageResponse(
        tokens_used=0,
        tokens_limit=100000,
        messages_sent=0,
        agents_created=0,
        files_uploaded=0,
        storage_used_mb=0.0,
        storage_limit_mb=100.0,
        billing_period_start=period_start,
        billing_period_end=period_end
    )
