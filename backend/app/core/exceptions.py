"""
Custom exception classes for the application.
"""
from fastapi import HTTPException, status
from typing import Any, Dict, Optional


class HappenAIException(Exception):
    """Base exception for all AgentForge errors."""
    
    def __init__(self, message: str, details: Optional[Dict[str, Any]] = None):
        self.message = message
        self.details = details or {}
        super().__init__(self.message)


class AuthenticationError(HappenAIException):
    """Raised when authentication fails."""
    pass


class AuthorizationError(HappenAIException):
    """Raised when user doesn't have permission."""
    pass


class ResourceNotFoundError(HappenAIException):
    """Raised when a requested resource doesn't exist."""
    pass


class ValidationError(HappenAIException):
    """Raised when data validation fails."""
    pass


class QuotaExceededError(HappenAIException):
    """Raised when user exceeds plan limits."""
    pass


class IntegrationError(HappenAIException):
    """Raised when integration operation fails."""
    pass


class VectorizationError(HappenAIException):
    """Raised when file vectorization fails."""
    pass


class BedrockError(HappenAIException):
    """Raised when AWS Bedrock operation fails."""
    pass


class S3Error(HappenAIException):
    """Raised when S3 operation fails."""
    pass


# HTTP Exception helpers

def not_found(message: str = "Resource not found") -> HTTPException:
    """Return 404 Not Found exception."""
    return HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail=message
    )


def unauthorized(message: str = "Authentication required") -> HTTPException:
    """Return 401 Unauthorized exception."""
    return HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail=message,
        headers={"WWW-Authenticate": "Bearer"},
    )


def forbidden(message: str = "Permission denied") -> HTTPException:
    """Return 403 Forbidden exception."""
    return HTTPException(
        status_code=status.HTTP_403_FORBIDDEN,
        detail=message
    )


def bad_request(message: str = "Bad request") -> HTTPException:
    """Return 400 Bad Request exception."""
    return HTTPException(
        status_code=status.HTTP_400_BAD_REQUEST,
        detail=message
    )


def quota_exceeded(message: str = "Quota exceeded") -> HTTPException:
    """Return 429 Too Many Requests exception."""
    return HTTPException(
        status_code=status.HTTP_429_TOO_MANY_REQUESTS,
        detail=message
    )


def internal_error(message: str = "Internal server error") -> HTTPException:
    """Return 500 Internal Server Error exception."""
    return HTTPException(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        detail=message
    )
