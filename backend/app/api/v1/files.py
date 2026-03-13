"""File management API endpoints"""
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List
from uuid import UUID

from app.api.deps import get_db, get_current_user
from app.schemas.file import (
    FileResponse, UploadUrlRequest, UploadUrlResponse,
    FileConfirmRequest, FileDownloadResponse, FileListResponse
)
from app.services.file_service import FileService
from app.models.user import User

router = APIRouter()


@router.post(
    "/folders/{folder_id}/files/upload-url",
    response_model=UploadUrlResponse,
    status_code=status.HTTP_200_OK,
    summary="Generate presigned upload URL"
)
async def generate_upload_url(
    folder_id: UUID,
    request: UploadUrlRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Generate a presigned S3 URL for direct file upload from browser
    
    - **folder_id**: Target folder ID
    - **filename**: Original filename
    - **file_type**: MIME type (e.g., application/pdf)
    - **file_size**: File size in bytes
    
    Returns presigned POST URL with fields for multipart upload
    """
    # Override folder_id in request with path parameter
    request.folder_id = folder_id
    
    file_service = FileService(db)
    
    # Check user plan for file size limits
    max_size = 100 * 1024 * 1024  # 100MB for free plan
    if current_user.plan in ['starter', 'pro', 'team']:
        max_size = 500 * 1024 * 1024  # 500MB for paid plans
    
    return file_service.generate_upload_url(
        request=request,
        user_id=current_user.id,
        max_file_size=max_size
    )


@router.post(
    "/folders/{folder_id}/files/confirm",
    response_model=FileResponse,
    status_code=status.HTTP_200_OK,
    summary="Confirm file upload completion"
)
async def confirm_file_upload(
    folder_id: UUID,
    request: FileConfirmRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Confirm that file upload to S3 completed successfully
    
    Triggers background vectorization task
    
    - **file_id**: File ID returned from upload-url endpoint
    
    Returns updated file record with processing status
    """
    file_service = FileService(db)
    
    return file_service.confirm_upload(
        file_id=request.file_id,
        user_id=current_user.id
    )


@router.get(
    "/folders/{folder_id}/files",
    response_model=FileListResponse,
    summary="List files in folder"
)
async def list_files(
    folder_id: UUID,
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(50, ge=1, le=100, description="Items per page"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    List all files in a folder with pagination
    
    - **folder_id**: Folder ID
    - **page**: Page number (default: 1)
    - **page_size**: Items per page (default: 50, max: 100)
    
    Returns list of files with metadata and vectorization status
    """
    file_service = FileService(db)
    
    files = file_service.list_files(
        folder_id=folder_id,
        user_id=current_user.id,
        page=page,
        page_size=page_size
    )
    
    # Get total count for pagination
    from app.models.file import File
    total = db.query(File).filter(File.folder_id == folder_id).count()
    
    return FileListResponse(
        files=files,
        total=total,
        page=page,
        page_size=page_size
    )


@router.get(
    "/files/{file_id}",
    response_model=FileResponse,
    summary="Get file details"
)
async def get_file(
    file_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Get detailed information about a file
    
    - **file_id**: File ID
    
    Returns file metadata including vectorization status
    """
    file_service = FileService(db)
    
    return file_service.get_file(
        file_id=file_id,
        user_id=current_user.id
    )


@router.get(
    "/files/{file_id}/download",
    response_model=FileDownloadResponse,
    summary="Get download URL"
)
async def get_download_url(
    file_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Generate presigned download URL for file
    
    - **file_id**: File ID
    
    Returns presigned S3 GET URL (expires in 15 minutes)
    """
    file_service = FileService(db)
    
    return file_service.get_download_url(
        file_id=file_id,
        user_id=current_user.id
    )


@router.delete(
    "/files/{file_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete file"
)
async def delete_file(
    file_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Delete file from S3, Qdrant vectors, and database
    
    - **file_id**: File ID
    
    Returns 204 No Content on success
    """
    file_service = FileService(db)
    
    file_service.delete_file(
        file_id=file_id,
        user_id=current_user.id
    )
    
    return None


@router.get(
    "/files/{file_id}/vector-status",
    response_model=dict,
    summary="Get vectorization status"
)
async def get_vector_status(
    file_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Get current vectorization status for a file
    
    - **file_id**: File ID
    
    Returns status: pending, processing, ready, or error
    """
    file_service = FileService(db)
    
    file_response = file_service.get_file(file_id, current_user.id)
    
    return {
        'file_id': str(file_id),
        'status': file_response.vector_status,
        'error': file_response.vector_error
    }
