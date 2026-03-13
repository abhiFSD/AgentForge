"""
Models package.
Import all models here to ensure proper relationship resolution.
"""
# Import base first
from app.db.base import Base

# Import models in dependency order
from app.models.user import User, PlanType
from app.models.workspace import Workspace
from app.models.folder import Folder
from app.models.file import File, VectorStatus
from app.models.agent import Agent, AgentFolder, AgentTool, AgentIntegration
from app.models.integration import Integration, IntegrationType, IntegrationStatus
from app.models.chat import ChatSession, ChatMessage, MessageRole
from app.models.usage import Usage

__all__ = [
    "Base",
    "User",
    "PlanType",
    "Workspace",
    "Folder",
    "File",
    "VectorStatus",
    "Agent",
    "AgentFolder",
    "AgentTool",
    "AgentIntegration",
    "Integration",
    "IntegrationType",
    "IntegrationStatus",
    "ChatSession",
    "ChatMessage",
    "MessageRole",
    "Usage",
]
