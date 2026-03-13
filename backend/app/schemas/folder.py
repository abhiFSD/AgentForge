"""Folder Pydantic schemas."""

from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
from uuid import UUID


class FolderBase(BaseModel):
    """Base folder schema with common fields."""
    name: str = Field(..., min_length=1, max_length=100, description="Folder name")
    parent_id: Optional[UUID] = Field(None, description="Parent folder ID for nested folders")


class FolderCreate(FolderBase):
    """Schema for creating a new folder."""
    pass


class FolderUpdate(BaseModel):
    """Schema for updating a folder."""
    name: Optional[str] = Field(None, min_length=1, max_length=100, description="New folder name")
    parent_id: Optional[UUID] = Field(None, description="New parent folder ID (for moving)")


class FolderResponse(FolderBase):
    """Schema for folder response."""
    id: UUID
    workspace_id: UUID
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


# Example for documentation
EXAMPLE_FOLDER = {
    "id": "770e8400-e29b-41d4-a716-446655440000",
    "workspace_id": "660e8400-e29b-41d4-a716-446655440000",
    "name": "Invoices",
    "parent_id": None,
    "created_at": "2026-02-12T10:00:00Z",
    "updated_at": "2026-02-12T10:00:00Z"
}
