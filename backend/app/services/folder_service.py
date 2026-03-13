"""Folder business logic service."""

from typing import List, Optional, Dict, Any
from uuid import UUID

from sqlalchemy.orm import Session
from sqlalchemy import func
from fastapi import HTTPException, status

from app.models.folder import Folder
from app.models.file import File
from app.models.workspace import Workspace
from app.schemas.folder import FolderCreate, FolderUpdate


class FolderService:
    """Service for folder-related operations."""
    
    def __init__(self, db: Session):
        """
        Initialize folder service.
        
        Args:
            db: Database session
        """
        self.db = db
    
    def list_folders(
        self,
        workspace_id: UUID,
        parent_id: Optional[UUID] = None
    ) -> List[Folder]:
        """
        List folders in a workspace.
        
        Args:
            workspace_id: ID of workspace
            parent_id: Optional parent folder ID to filter by
        
        Returns:
            List of folders
        """
        query = self.db.query(Folder).filter(
            Folder.workspace_id == workspace_id
        )
        
        if parent_id is not None:
            query = query.filter(Folder.parent_id == parent_id)
        
        return query.order_by(Folder.name).all()
    
    def get_folder(self, folder_id: UUID, user_id: UUID) -> Folder:
        """
        Get folder by ID and verify access.
        
        Args:
            folder_id: ID of folder
            user_id: ID of user (for authorization)
        
        Returns:
            Folder object
        
        Raises:
            HTTPException: If folder not found or access denied
        """
        folder = self.db.query(Folder).filter(Folder.id == folder_id).first()
        
        if not folder:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Folder not found"
            )
        
        # Verify user owns the workspace
        workspace = self.db.query(Workspace).filter(
            Workspace.id == folder.workspace_id
        ).first()
        
        if not workspace or workspace.user_id != user_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You don't have access to this folder"
            )
        
        return folder
    
    def create_folder(
        self,
        workspace_id: UUID,
        data: FolderCreate,
        user_id: UUID
    ) -> Folder:
        """
        Create a new folder.
        
        Args:
            workspace_id: ID of workspace
            data: Folder creation data
            user_id: ID of user (for authorization)
        
        Returns:
            Created folder
        
        Raises:
            HTTPException: If parent folder is invalid or doesn't exist
        """
        # Verify workspace ownership
        workspace = self.db.query(Workspace).filter(
            Workspace.id == workspace_id
        ).first()
        
        if not workspace or workspace.user_id != user_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You don't have access to this workspace"
            )
        
        # Verify parent folder exists and belongs to same workspace
        if data.parent_id:
            parent = self.db.query(Folder).filter(
                Folder.id == data.parent_id
            ).first()
            
            if not parent:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Parent folder not found"
                )
            
            if parent.workspace_id != workspace_id:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Parent folder must be in the same workspace"
                )
        
        folder = Folder(
            workspace_id=workspace_id,
            name=data.name,
            parent_id=data.parent_id
        )
        
        self.db.add(folder)
        self.db.commit()
        self.db.refresh(folder)
        
        return folder
    
    def update_folder(
        self,
        folder_id: UUID,
        data: FolderUpdate,
        user_id: UUID
    ) -> Folder:
        """
        Update folder details.
        
        Args:
            folder_id: ID of folder to update
            data: Updated folder data
            user_id: ID of user (for authorization)
        
        Returns:
            Updated folder
        
        Raises:
            HTTPException: If folder not found, circular reference, or access denied
        """
        folder = self.get_folder(folder_id, user_id)
        
        # Update name if provided
        if data.name is not None:
            folder.name = data.name
        
        # Update parent if provided
        if data.parent_id is not None:
            # Prevent moving folder into itself or its descendants
            if data.parent_id == folder_id:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Cannot move folder into itself"
                )
            
            # Check if new parent is a descendant
            if self._is_descendant(folder_id, data.parent_id):
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Cannot move folder into its own descendant"
                )
            
            # Verify new parent exists and belongs to same workspace
            if data.parent_id:
                new_parent = self.db.query(Folder).filter(
                    Folder.id == data.parent_id
                ).first()
                
                if not new_parent:
                    raise HTTPException(
                        status_code=status.HTTP_404_NOT_FOUND,
                        detail="New parent folder not found"
                    )
                
                if new_parent.workspace_id != folder.workspace_id:
                    raise HTTPException(
                        status_code=status.HTTP_400_BAD_REQUEST,
                        detail="Cannot move folder to different workspace"
                    )
            
            folder.parent_id = data.parent_id
        
        self.db.commit()
        self.db.refresh(folder)
        
        return folder
    
    def delete_folder(self, folder_id: UUID, user_id: UUID) -> None:
        """
        Delete folder and all its contents.
        
        This will cascade delete all subfolders and files.
        Files in S3 and vectors in Qdrant should be deleted via background jobs.
        
        Args:
            folder_id: ID of folder to delete
            user_id: ID of user (for authorization)
        
        Raises:
            HTTPException: If folder not found or access denied
        """
        folder = self.get_folder(folder_id, user_id)
        
        # Get all descendant folders (for cleanup)
        descendant_ids = self._get_all_descendants(folder_id)
        all_folder_ids = [folder_id] + descendant_ids
        
        # Get all files in these folders for S3/Qdrant cleanup
        files = self.db.query(File).filter(
            File.folder_id.in_(all_folder_ids)
        ).all()
        
        # TODO: Queue background jobs to:
        # 1. Delete S3 files
        # 2. Delete Qdrant vectors
        if files:
            file_s3_keys = [f.s3_key for f in files]
            print(f"TODO: Delete S3 files: {file_s3_keys}")
            print(f"TODO: Delete Qdrant vectors for folders: {all_folder_ids}")
        
        # Delete folder (cascade will handle subfolders and files)
        self.db.delete(folder)
        self.db.commit()
    
    def get_folder_tree(self, folder_id: UUID) -> Dict[str, Any]:
        """
        Get folder tree structure.
        
        Returns folder and all descendants in a nested tree structure.
        
        Args:
            folder_id: ID of root folder
        
        Returns:
            Dictionary with folder data and nested children
        """
        folder = self.db.query(Folder).filter(Folder.id == folder_id).first()
        
        if not folder:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Folder not found"
            )
        
        def build_tree(f: Folder) -> Dict[str, Any]:
            """Recursively build tree structure."""
            children = self.db.query(Folder).filter(
                Folder.parent_id == f.id
            ).order_by(Folder.name).all()
            
            return {
                "id": str(f.id),
                "name": f.name,
                "parent_id": str(f.parent_id) if f.parent_id else None,
                "workspace_id": str(f.workspace_id),
                "created_at": f.created_at.isoformat(),
                "updated_at": f.updated_at.isoformat(),
                "children": [build_tree(child) for child in children]
            }
        
        return build_tree(folder)
    
    def get_folder_stats(self, folder_id: UUID) -> Dict[str, Any]:
        """
        Get folder statistics.
        
        Args:
            folder_id: ID of folder
        
        Returns:
            Dictionary with folder statistics
        """
        # Count direct files
        file_count = self.db.query(func.count(File.id)).filter(
            File.folder_id == folder_id
        ).scalar()
        
        # Count direct subfolders
        subfolder_count = self.db.query(func.count(Folder.id)).filter(
            Folder.parent_id == folder_id
        ).scalar()
        
        # Calculate total size
        total_size = self.db.query(
            func.coalesce(func.sum(File.size_bytes), 0)
        ).filter(
            File.folder_id == folder_id
        ).scalar()
        
        return {
            "folder_id": str(folder_id),
            "file_count": file_count,
            "subfolder_count": subfolder_count,
            "total_size_bytes": total_size,
            "total_size_mb": round(total_size / (1024 * 1024), 2)
        }
    
    def _is_descendant(self, folder_id: UUID, potential_descendant_id: UUID) -> bool:
        """
        Check if potential_descendant_id is a descendant of folder_id.
        
        Args:
            folder_id: ID of ancestor folder
            potential_descendant_id: ID of potential descendant
        
        Returns:
            True if potential_descendant is a descendant of folder
        """
        descendants = self._get_all_descendants(folder_id)
        return potential_descendant_id in descendants
    
    def _get_all_descendants(self, folder_id: UUID) -> List[UUID]:
        """
        Get all descendant folder IDs recursively.
        
        Args:
            folder_id: ID of root folder
        
        Returns:
            List of all descendant folder IDs
        """
        descendants = []
        
        # Get direct children
        children = self.db.query(Folder).filter(
            Folder.parent_id == folder_id
        ).all()
        
        for child in children:
            descendants.append(child.id)
            # Recursively get descendants of this child
            descendants.extend(self._get_all_descendants(child.id))
        
        return descendants
