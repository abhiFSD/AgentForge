"""
Application Configuration

Loads and validates configuration from environment variables.
"""

import os
from typing import List
from pydantic_settings import BaseSettings
from pydantic import Field, field_validator


class Settings(BaseSettings):
    """Application settings loaded from environment variables"""
    
    # ==========================================
    # Application
    # ==========================================
    
    APP_NAME: str = "AgentForge"
    VERSION: str = "1.0.0"
    ENVIRONMENT: str = Field(default="development", env="ENVIRONMENT")
    DEBUG: bool = Field(default=False, env="DEBUG")
    
    # ==========================================
    # API
    # ==========================================
    
    API_BASE_URL: str = Field(default="http://localhost:8000", env="API_BASE_URL")
    FRONTEND_URL: str = Field(default="http://localhost:3000", env="FRONTEND_URL")
    
    # CORS Origins (comma-separated string)
    CORS_ORIGINS: str = Field(
        default="http://localhost:3000",
        env="CORS_ORIGINS"
    )
    
    @property
    def cors_origins_list(self) -> List[str]:
        """Return CORS origins as a list"""
        return [origin.strip() for origin in self.CORS_ORIGINS.split(",")]
    
    # ==========================================
    # Database
    # ==========================================
    
    DATABASE_URL: str = Field(..., env="DATABASE_URL")
    DB_POOL_SIZE: int = Field(default=20, env="DB_POOL_SIZE")
    DB_MAX_OVERFLOW: int = Field(default=10, env="DB_MAX_OVERFLOW")
    DB_POOL_TIMEOUT: int = Field(default=30, env="DB_POOL_TIMEOUT")
    
    # ==========================================
    # Qdrant (Vector Database)
    # ==========================================
    
    QDRANT_URL: str = Field(..., env="QDRANT_URL")
    QDRANT_API_KEY: str = Field(default="", env="QDRANT_API_KEY")
    QDRANT_COLLECTION: str = Field(default="agentforge_vectors", env="QDRANT_COLLECTION")
    
    # ==========================================
    # Redis
    # ==========================================
    
    REDIS_URL: str = Field(default="redis://localhost:6379/0", env="REDIS_URL")
    
    # ==========================================
    # AWS
    # ==========================================
    
    AWS_ACCESS_KEY_ID: str = Field(..., env="AWS_ACCESS_KEY_ID")
    AWS_SECRET_ACCESS_KEY: str = Field(..., env="AWS_SECRET_ACCESS_KEY")
    AWS_REGION: str = Field(default="us-east-1", env="AWS_REGION")
    
    # S3
    S3_BUCKET_NAME: str = Field(default="agentforge-files-dev", env="S3_BUCKET_NAME")
    S3_REGION: str = Field(default="ap-south-1", env="AWS_REGION")
    
    # Embedding Model
    EMBEDDING_MODEL: str = Field(default="local", env="EMBEDDING_MODEL")
    EMBEDDING_DIMENSION: int = Field(default=1024, env="EMBEDDING_DIMENSION")
    
    # Bedrock
    BEDROCK_MODEL_ID: str = Field(
        default="anthropic.claude-sonnet-4-5-v1",
        env="BEDROCK_MODEL_ID"
    )
    
    # ==========================================
    # NextAuth (Authentication)
    # ==========================================
    
    NEXTAUTH_SECRET: str = Field(..., env="NEXTAUTH_SECRET")
    NEXTAUTH_URL: str = Field(default="http://localhost:3000", env="NEXTAUTH_URL")
    
    # Google OAuth
    GOOGLE_CLIENT_ID: str = Field(default="", env="GOOGLE_CLIENT_ID")
    GOOGLE_CLIENT_SECRET: str = Field(default="", env="GOOGLE_CLIENT_SECRET")
    
    # ==========================================
    # Security
    # ==========================================
    
    SECRET_KEY: str = Field(..., env="SECRET_KEY")
    ENCRYPTION_KEY: str = Field(..., env="ENCRYPTION_KEY")
    
    JWT_ALGORITHM: str = Field(default="HS256", env="JWT_ALGORITHM")
    JWT_EXPIRATION: int = Field(default=3600, env="JWT_EXPIRATION")  # seconds
    
    # ==========================================
    # AWS Cognito (Authentication)
    # ==========================================
    
    COGNITO_REGION: str = Field(default="ap-south-1", env="COGNITO_REGION")
    COGNITO_USER_POOL_ID: str = Field(default="", env="COGNITO_USER_POOL_ID")
    COGNITO_CLIENT_ID: str = Field(default="", env="COGNITO_CLIENT_ID")
    
    # ==========================================
    # Stripe (Payments)
    # ==========================================
    
    STRIPE_SECRET_KEY: str = Field(default="", env="STRIPE_SECRET_KEY")
    STRIPE_PUBLISHABLE_KEY: str = Field(default="", env="STRIPE_PUBLISHABLE_KEY")
    STRIPE_WEBHOOK_SECRET: str = Field(default="", env="STRIPE_WEBHOOK_SECRET")
    
    # ==========================================
    # Monitoring
    # ==========================================
    
    # Sentry
    SENTRY_DSN: str = Field(default="", env="SENTRY_DSN")
    
    # Logging
    LOG_LEVEL: str = Field(default="INFO", env="LOG_LEVEL")
    LOG_FORMAT: str = Field(default="json", env="LOG_FORMAT")  # json or text
    
    # CloudWatch
    CLOUDWATCH_LOG_GROUP: str = Field(
        default="/agentforge/backend",
        env="CLOUDWATCH_LOG_GROUP"
    )
    
    # ==========================================
    # Feature Flags
    # ==========================================
    
    ENABLE_FILE_UPLOAD: bool = Field(default=True, env="ENABLE_FILE_UPLOAD")
    ENABLE_INTEGRATIONS: bool = Field(default=True, env="ENABLE_INTEGRATIONS")
    ENABLE_SSH_TOOLS: bool = Field(default=False, env="ENABLE_SSH_TOOLS")
    
    # ==========================================
    # Rate Limiting
    # ==========================================
    
    RATE_LIMIT_PER_MINUTE: int = Field(default=60, env="RATE_LIMIT_PER_MINUTE")
    
    # ==========================================
    # Celery
    # ==========================================
    
    CELERY_BROKER_URL: str = Field(default="redis://localhost:6379/0", env="CELERY_BROKER_URL")
    CELERY_RESULT_BACKEND: str = Field(default="", env="CELERY_RESULT_BACKEND")
    CELERY_TASK_TIME_LIMIT: int = Field(default=300, env="CELERY_TASK_TIME_LIMIT")
    
    model_config = {
        "env_file": ".env",
        "case_sensitive": True,
        "extra": "ignore"
    }


# Create global settings instance
settings = Settings()
