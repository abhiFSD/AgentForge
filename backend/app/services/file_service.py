"""File management service"""
import logging
from typing import List, Optional
from uuid import UUID, uuid4
from sqlalchemy.orm import Session
from fastapi import HTTPException, status

from app.models.file import File, VectorStatus
from app.schemas.file import (
    FileCreate, FileUpdate, FileResponse,
    UploadUrlRequest, UploadUrlResponse,
    FileDownloadResponse
)
from app.utils.s3 import s3_client
from app.services.rag_service import RAGService

logger = logging.getLogger(__name__)


class FileService:
    """Service for file operations"""
    
    def __init__(self, db: Session):
        """Initialize file service"""
        self.db = db
        self.s3 = s3_client
    
    def _verify_folder_ownership(self, folder_id: UUID, user_id: UUID) -> bool:
        """Verify user owns the folder"""
        # Import here to avoid circular dependency
        from app.models.folder import Folder
        from app.models.workspace import Workspace
        
        folder = self.db.query(Folder).filter(Folder.id == folder_id).first()
        if not folder:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Folder not found"
            )
        
        workspace = self.db.query(Workspace).filter(
            Workspace.id == folder.workspace_id,
            Workspace.user_id == user_id
        ).first()
        
        if not workspace:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access denied to this folder"
            )
        
        return True
    
    def generate_upload_url(
        self,
        request: UploadUrlRequest,
        user_id: UUID,
        max_file_size: int = 100 * 1024 * 1024  # 100MB default
    ) -> UploadUrlResponse:
        """
        Generate presigned S3 URL for file upload
        
        Args:
            request: Upload request with file details
            user_id: User ID
            max_file_size: Maximum allowed file size (plan-based)
            
        Returns:
            UploadUrlResponse with presigned URL
        """
        # Verify folder ownership
        self._verify_folder_ownership(request.folder_id, user_id)
        
        # Check file size limit
        if request.file_size > max_file_size:
            raise HTTPException(
                status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
                detail=f"File size exceeds limit of {max_file_size} bytes"
            )
        
        # Generate file ID and S3 key
        file_id = uuid4()
        s3_key = self.s3.generate_s3_key(user_id, file_id, request.filename)
        
        # Generate presigned POST
        presigned_data = self.s3.generate_presigned_post(
            s3_key=s3_key,
            file_type=request.file_type,
            max_file_size=request.file_size
        )
        
        # Create pending file record
        file_record = File(
            id=file_id,
            folder_id=request.folder_id,
            name=request.filename,
            s3_key=s3_key,
            file_type=request.file_type,
            size_bytes=request.file_size,
            vector_status=VectorStatus.PENDING
        )
        
        self.db.add(file_record)
        self.db.commit()
        
        logger.info(f"Generated upload URL for file {file_id}: {request.filename}")
        
        return UploadUrlResponse(
            file_id=file_id,
            upload_url=presigned_data['url'],
            upload_fields=presigned_data['fields'],
            s3_key=s3_key
        )
    
    def confirm_upload(
        self,
        file_id: UUID,
        user_id: UUID
    ) -> FileResponse:
        """
        Confirm file upload and trigger vectorization
        
        Args:
            file_id: File ID
            user_id: User ID
            
        Returns:
            FileResponse with updated status
        """
        # Get file record
        file_record = self.db.query(File).filter(File.id == file_id).first()
        
        if not file_record:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="File not found"
            )
        
        # Verify ownership
        self._verify_folder_ownership(file_record.folder_id, user_id)
        
        # Verify file exists in S3
        if not self.s3.check_file_exists(file_record.s3_key):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="File not found in storage"
            )
        
        # Update status to processing
        file_record.vector_status = VectorStatus.PROCESSING
        self.db.commit()
        
        # Trigger vectorization (async)
        self.trigger_vectorization(file_id, user_id)
        
        logger.info(f"Confirmed upload for file {file_id}")
        
        return FileResponse.from_orm(file_record)
    
    def trigger_vectorization(self, file_id: UUID, user_id: UUID):
        """
        Trigger background vectorization task
        
        Args:
            file_id: File ID
            user_id: User ID
        """
        try:
            # Import here to avoid circular dependency
            from app.workers.file_vectorization import vectorize_file_task
            
            # Enqueue task (Celery)
            vectorize_file_task.delay(str(file_id), str(user_id))
            logger.info(f"Enqueued vectorization task for file {file_id}")
            
        except Exception as e:
            logger.error(f"Failed to enqueue vectorization: {e}")
            # Don't fail the upload, just log the error
    
    def list_files(
        self,
        folder_id: UUID,
        user_id: UUID,
        page: int = 1,
        page_size: int = 50
    ) -> List[FileResponse]:
        """
        List files in folder
        
        Args:
            folder_id: Folder ID
            user_id: User ID
            page: Page number (1-indexed)
            page_size: Items per page
            
        Returns:
            List of FileResponse
        """
        # Verify ownership
        self._verify_folder_ownership(folder_id, user_id)
        
        # Query files
        offset = (page - 1) * page_size
        files = self.db.query(File).filter(
            File.folder_id == folder_id
        ).order_by(
            File.created_at.desc()
        ).offset(offset).limit(page_size).all()
        
        return [FileResponse.from_orm(f) for f in files]
    
    def get_file(self, file_id: UUID, user_id: UUID) -> FileResponse:
        """
        Get file details
        
        Args:
            file_id: File ID
            user_id: User ID
            
        Returns:
            FileResponse
        """
        file_record = self.db.query(File).filter(File.id == file_id).first()
        
        if not file_record:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="File not found"
            )
        
        # Verify ownership
        self._verify_folder_ownership(file_record.folder_id, user_id)
        
        return FileResponse.from_orm(file_record)
    
    def get_download_url(
        self,
        file_id: UUID,
        user_id: UUID
    ) -> FileDownloadResponse:
        """
        Generate download URL for file
        
        Args:
            file_id: File ID
            user_id: User ID
            
        Returns:
            FileDownloadResponse with presigned URL
        """
        file_record = self.db.query(File).filter(File.id == file_id).first()
        
        if not file_record:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="File not found"
            )
        
        # Verify ownership
        self._verify_folder_ownership(file_record.folder_id, user_id)
        
        # Generate presigned URL
        download_url = self.s3.generate_presigned_get(
            s3_key=file_record.s3_key,
            filename=file_record.name
        )
        
        logger.info(f"Generated download URL for file {file_id}")
        
        return FileDownloadResponse(download_url=download_url)
    
    def delete_file(self, file_id: UUID, user_id: UUID) -> None:
        """
        Delete file from S3, Qdrant, and database
        
        Args:
            file_id: File ID
            user_id: User ID
        """
        file_record = self.db.query(File).filter(File.id == file_id).first()
        
        if not file_record:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="File not found"
            )
        
        # Verify ownership
        self._verify_folder_ownership(file_record.folder_id, user_id)
        
        # Delete from S3
        self.s3.delete_file(file_record.s3_key)
        
        # Delete vectors from Qdrant
        try:
            rag_service = RAGService(self.db)
            rag_service.delete_file_vectors(file_id, user_id)
        except Exception as e:
            logger.error(f"Failed to delete vectors: {e}")
        
        # Delete from database
        self.db.delete(file_record)
        self.db.commit()
        
        logger.info(f"Deleted file {file_id}")
