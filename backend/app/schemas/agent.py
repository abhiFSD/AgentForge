"""
Agent Schemas
Pydantic models for agent creation, updates, and responses.
"""

from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime
from uuid import UUID


class ToolConfig(BaseModel):
    """Tool configuration for an agent"""
    tool_name: str
    enabled: bool = True
    config: Optional[Dict[str, Any]] = None


class ToolDefinition(BaseModel):
    """Tool definition with parameters"""
    name: str
    description: str
    parameters: Dict[str, Any]
    category: str  # "core", "integration", "custom"
    requires_integration: Optional[str] = None  # Integration type required


class AgentIntegrationConfig(BaseModel):
    """Integration configuration for an agent"""
    integration_id: UUID
    permissions: Dict[str, Any] = Field(default_factory=dict)


class AgentBase(BaseModel):
    """Base agent fields"""
    name: str = Field(..., min_length=1, max_length=100)
    avatar: Optional[str] = "🤖"
    system_prompt: Optional[str] = None
    language: str = "en"
    is_public: bool = False


class AgentCreate(AgentBase):
    """Create agent request"""
    workspace_id: UUID
    folder_ids: List[UUID] = Field(default_factory=list)
    tools: List[ToolConfig] = Field(default_factory=list)
    integration_ids: List[UUID] = Field(default_factory=list)
    template_id: Optional[str] = None  # If creating from template


class AgentUpdate(BaseModel):
    """Update agent request"""
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    avatar: Optional[str] = None
    system_prompt: Optional[str] = None
    language: Optional[str] = None
    is_public: Optional[bool] = None
    folder_ids: Optional[List[UUID]] = None
    tools: Optional[List[ToolConfig]] = None
    integration_ids: Optional[List[UUID]] = None


class AgentResponse(AgentBase):
    """Agent response"""
    id: UUID
    workspace_id: UUID
    template_id: Optional[str] = None
    created_at: datetime
    updated_at: datetime
    folder_ids: List[UUID] = Field(default_factory=list)
    tools: List[ToolConfig] = Field(default_factory=list)
    integration_ids: List[UUID] = Field(default_factory=list)
    
    class Config:
        from_attributes = True


class AgentTemplateResponse(BaseModel):
    """Pre-built agent template"""
    template_id: str
    name: str
    description: str
    avatar: str
    category: str
    default_system_prompt: str
    default_tools: List[str]
    default_language: str = "en"
    use_cases: List[str] = Field(default_factory=list)


# Example responses for documentation
EXAMPLE_AGENT = {
    "id": "990e8400-e29b-41d4-a716-446655440000",
    "workspace_id": "660e8400-e29b-41d4-a716-446655440000",
    "name": "Finance Assistant",
    "avatar": "💰",
    "system_prompt": "You are a helpful finance assistant. Analyze invoices and expenses.",
    "language": "en",
    "is_public": False,
    "template_id": "pdf_analyzer",
    "folder_ids": ["770e8400-e29b-41d4-a716-446655440000"],
    "tools": [
        {"tool_name": "pdf_extract", "enabled": True},
        {"tool_name": "csv_parse", "enabled": True}
    ],
    "integration_ids": [],
    "created_at": "2026-02-12T10:00:00Z",
    "updated_at": "2026-02-12T10:00:00Z"
}

EXAMPLE_TEMPLATE = {
    "template_id": "pdf_analyzer",
    "name": "PDF Analyzer",
    "description": "Extract, analyze, and answer questions about PDF documents.",
    "avatar": "📄",
    "category": "productivity",
    "default_system_prompt": "You are PDF Analyzer, an expert document analysis assistant...",
    "default_tools": ["pdf_extract", "summarize", "search_workspace"],
    "default_language": "en",
    "use_cases": [
        "Summarize reports",
        "Extract data from invoices",
        "Answer questions about documents"
    ]
}
