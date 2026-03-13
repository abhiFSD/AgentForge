"""
Chat models: ChatSession and ChatMessage.
"""
from sqlalchemy import Column, String, DateTime, ForeignKey, Text, Enum as SQLEnum, Index, BigInteger
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from datetime import datetime
import uuid
import enum

from app.db.base import Base


class ChatSession(Base):
    """
    Chat session model.
    
    Represents a conversation thread.
    Can be general chat (no agent) or agent-specific.
    """
    __tablename__ = "chat_sessions"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, index=True)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    agent_id = Column(UUID(as_uuid=True), ForeignKey("agents.id", ondelete="SET NULL"), nullable=True, index=True)
    title = Column(String, nullable=True)  # Auto-generated or user-set
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    last_message_at = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)
    
    # Relationships
    user = relationship("User", back_populates="chat_sessions")
    agent = relationship("Agent", back_populates="chat_sessions")
    messages = relationship(
        "ChatMessage", 
        back_populates="session", 
        cascade="all, delete-orphan",
        order_by="ChatMessage.created_at",
        lazy="select"
    )
    
    # Composite index for efficient queries
    __table_args__ = (
        Index('ix_chat_sessions_user_last_message', 'user_id', 'last_message_at'),
    )
    
    def __repr__(self):
        return f"<ChatSession {self.title or self.id}>"
    
    @property
    def message_count(self) -> int:
        """Get number of messages in session."""
        return len(self.messages) if self.messages else 0


class MessageRole(str, enum.Enum):
    """Message role in conversation."""
    USER = "user"          # User message
    ASSISTANT = "assistant" # AI response
    TOOL = "tool"          # Tool execution result


class ChatMessage(Base):
    """
    Chat message model.
    
    Represents a single message in a conversation.
    Supports tool calls and RAG source citations.
    """
    __tablename__ = "chat_messages"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, index=True)
    session_id = Column(UUID(as_uuid=True), ForeignKey("chat_sessions.id", ondelete="CASCADE"), nullable=False, index=True)
    role = Column(SQLEnum(MessageRole), nullable=False, index=True)
    content = Column(Text, nullable=False)
    tool_calls = Column(Text, nullable=True)  # JSON array of tool calls
    tool_results = Column(Text, nullable=True)  # JSON array of tool results
    sources = Column(Text, nullable=True)  # JSON array of RAG sources/citations
    tokens_input = Column(BigInteger, nullable=True)  # Token count for input
    tokens_output = Column(BigInteger, nullable=True)  # Token count for output
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)
    
    # Relationships
    session = relationship("ChatSession", back_populates="messages")
    
    # Composite index for efficient queries
    __table_args__ = (
        Index('ix_chat_messages_session_created', 'session_id', 'created_at'),
    )
    
    def __repr__(self):
        preview = self.content[:50] + "..." if len(self.content) > 50 else self.content
        return f"<ChatMessage {self.role.value}: {preview}>"
    
    @property
    def has_tools(self) -> bool:
        """Check if message has tool calls."""
        return bool(self.tool_calls)
    
    @property
    def has_sources(self) -> bool:
        """Check if message has RAG sources."""
        return bool(self.sources)


# Import BigInteger
