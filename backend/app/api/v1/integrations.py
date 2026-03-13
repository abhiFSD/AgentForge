"""
Integration management endpoints
"""
import logging
from typing import List
from uuid import UUID

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.api.deps import get_db, get_current_user
from app.models.user import User
from app.schemas.integration import (
    IntegrationCreate,
    IntegrationUpdate,
    IntegrationResponse,
    IntegrationTestResponse
)
from app.services.integration_service import IntegrationService

logger = logging.getLogger(__name__)
router = APIRouter()


@router.get(
    "",
    response_model=List[IntegrationResponse],
    summary="List integrations",
    description="Get all integrations for the current user"
)
def list_integrations(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    List all integrations owned by current user
    
    Returns:
        List of integrations (config fields encrypted, not exposed)
    """
    service = IntegrationService(db)
    integrations = service.list_integrations(current_user.id)
    return integrations


@router.post(
    "",
    response_model=IntegrationResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create integration",
    description="Add a new integration (OAuth, database, API, etc.)"
)
def create_integration(
    data: IntegrationCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Create new integration
    
    Integration config is encrypted before storage.
    For OAuth integrations, exchange code for tokens first.
    
    Args:
        data: Integration creation data
        current_user: Authenticated user
        db: Database session
        
    Returns:
        Created integration
    """
    service = IntegrationService(db)
    integration = service.create_integration(
        user_id=current_user.id,
        data=data
    )
    return integration


@router.get(
    "/{integration_id}",
    response_model=IntegrationResponse,
    summary="Get integration",
    description="Get integration details (without config)"
)
def get_integration(
    integration_id: UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get integration by ID
    
    Args:
        integration_id: Integration UUID
        current_user: Authenticated user
        db: Database session
        
    Returns:
        Integration details
    """
    service = IntegrationService(db)
    integration = service.get_integration(
        integration_id=integration_id,
        user_id=current_user.id
    )
    return integration


@router.patch(
    "/{integration_id}",
    response_model=IntegrationResponse,
    summary="Update integration",
    description="Update integration name or config"
)
def update_integration(
    integration_id: UUID,
    data: IntegrationUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Update integration
    
    Args:
        integration_id: Integration UUID
        data: Update data
        current_user: Authenticated user
        db: Database session
        
    Returns:
        Updated integration
    """
    service = IntegrationService(db)
    integration = service.update_integration(
        integration_id=integration_id,
        user_id=current_user.id,
        data=data
    )
    return integration


@router.delete(
    "/{integration_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete integration",
    description="Remove integration and disconnect from agents"
)
def delete_integration(
    integration_id: UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Delete integration
    
    Removes integration and all agent associations.
    For OAuth integrations, attempts to revoke tokens.
    
    Args:
        integration_id: Integration UUID
        current_user: Authenticated user
        db: Database session
    """
    service = IntegrationService(db)
    service.delete_integration(
        integration_id=integration_id,
        user_id=current_user.id
    )
    return None


@router.post(
    "/{integration_id}/test",
    response_model=IntegrationTestResponse,
    summary="Test integration",
    description="Test integration connection"
)
def test_integration(
    integration_id: UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Test integration connection
    
    Performs a simple operation to verify integration works:
    - OAuth: List resources (calendar events, files, etc.)
    - Database: Execute simple SELECT query
    - API: Make test API call
    
    Args:
        integration_id: Integration UUID
        current_user: Authenticated user
        db: Database session
        
    Returns:
        Test result with success status and message
    """
    service = IntegrationService(db)
    result = service.test_integration(
        integration_id=integration_id,
        user_id=current_user.id
    )
    return result
