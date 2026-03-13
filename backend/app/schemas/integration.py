"""
Integration Pydantic schemas
"""
from pydantic import BaseModel, Field, SecretStr
from typing import Optional, Dict, Any
from datetime import datetime
from uuid import UUID

from app.models.integration import IntegrationType, IntegrationStatus


class IntegrationBase(BaseModel):
    """Base integration schema"""
    name: str = Field(..., min_length=1, max_length=100, description="Integration name")
    type: IntegrationType = Field(..., description="Integration type")


class IntegrationCreate(IntegrationBase):
    """Schema for creating integration"""
    config: Dict[str, Any] = Field(..., description="Integration configuration (encrypted before storage)")


class IntegrationUpdate(BaseModel):
    """Schema for updating integration"""
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    config: Optional[Dict[str, Any]] = None


class IntegrationResponse(IntegrationBase):
    """Schema for integration response"""
    id: UUID
    user_id: UUID
    status: IntegrationStatus
    last_tested_at: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime
    # Note: config not exposed in response for security
    
    class Config:
        from_attributes = True


class IntegrationTestResponse(BaseModel):
    """Schema for integration test result"""
    success: bool = Field(..., description="Test succeeded")
    message: str = Field(..., description="Test result message")
    details: Optional[Dict[str, Any]] = Field(None, description="Additional test details")


# Type-specific config schemas

class GoogleCalendarConfig(BaseModel):
    """Google Calendar OAuth configuration"""
    access_token: SecretStr
    refresh_token: SecretStr
    token_expiry: datetime


class GoogleDriveConfig(BaseModel):
    """Google Drive OAuth configuration"""
    access_token: SecretStr
    refresh_token: SecretStr
    token_expiry: datetime


class DatabaseConfig(BaseModel):
    """Database connection configuration"""
    host: str
    port: int
    database: str
    username: str
    password: SecretStr
    ssl: bool = False


class CustomAPIConfig(BaseModel):
    """Custom REST API configuration"""
    base_url: str
    auth_type: str = Field(..., description="Authentication type: none, bearer, api_key, basic")
    auth_value: Optional[SecretStr] = None
    headers: Optional[Dict[str, str]] = None


class SSHConfig(BaseModel):
    """SSH connection configuration"""
    host: str
    port: int = 22
    username: str
    password: Optional[SecretStr] = None
    private_key: Optional[SecretStr] = None


# Example
EXAMPLE_INTEGRATION = {
    "id": "aa0e8400-e29b-41d4-a716-446655440000",
    "user_id": "550e8400-e29b-41d4-a716-446655440000",
    "name": "My Google Calendar",
    "type": "google_calendar",
    "status": "active",
    "last_tested_at": "2026-02-12T10:00:00Z",
    "created_at": "2026-02-12T10:00:00Z",
    "updated_at": "2026-02-12T10:00:00Z"
}
