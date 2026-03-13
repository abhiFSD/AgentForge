"""
Agent models: Agent, AgentFolder, AgentTool, AgentIntegration.
"""
from sqlalchemy import Column, String, DateTime, ForeignKey, Boolean, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from datetime import datetime
import uuid

from app.db.base import Base


class Agent(Base):
    """
    Agent model.
    
    Custom AI agents with specific knowledge, tools, and integrations.
    Can be user-created or system templates.
    """
    __tablename__ = "agents"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, index=True)
    workspace_id = Column(UUID(as_uuid=True), ForeignKey("workspaces.id", ondelete="CASCADE"), nullable=True, index=True)
    name = Column(String, nullable=False)
    avatar = Column(String, default="🤖")  # Emoji or URL
    system_prompt = Column(Text, nullable=True)
    language = Column(String, default="en", nullable=False)
    is_public = Column(Boolean, default=False, nullable=False, index=True)  # True for templates
    template_id = Column(String, nullable=True, index=True)  # ID if created from template
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    # Relationships
    workspace = relationship("Workspace", back_populates="agents")
    folders = relationship(
        "AgentFolder", 
        back_populates="agent", 
        cascade="all, delete-orphan",
        lazy="select"
    )
    tools = relationship(
        "AgentTool", 
        back_populates="agent", 
        cascade="all, delete-orphan",
        lazy="select"
    )
    integrations = relationship(
        "AgentIntegration", 
        back_populates="agent", 
        cascade="all, delete-orphan",
        lazy="select"
    )
    chat_sessions = relationship(
        "ChatSession", 
        back_populates="agent",
        lazy="select"
    )
    
    def __repr__(self):
        return f"<Agent {self.name}>"
    
    @property
    def is_template(self) -> bool:
        """Check if this is a system template."""
        return self.is_public and self.workspace_id is None


class AgentFolder(Base):
    """
    Junction table for Agent <-> Folder many-to-many relationship.
    Defines which folders an agent has access to.
    """
    __tablename__ = "agent_folders"
    
    agent_id = Column(UUID(as_uuid=True), ForeignKey("agents.id", ondelete="CASCADE"), primary_key=True)
    folder_id = Column(UUID(as_uuid=True), ForeignKey("folders.id", ondelete="CASCADE"), primary_key=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    
    # Relationships
    agent = relationship("Agent", back_populates="folders")
    folder = relationship("Folder", back_populates="agent_folders")
    
    def __repr__(self):
        return f"<AgentFolder agent={self.agent_id} folder={self.folder_id}>"


class AgentTool(Base):
    """
    Tools enabled for an agent.
    Stores tool configuration and enable/disable state.
    """
    __tablename__ = "agent_tools"
    
    agent_id = Column(UUID(as_uuid=True), ForeignKey("agents.id", ondelete="CASCADE"), primary_key=True)
    tool_name = Column(String, primary_key=True)
    enabled = Column(Boolean, default=True, nullable=False)
    config = Column(Text, nullable=True)  # JSON config for tool-specific settings
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    # Relationships
    agent = relationship("Agent", back_populates="tools")
    
    def __repr__(self):
        return f"<AgentTool agent={self.agent_id} tool={self.tool_name}>"


class AgentIntegration(Base):
    """
    Integrations connected to an agent.
    Defines which external services an agent can access.
    """
    __tablename__ = "agent_integrations"
    
    agent_id = Column(UUID(as_uuid=True), ForeignKey("agents.id", ondelete="CASCADE"), primary_key=True)
    integration_id = Column(UUID(as_uuid=True), ForeignKey("integrations.id", ondelete="CASCADE"), primary_key=True)
    permissions = Column(Text, nullable=True)  # JSON permissions (read, write, etc.)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    # Relationships
    agent = relationship("Agent", back_populates="integrations")
    integration = relationship("Integration", back_populates="agents")
    
    def __repr__(self):
        return f"<AgentIntegration agent={self.agent_id} integration={self.integration_id}>"
