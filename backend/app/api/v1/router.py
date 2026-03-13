"""
Main API router for v1.
Combines all endpoint routers with proper prefixes and tags.
"""
from uuid import UUID
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.api.deps import get_db, get_current_user
from app.api.v1 import (
    auth,
    users,
    workspaces,
    folders,
    files,
    agents,
    integrations,
    chat,
    health,
)

# Create main API router
api_router = APIRouter()

# Include all routers with prefixes and tags
# Authentication (no prefix - /api/v1/auth)
api_router.include_router(
    auth.router,
    prefix="/auth",
    tags=["Authentication"]
)

# Health checks
api_router.include_router(
    health.router,
    prefix="/health",
    tags=["Health"]
)

# Users
api_router.include_router(
    users.router,
    prefix="/users",
    tags=["Users"]
)

# Workspaces
api_router.include_router(
    workspaces.router,
    prefix="/workspaces",
    tags=["Workspaces"]
)

# Folders (nested under workspaces in some routes, standalone in others)
api_router.include_router(
    folders.router,
    prefix="/folders",
    tags=["Folders"]
)

# Files
api_router.include_router(
    files.router,
    prefix="/files",
    tags=["Files"]
)

# Agents
api_router.include_router(
    agents.router,
    prefix="/agents",
    tags=["Agents"]
)

# Integrations
api_router.include_router(
    integrations.router,
    prefix="/integrations",
    tags=["Integrations"]
)

# Chat
api_router.include_router(
    chat.router,
    prefix="/chat",
    tags=["Chat"]
)


# ============================================================================
# Direct Folder Endpoints (at /api/v1/folders/{id})
# ============================================================================
from fastapi import Query
from typing import Optional

@api_router.get("/folders/{folder_id}")
def get_folder_direct(
    folder_id: UUID,
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get folder by ID."""
    from app.services.folder_service import FolderService
    
    folder_service = FolderService(db)
    folder = folder_service.get_folder(folder_id=folder_id, user_id=current_user.id)
    if not folder:
        raise HTTPException(status_code=404, detail="Folder not found")
    return folder


@api_router.patch("/folders/{folder_id}")
def update_folder_direct(
    folder_id: UUID,
    folder_data: dict,
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Update folder by ID."""
    from app.services.folder_service import FolderService
    from app.schemas.folder import FolderUpdate
    
    folder_service = FolderService(db)
    # Convert dict to FolderUpdate schema
    update_data = FolderUpdate(**folder_data)
    # update_folder raises HTTPException if folder not found
    folder = folder_service.update_folder(
        folder_id=folder_id,
        data=update_data,
        user_id=current_user.id
    )
    return folder


@api_router.delete("/folders/{folder_id}", status_code=204)
def delete_folder_direct(
    folder_id: UUID,
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Delete folder by ID."""
    from app.services.folder_service import FolderService
    
    folder_service = FolderService(db)
    # delete_folder raises HTTPException if folder not found
    folder_service.delete_folder(folder_id=folder_id, user_id=current_user.id)
    return None
