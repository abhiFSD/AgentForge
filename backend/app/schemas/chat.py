"""
Chat schemas for AgentForge

Defines Pydantic models for chat sessions, messages, and streaming chunks.
"""

from pydantic import BaseModel, Field, ConfigDict
from typing import Optional, List, Dict, Any, Literal
from datetime import datetime
from uuid import UUID


class ChatMessageCreate(BaseModel):
    """Request body for creating a new chat message"""
    content: str = Field(..., min_length=1, max_length=50000, description="Message content")


class ToolCall(BaseModel):
    """Tool call information"""
    id: str
    name: str
    input: Dict[str, Any]


class Source(BaseModel):
    """RAG source citation"""
    file_id: UUID
    file_name: str
    chunk_index: int
    page_number: Optional[int] = None
    relevance_score: float
    content: str


class ChatMessageResponse(BaseModel):
    """Response model for a chat message"""
    id: UUID
    session_id: UUID
    role: str  # "user", "assistant", or "tool"
    content: str
    tool_calls: Optional[List[ToolCall]] = None
    sources: Optional[List[Source]] = None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
    
    @classmethod
    def from_orm_with_role(cls, obj):
        """Convert from ORM with proper role handling"""
        data = {
            "id": obj.id,
            "session_id": obj.session_id,
            "role": obj.role.value if hasattr(obj.role, 'value') else str(obj.role),
            "content": obj.content,
            "tool_calls": obj.tool_calls,
            "sources": obj.sources,
            "created_at": obj.created_at
        }
        return cls(**data)


class ChatSessionCreate(BaseModel):
    """Request body for creating a new chat session"""
    agent_id: Optional[UUID] = None
    title: Optional[str] = Field(None, max_length=200)


class ChatSessionResponse(BaseModel):
    """Response model for a chat session"""
    id: UUID
    user_id: UUID
    agent_id: Optional[UUID] = None
    title: Optional[str] = None
    created_at: datetime
    last_message_at: datetime
    messages: Optional[List[ChatMessageResponse]] = None
    
    model_config = ConfigDict(from_attributes=True)


class ChatStreamChunk(BaseModel):
    """
    Server-Sent Event chunk for streaming responses
    
    Types:
    - content: Text content from LLM
    - tool_call: Tool invocation
    - tool_result: Result from tool execution
    - source: RAG source citation
    - error: Error message
    - done: Stream completed
    """
    type: Literal["content", "tool_call", "tool_result", "source", "error", "done", "thinking"]
    data: Any = None


class GeneralChatRequest(BaseModel):
    """Request for general chat without session"""
    message: str = Field(..., min_length=1, max_length=50000)
    language: Optional[str] = Field("en", description="Response language: en, hi")


# Example instances for documentation
EXAMPLE_MESSAGE_CREATE = {
    "content": "Summarize the uploaded invoice PDFs"
}

EXAMPLE_MESSAGE_RESPONSE = {
    "id": "cc0e8400-e29b-41d4-a716-446655440000",
    "session_id": "bb0e8400-e29b-41d4-a716-446655440000",
    "role": "assistant",
    "content": "I found 3 invoices totaling ₹45,678. Here's a summary...",
    "tool_calls": [
        {
            "id": "call_1",
            "name": "pdf_extract",
            "input": {"file_id": "880e8400-e29b-41d4-a716-446655440000"}
        }
    ],
    "sources": [
        {
            "file_id": "880e8400-e29b-41d4-a716-446655440000",
            "file_name": "invoice_march.pdf",
            "chunk_index": 0,
            "page_number": 1,
            "relevance_score": 0.95,
            "content": "Invoice #1234..."
        }
    ],
    "created_at": "2026-02-12T10:05:00Z"
}

EXAMPLE_SESSION_CREATE = {
    "agent_id": "990e8400-e29b-41d4-a716-446655440000",
    "title": "Invoice Analysis"
}

EXAMPLE_SESSION_RESPONSE = {
    "id": "bb0e8400-e29b-41d4-a716-446655440000",
    "user_id": "550e8400-e29b-41d4-a716-446655440000",
    "agent_id": "990e8400-e29b-41d4-a716-446655440000",
    "title": "Invoice Analysis",
    "created_at": "2026-02-12T10:00:00Z",
    "last_message_at": "2026-02-12T10:05:00Z",
    "messages": []
}

EXAMPLE_STREAM_CHUNKS = [
    {"type": "source", "data": {"file_name": "invoice.pdf", "relevance_score": 0.95}},
    {"type": "content", "data": "Based on the invoice, "},
    {"type": "content", "data": "the total is ₹45,678."},
    {"type": "tool_call", "data": {"name": "calculate", "input": {"expression": "1234+5678"}}},
    {"type": "tool_result", "data": {"result": 6912}},
    {"type": "done", "data": {"message_id": "cc0e8400-e29b-41d4-a716-446655440000"}}
]
