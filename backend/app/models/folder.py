"""
Folder model.
Hierarchical folder structure for organizing files.
"""
from sqlalchemy import Column, String, DateTime, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from datetime import datetime
import uuid

from app.db.base import Base


class Folder(Base):
    """
    Folder model.
    
    Supports hierarchical structure (folders can have parent folders).
    Contains files and is accessible by agents.
    """
    __tablename__ = "folders"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, index=True)
    workspace_id = Column(UUID(as_uuid=True), ForeignKey("workspaces.id", ondelete="CASCADE"), nullable=False, index=True)
    name = Column(String, nullable=False)
    parent_id = Column(UUID(as_uuid=True), ForeignKey("folders.id", ondelete="CASCADE"), nullable=True, index=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    # Relationships
    workspace = relationship("Workspace", back_populates="folders")
    parent = relationship("Folder", remote_side=[id], backref="children", lazy="select")
    files = relationship(
        "File", 
        back_populates="folder", 
        cascade="all, delete-orphan",
        lazy="select"
    )
    agent_folders = relationship(
        "AgentFolder", 
        back_populates="folder", 
        cascade="all, delete-orphan",
        lazy="select"
    )
    
    def __repr__(self):
        return f"<Folder {self.name}>"
    
    @property
    def full_path(self) -> str:
        """Get full path of folder (e.g., 'Root/Subfolder/Current')."""
        if self.parent_id:
            return f"{self.parent.full_path}/{self.name}"
        return self.name
