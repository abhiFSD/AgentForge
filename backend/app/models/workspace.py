"""
Workspace model.
A workspace is a user's organizational container for folders and agents.
"""
from sqlalchemy import Column, String, DateTime, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from datetime import datetime
import uuid

from app.db.base import Base


class Workspace(Base):
    """
    Workspace model.
    
    Users can have multiple workspaces for organizing content.
    Each workspace contains folders, files, and agents.
    """
    __tablename__ = "workspaces"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, index=True)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    name = Column(String, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    # Relationships
    user = relationship("User", back_populates="workspaces")
    folders = relationship(
        "Folder", 
        back_populates="workspace", 
        cascade="all, delete-orphan",
        lazy="select"
    )
    agents = relationship(
        "Agent", 
        back_populates="workspace", 
        cascade="all, delete-orphan",
        lazy="select"
    )
    
    def __repr__(self):
        return f"<Workspace {self.name}>"
