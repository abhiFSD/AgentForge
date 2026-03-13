"""File schemas for upload and management"""
from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
from uuid import UUID

from app.models.file import VectorStatus


class FileBase(BaseModel):
    """Base file schema"""
    name: str
    file_type: Optional[str] = None


class FileCreate(FileBase):
    """Schema for creating a file record"""
    folder_id: UUID
    s3_key: str
    size_bytes: int


class FileUpdate(BaseModel):
    """Schema for updating a file"""
    name: Optional[str] = None
    vector_status: Optional[VectorStatus] = None
    vector_error: Optional[str] = None


class FileResponse(FileBase):
    """Complete file response"""
    id: UUID
    folder_id: UUID
    s3_key: str
    size_bytes: int
    vector_status: VectorStatus
    vector_error: Optional[str] = None
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class UploadUrlRequest(BaseModel):
    """Request schema for presigned upload URL"""
    filename: str = Field(..., min_length=1, max_length=255)
    file_type: str
    file_size: int = Field(..., gt=0)
    folder_id: UUID


class UploadUrlResponse(BaseModel):
    """Response with presigned URL and file metadata"""
    file_id: UUID
    upload_url: str
    upload_fields: dict
    s3_key: str
    expires_in: int = 3600  # seconds


class FileConfirmRequest(BaseModel):
    """Confirmation that upload completed"""
    file_id: UUID


class FileListResponse(BaseModel):
    """List of files with metadata"""
    files: list[FileResponse]
    total: int
    page: int
    page_size: int


class FileDownloadResponse(BaseModel):
    """Download URL response"""
    download_url: str
    expires_in: int = 900  # 15 minutes


# Example responses for documentation
EXAMPLE_FILE = {
    "id": "880e8400-e29b-41d4-a716-446655440000",
    "folder_id": "770e8400-e29b-41d4-a716-446655440000",
    "name": "invoice_march.pdf",
    "s3_key": "users/550e8400/files/880e8400-invoice_march.pdf",
    "file_type": "pdf",
    "size_bytes": 245678,
    "vector_status": "ready",
    "vector_error": None,
    "created_at": "2026-02-12T10:00:00Z",
    "updated_at": "2026-02-12T10:00:00Z"
}
