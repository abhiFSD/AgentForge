"""Pydantic schemas package."""

from app.schemas.workspace import (
    WorkspaceBase,
    WorkspaceCreate,
    WorkspaceUpdate,
    WorkspaceResponse,
    EXAMPLE_WORKSPACE
)

from app.schemas.folder import (
    FolderBase,
    FolderCreate,
    FolderUpdate,
    FolderResponse,
    EXAMPLE_FOLDER
)

__all__ = [
    # Workspace schemas
    "WorkspaceBase",
    "WorkspaceCreate",
    "WorkspaceUpdate",
    "WorkspaceResponse",
    "EXAMPLE_WORKSPACE",
    # Folder schemas
    "FolderBase",
    "FolderCreate",
    "FolderUpdate",
    "FolderResponse",
    "EXAMPLE_FOLDER",
]
