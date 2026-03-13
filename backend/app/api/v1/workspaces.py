"""Workspace API endpoints."""

from typing import List
from uuid import UUID

from fastapi import APIRouter, Depends, status, Query
from typing import Optional
from sqlalchemy.orm import Session

from app.api.deps import get_db, get_current_user
from app.models.user import User
from app.schemas.workspace import (
    WorkspaceCreate,
    WorkspaceUpdate,
    WorkspaceResponse,
    EXAMPLE_WORKSPACE
)
from app.services.workspace_service import WorkspaceService


router = APIRouter()


@router.get(
    "",
    response_model=List[WorkspaceResponse],
    summary="List user's workspaces",
    description="Get all workspaces owned by the current user"
)
def list_workspaces(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    List all workspaces for the current user.
    
    Returns:
        List of workspaces
    """
    service = WorkspaceService(db)
    workspaces = service.list_workspaces(current_user.id)
    return workspaces


@router.post(
    "",
    response_model=WorkspaceResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create workspace",
    description="Create a new workspace for the current user"
)
def create_workspace(
    data: WorkspaceCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Create a new workspace.
    
    Args:
        data: Workspace creation data
    
    Returns:
        Created workspace
    """
    service = WorkspaceService(db)
    workspace = service.create_workspace(current_user.id, data)
    return workspace


@router.get(
    "/{workspace_id}",
    response_model=WorkspaceResponse,
    summary="Get workspace",
    description="Get details of a specific workspace",
    responses={
        200: {
            "description": "Workspace details",
            "content": {
                "application/json": {
                    "example": EXAMPLE_WORKSPACE
                }
            }
        },
        404: {"description": "Workspace not found"},
        403: {"description": "Access denied"}
    }
)
def get_workspace(
    workspace_id: UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get workspace by ID.
    
    Args:
        workspace_id: ID of workspace to retrieve
    
    Returns:
        Workspace details
    
    Raises:
        HTTPException: If workspace not found or access denied
    """
    service = WorkspaceService(db)
    workspace = service.get_workspace(workspace_id, current_user.id)
    return workspace


@router.patch(
    "/{workspace_id}",
    response_model=WorkspaceResponse,
    summary="Update workspace (PATCH)",
    description="Update workspace details (name, etc.)"
)
@router.put(
    "/{workspace_id}",
    response_model=WorkspaceResponse,
    summary="Update workspace (PUT)",
    description="Update workspace details (name, etc.)"
)
def update_workspace(
    workspace_id: UUID,
    data: WorkspaceUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Update workspace details.
    
    Args:
        workspace_id: ID of workspace to update
        data: Updated workspace data
    
    Returns:
        Updated workspace
    
    Raises:
        HTTPException: If workspace not found or access denied
    """
    service = WorkspaceService(db)
    workspace = service.update_workspace(workspace_id, current_user.id, data)
    return workspace


@router.delete(
    "/{workspace_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete workspace",
    description="Delete workspace and all its contents (folders, files, agents)"
)
def delete_workspace(
    workspace_id: UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Delete workspace and all its contents.
    
    This will cascade delete:
    - All folders in the workspace
    - All files in those folders
    - All agents in the workspace
    
    Files in S3 and vectors in Qdrant will be deleted via background jobs.
    
    Args:
        workspace_id: ID of workspace to delete
    
    Raises:
        HTTPException: If workspace not found or access denied
    """
    service = WorkspaceService(db)
    service.delete_workspace(workspace_id, current_user.id)


@router.get(
    "/{workspace_id}/stats",
    summary="Get workspace statistics",
    description="Get usage statistics for a workspace"
)
def get_workspace_stats(
    workspace_id: UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get workspace statistics.
    
    Returns:
        - folder_count: Number of folders
        - file_count: Number of files
        - total_size_bytes: Total file storage in bytes
        - total_size_mb: Total file storage in MB
    
    Args:
        workspace_id: ID of workspace
    
    Returns:
        Workspace statistics
    
    Raises:
        HTTPException: If workspace not found or access denied
    """
    service = WorkspaceService(db)
    stats = service.get_workspace_stats(workspace_id, current_user.id)
    return stats


# ============================================================================
# Folder Endpoints (under workspaces for proper nesting)
# ============================================================================

@router.get(
    "/{workspace_id}/folders",
    summary="List folders in workspace",
    description="Get all folders in a workspace, optionally filtered by parent"
)
def list_workspace_folders(
    workspace_id: UUID,
    parent_id: Optional[UUID] = Query(None, description="Filter by parent folder ID"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """List folders in a workspace."""
    from app.services.folder_service import FolderService
    from app.models.workspace import Workspace
    
    # Verify workspace access
    workspace = db.query(Workspace).filter(
        Workspace.id == workspace_id,
        Workspace.user_id == current_user.id
    ).first()
    if not workspace:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="Workspace not found")
    
    folder_service = FolderService(db)
    folders = folder_service.list_folders(
        workspace_id=workspace_id,
        parent_id=parent_id
    )
    return folders


@router.post(
    "/{workspace_id}/folders",
    status_code=201,
    summary="Create folder in workspace"
)
def create_workspace_folder(
    workspace_id: UUID,
    folder_data: dict,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Create a new folder in a workspace."""
    from app.services.folder_service import FolderService
    
    folder_service = FolderService(db)
    folder = folder_service.create_folder(
        workspace_id=workspace_id,
        user_id=current_user.id,
        name=folder_data.get("name"),
        parent_id=folder_data.get("parent_id")
    )
    return folder
