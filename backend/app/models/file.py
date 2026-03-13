"""File model"""
from sqlalchemy import Column, String, DateTime, ForeignKey, BigInteger, Enum
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from datetime import datetime
import uuid
import enum

from app.db.base import Base


class VectorStatus(str, enum.Enum):
    """File vectorization status"""
    PENDING = "pending"
    PROCESSING = "processing"
    READY = "ready"
    ERROR = "error"


class File(Base):
    """File model for uploaded documents"""
    __tablename__ = "files"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    folder_id = Column(UUID(as_uuid=True), ForeignKey("folders.id"), nullable=False)
    name = Column(String, nullable=False)
    s3_key = Column(String, nullable=False)  # S3 object key
    file_type = Column(String)  # pdf, csv, txt, etc.
    size_bytes = Column(BigInteger)
    vector_status = Column(Enum(VectorStatus), default=VectorStatus.PENDING)
    vector_error = Column(String, nullable=True)  # Error message if failed
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    folder = relationship("Folder", back_populates="files")
    
    def __repr__(self):
        return f"<File {self.name}>"
