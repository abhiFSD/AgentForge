"""
User model.
Stores user metadata and authentication data.
"""
from sqlalchemy import Column, String, DateTime, Boolean, Enum as SQLEnum
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from datetime import datetime
import uuid
import enum

from app.db.base import Base


class PlanType(str, enum.Enum):
    """User subscription plan types."""
    FREE = "free"
    STARTER = "starter"
    PRO = "pro"
    TEAM = "team"


class User(Base):
    """
    User model.
    
    Supports multiple authentication methods:
    - Email/password (password_hash field)
    - Google OAuth (google_id field)
    """
    __tablename__ = "users"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, index=True)
    email = Column(String, unique=True, nullable=False, index=True)
    name = Column(String, nullable=True)
    password_hash = Column(String, nullable=True)  # For email/password auth
    google_id = Column(String, unique=True, nullable=True, index=True)  # For Google OAuth
    cognito_sub = Column(String, unique=True, nullable=True, index=True)  # For AWS Cognito
    email_verified = Column(Boolean, default=False, nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)
    plan = Column(SQLEnum(PlanType), default=PlanType.FREE, nullable=False, index=True)
    language = Column(String, default="en", nullable=False)  # en, hi, etc.
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    # Relationships
    workspaces = relationship(
        "Workspace", 
        back_populates="user", 
        cascade="all, delete-orphan",
        lazy="select"
    )
    integrations = relationship(
        "Integration", 
        back_populates="user", 
        cascade="all, delete-orphan",
        lazy="select"
    )
    chat_sessions = relationship(
        "ChatSession", 
        back_populates="user", 
        cascade="all, delete-orphan",
        lazy="select"
    )
    usage_records = relationship(
        "Usage", 
        back_populates="user", 
        cascade="all, delete-orphan",
        lazy="select"
    )
    
    def __repr__(self):
        return f"<User {self.email}>"
    
    @property
    def display_name(self) -> str:
        """Get display name (name or email)."""
        return self.name or self.email.split("@")[0]
