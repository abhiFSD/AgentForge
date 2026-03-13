"""
Usage tracking model.
Records daily usage metrics per user for billing and limits.
"""
from sqlalchemy import Column, DateTime, ForeignKey, BigInteger, Integer, Date, UniqueConstraint, Index
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from datetime import date, datetime
import uuid

from app.db.base import Base


class Usage(Base):
    """
    Usage model.
    
    Tracks daily usage metrics per user:
    - Token consumption
    - Files uploaded
    - Messages sent
    
    Used for plan limits and billing.
    """
    __tablename__ = "usage"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, index=True)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    date = Column(Date, nullable=False, default=date.today, index=True)
    
    # Token usage
    input_tokens = Column(BigInteger, default=0, nullable=False)
    output_tokens = Column(BigInteger, default=0, nullable=False)
    
    # File uploads
    files_uploaded = Column(Integer, default=0, nullable=False)
    storage_bytes = Column(BigInteger, default=0, nullable=False)
    
    # Message counts
    messages_sent = Column(Integer, default=0, nullable=False)
    
    # Tool executions
    tool_executions = Column(Integer, default=0, nullable=False)
    
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    # Relationships
    user = relationship("User", back_populates="usage_records")
    
    # Constraints and indexes
    __table_args__ = (
        UniqueConstraint('user_id', 'date', name='uq_usage_user_date'),
        Index('ix_usage_user_date', 'user_id', 'date'),
    )
    
    def __repr__(self):
        return f"<Usage user={self.user_id} date={self.date}>"
    
    @property
    def total_tokens(self) -> int:
        """Get total tokens (input + output)."""
        return self.input_tokens + self.output_tokens
    
    @property
    def storage_mb(self) -> float:
        """Get storage in megabytes."""
        return round(self.storage_bytes / (1024 * 1024), 2)


# Import datetime
from datetime import datetime
