"""Folder API endpoints."""

from typing import List, Optional
from uuid import UUID

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.api.deps import get_db, get_current_user, verify_workspace_access, verify_folder_access
from app.models.user import User
from app.models.workspace import Workspace
from app.models.folder import Folder
from app.schemas.folder import (
    FolderCreate,
    FolderUpdate,
    FolderResponse,
    EXAMPLE_FOLDER
)
from app.services.folder_service import FolderService


router = APIRouter()


@router.get(
    "/workspaces/{workspace_id}/folders",
    response_model=List[FolderResponse],
    summary="List folders in workspace",
    description="Get all folders in a workspace, optionally filtered by parent"
)
def list_folders(
    workspace_id: UUID,
    parent_id: Optional[UUID] = Query(None, description="Filter by parent folder ID"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    List folders in a workspace.
    
    Can be filtered by parent_id to get only direct children of a folder,
    or omit parent_id to get all folders (flat list).
    
    Args:
        workspace_id: ID of workspace
        parent_id: Optional parent folder ID to filter by
    
    Returns:
        List of folders
    
    Raises:
        HTTPException: If workspace not found or access denied
    """
    # Verify workspace access
    workspace = verify_workspace_access(workspace_id, current_user, db)
    
    service = FolderService(db)
    folders = service.list_folders(workspace_id, parent_id)
    return folders


@router.post(
    "/workspaces/{workspace_id}/folders",
    response_model=FolderResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create folder",
    description="Create a new folder in a workspace"
)
def create_folder(
    workspace_id: UUID,
    data: FolderCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Create a new folder in a workspace.
    
    Args:
        workspace_id: ID of workspace
        data: Folder creation data (name, optional parent_id)
    
    Returns:
        Created folder
    
    Raises:
        HTTPException: If workspace not found, parent folder invalid, or access denied
    """
    # Verify workspace access
    workspace = verify_workspace_access(workspace_id, current_user, db)
    
    service = FolderService(db)
    folder = service.create_folder(workspace_id, data, current_user.id)
    return folder


@router.get(
    "/folders/{folder_id}",
    response_model=FolderResponse,
    summary="Get folder",
    description="Get details of a specific folder",
    responses={
        200: {
            "description": "Folder details",
            "content": {
                "application/json": {
                    "example": EXAMPLE_FOLDER
                }
            }
        },
        404: {"description": "Folder not found"},
        403: {"description": "Access denied"}
    }
)
def get_folder(
    folder_id: UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get folder by ID.
    
    Args:
        folder_id: ID of folder to retrieve
    
    Returns:
        Folder details
    
    Raises:
        HTTPException: If folder not found or access denied
    """
    folder = verify_folder_access(folder_id, current_user, db)
    return folder


@router.patch(
    "/folders/{folder_id}",
    response_model=FolderResponse,
    summary="Update folder",
    description="Update folder details (rename, move to different parent)"
)
def update_folder(
    folder_id: UUID,
    data: FolderUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Update folder details.
    
    Can be used to:
    - Rename folder (update name)
    - Move folder (update parent_id)
    
    Args:
        folder_id: ID of folder to update
        data: Updated folder data
    
    Returns:
        Updated folder
    
    Raises:
        HTTPException: If folder not found, circular reference detected, or access denied
    """
    # Verify folder access
    folder = verify_folder_access(folder_id, current_user, db)
    
    service = FolderService(db)
    updated_folder = service.update_folder(folder_id, data, current_user.id)
    return updated_folder


@router.delete(
    "/folders/{folder_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete folder",
    description="Delete folder and all its contents (subfolders and files)"
)
def delete_folder(
    folder_id: UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Delete folder and all its contents.
    
    This will cascade delete:
    - All subfolders (recursively)
    - All files in the folder and subfolders
    
    Files in S3 and vectors in Qdrant will be deleted via background jobs.
    
    Args:
        folder_id: ID of folder to delete
    
    Raises:
        HTTPException: If folder not found or access denied
    """
    # Verify folder access
    folder = verify_folder_access(folder_id, current_user, db)
    
    service = FolderService(db)
    service.delete_folder(folder_id, current_user.id)


@router.get(
    "/folders/{folder_id}/tree",
    summary="Get folder tree",
    description="Get folder and all its descendants in a tree structure"
)
def get_folder_tree(
    folder_id: UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get folder tree structure.
    
    Returns the folder and all its descendants (children, grandchildren, etc.)
    in a nested tree structure.
    
    Args:
        folder_id: ID of root folder
    
    Returns:
        Folder tree with nested children
    
    Raises:
        HTTPException: If folder not found or access denied
    """
    # Verify folder access
    folder = verify_folder_access(folder_id, current_user, db)
    
    service = FolderService(db)
    tree = service.get_folder_tree(folder_id)
    return tree


@router.get(
    "/folders/{folder_id}/stats",
    summary="Get folder statistics",
    description="Get statistics for a folder (file count, total size, etc.)"
)
def get_folder_stats(
    folder_id: UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get folder statistics.
    
    Returns:
        - file_count: Number of files in folder
        - subfolder_count: Number of direct subfolders
        - total_size_bytes: Total file storage in bytes
        - total_size_mb: Total file storage in MB
    
    Args:
        folder_id: ID of folder
    
    Returns:
        Folder statistics
    
    Raises:
        HTTPException: If folder not found or access denied
    """
    # Verify folder access
    folder = verify_folder_access(folder_id, current_user, db)
    
    service = FolderService(db)
    stats = service.get_folder_stats(folder_id)
    return stats


# ============================================================================
# Files in Folder Endpoint (for convenience)
# ============================================================================

@router.get(
    "/{folder_id}/files",
    summary="List files in folder",
    description="Get all files in a folder with pagination"
)
def list_files_in_folder(
    folder_id: UUID,
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(50, ge=1, le=100, description="Items per page"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    List all files in a folder with pagination.
    
    Args:
        folder_id: Folder ID
        page: Page number (default: 1)
        page_size: Items per page (default: 50, max: 100)
    
    Returns:
        List of files with metadata
    """
    from app.services.file_service import FileService
    from app.schemas.file import FileListResponse
    from app.models.file import File
    
    file_service = FileService(db)
    
    files = file_service.list_files(
        folder_id=folder_id,
        user_id=current_user.id,
        page=page,
        page_size=page_size
    )
    
    # Get total count for pagination
    total = db.query(File).filter(File.folder_id == folder_id).count()
    
    return FileListResponse(
        files=files,
        total=total,
        page=page,
        page_size=page_size
    )
