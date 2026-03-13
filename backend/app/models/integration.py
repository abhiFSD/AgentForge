"""
Integration model.
User's connected external services (OAuth, databases, APIs, etc.).
"""
from sqlalchemy import Column, String, DateTime, ForeignKey, Enum as SQLEnum, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from datetime import datetime
import uuid
import enum

from app.db.base import Base


class IntegrationType(str, enum.Enum):
    """Types of integrations."""
    GOOGLE_CALENDAR = "google_calendar"
    GOOGLE_DRIVE = "google_drive"
    POSTGRESQL = "postgresql"
    MYSQL = "mysql"
    CUSTOM_API = "custom_api"
    SSH = "ssh"
    NOTION = "notion"
    GOOGLE_SHEETS = "google_sheets"
    SLACK = "slack"
    WHATSAPP = "whatsapp"


class IntegrationStatus(str, enum.Enum):
    """Integration connection status."""
    ACTIVE = "active"      # Working properly
    ERROR = "error"        # Connection failed
    REVOKED = "revoked"    # User revoked access


class Integration(Base):
    """
    Integration model.
    
    Stores user's connected external services.
    Credentials are encrypted before storage.
    """
    __tablename__ = "integrations"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, index=True)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    type = Column(SQLEnum(IntegrationType), nullable=False, index=True)
    name = Column(String, nullable=False)  # User-friendly name
    config = Column(Text, nullable=False)  # Encrypted JSON with connection details
    status = Column(SQLEnum(IntegrationStatus), default=IntegrationStatus.ACTIVE, nullable=False, index=True)
    last_tested_at = Column(DateTime, nullable=True)  # Last successful connection test
    last_error = Column(Text, nullable=True)  # Last error message
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    # Relationships
    user = relationship("User", back_populates="integrations")
    agents = relationship(
        "AgentIntegration", 
        back_populates="integration", 
        cascade="all, delete-orphan",
        lazy="select"
    )
    
    def __repr__(self):
        return f"<Integration {self.name} ({self.type.value})>"
    
    @property
    def is_oauth(self) -> bool:
        """Check if this integration uses OAuth."""
        oauth_types = [
            IntegrationType.GOOGLE_CALENDAR,
            IntegrationType.GOOGLE_DRIVE,
            IntegrationType.NOTION,
            IntegrationType.GOOGLE_SHEETS,
            IntegrationType.SLACK,
        ]
        return self.type in oauth_types
    
    @property
    def is_database(self) -> bool:
        """Check if this integration is a database."""
        db_types = [IntegrationType.POSTGRESQL, IntegrationType.MYSQL]
        return self.type in db_types
