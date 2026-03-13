"""Workspace business logic service."""

from typing import List, Optional
from uuid import UUID

from sqlalchemy.orm import Session
from fastapi import HTTPException, status

from app.models.workspace import Workspace
from app.models.folder import Folder
from app.models.file import File
from app.schemas.workspace import WorkspaceCreate, WorkspaceUpdate


class WorkspaceService:
    """Service for workspace-related operations."""
    
    def __init__(self, db: Session):
        """
        Initialize workspace service.
        
        Args:
            db: Database session
        """
        self.db = db
    
    def list_workspaces(self, user_id: UUID) -> List[Workspace]:
        """
        Get all workspaces for a user.
        
        Args:
            user_id: ID of user
        
        Returns:
            List of workspaces owned by user
        """
        return self.db.query(Workspace).filter(
            Workspace.user_id == user_id
        ).order_by(Workspace.created_at.desc()).all()
    
    def get_workspace(self, workspace_id: UUID, user_id: UUID) -> Workspace:
        """
        Get workspace by ID and verify ownership.
        
        Args:
            workspace_id: ID of workspace
            user_id: ID of user
        
        Returns:
            Workspace object
        
        Raises:
            HTTPException: If workspace not found or access denied
        """
        workspace = self.db.query(Workspace).filter(
            Workspace.id == workspace_id
        ).first()
        
        if not workspace:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Workspace not found"
            )
        
        if workspace.user_id != user_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You don't have access to this workspace"
            )
        
        return workspace
    
    def create_workspace(self, user_id: UUID, data: WorkspaceCreate) -> Workspace:
        """
        Create a new workspace.
        
        Args:
            user_id: ID of user creating the workspace
            data: Workspace creation data
        
        Returns:
            Created workspace
        """
        workspace = Workspace(
            user_id=user_id,
            name=data.name
        )
        
        self.db.add(workspace)
        self.db.commit()
        self.db.refresh(workspace)
        
        return workspace
    
    def update_workspace(
        self,
        workspace_id: UUID,
        user_id: UUID,
        data: WorkspaceUpdate
    ) -> Workspace:
        """
        Update workspace details.
        
        Args:
            workspace_id: ID of workspace to update
            user_id: ID of user (for authorization)
            data: Updated workspace data
        
        Returns:
            Updated workspace
        
        Raises:
            HTTPException: If workspace not found or access denied
        """
        workspace = self.get_workspace(workspace_id, user_id)
        
        # Update only provided fields
        if data.name is not None:
            workspace.name = data.name
        
        self.db.commit()
        self.db.refresh(workspace)
        
        return workspace
    
    def delete_workspace(self, workspace_id: UUID, user_id: UUID) -> None:
        """
        Delete workspace and all its contents.
        
        This will cascade delete all folders, files, and agents in the workspace.
        Files in S3 and vectors in Qdrant should be deleted separately
        (typically via background jobs).
        
        Args:
            workspace_id: ID of workspace to delete
            user_id: ID of user (for authorization)
        
        Raises:
            HTTPException: If workspace not found or access denied
        """
        workspace = self.get_workspace(workspace_id, user_id)
        
        # Get all files in workspace for S3/Qdrant cleanup
        # This would be done via background jobs in production
        folders = self.db.query(Folder).filter(
            Folder.workspace_id == workspace_id
        ).all()
        
        folder_ids = [f.id for f in folders]
        files = self.db.query(File).filter(
            File.folder_id.in_(folder_ids)
        ).all() if folder_ids else []
        
        # TODO: Queue background jobs to:
        # 1. Delete S3 files
        # 2. Delete Qdrant vectors
        # This should be done via Celery/SQS in production
        
        # For now, just log the files that need cleanup
        if files:
            file_s3_keys = [f.s3_key for f in files]
            print(f"TODO: Delete S3 files: {file_s3_keys}")
            print(f"TODO: Delete Qdrant vectors for workspace: {workspace_id}")
        
        # Delete workspace (cascade will handle folders, files, agents)
        self.db.delete(workspace)
        self.db.commit()
    
    def get_workspace_stats(self, workspace_id: UUID, user_id: UUID) -> dict:
        """
        Get statistics for a workspace.
        
        Args:
            workspace_id: ID of workspace
            user_id: ID of user (for authorization)
        
        Returns:
            Dictionary with workspace statistics
        
        Raises:
            HTTPException: If workspace not found or access denied
        """
        workspace = self.get_workspace(workspace_id, user_id)
        
        # Count folders
        folder_count = self.db.query(Folder).filter(
            Folder.workspace_id == workspace_id
        ).count()
        
        # Count files
        folder_ids = [f.id for f in self.db.query(Folder.id).filter(
            Folder.workspace_id == workspace_id
        ).all()]
        
        file_count = 0
        total_size = 0
        
        if folder_ids:
            files = self.db.query(File).filter(
                File.folder_id.in_(folder_ids)
            ).all()
            file_count = len(files)
            total_size = sum(f.size_bytes or 0 for f in files)
        
        return {
            "workspace_id": workspace_id,
            "folder_count": folder_count,
            "file_count": file_count,
            "total_size_bytes": total_size,
            "total_size_mb": round(total_size / (1024 * 1024), 2)
        }
