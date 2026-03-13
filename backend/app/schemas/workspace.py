"""Workspace Pydantic schemas."""

from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
from uuid import UUID


class WorkspaceBase(BaseModel):
    """Base workspace schema with common fields."""
    name: str = Field(..., min_length=1, max_length=100, description="Workspace name")


class WorkspaceCreate(WorkspaceBase):
    """Schema for creating a new workspace."""
    pass


class WorkspaceUpdate(BaseModel):
    """Schema for updating a workspace."""
    name: Optional[str] = Field(None, min_length=1, max_length=100, description="New workspace name")


class WorkspaceResponse(WorkspaceBase):
    """Schema for workspace response."""
    id: UUID
    user_id: UUID
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


# Example for documentation
EXAMPLE_WORKSPACE = {
    "id": "660e8400-e29b-41d4-a716-446655440000",
    "user_id": "550e8400-e29b-41d4-a716-446655440000",
    "name": "My Business",
    "created_at": "2026-02-12T10:00:00Z",
    "updated_at": "2026-02-12T10:00:00Z"
}
