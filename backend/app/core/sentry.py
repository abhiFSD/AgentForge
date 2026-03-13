"""
Sentry SDK Integration for Error Tracking

Initializes Sentry for backend error monitoring with contextual information.
"""

import sentry_sdk
from sentry_sdk.integrations.fastapi import FastApiIntegration
from sentry_sdk.integrations.sqlalchemy import SqlalchemyIntegration
from sentry_sdk.integrations.redis import RedisIntegration
from sentry_sdk.integrations.celery import CeleryIntegration
from typing import Optional
import logging

from app.core.config import settings

logger = logging.getLogger(__name__)


def init_sentry() -> None:
    """
    Initialize Sentry SDK with all integrations.
    
    Features:
    - Error tracking with full stack traces
    - Performance monitoring (transactions)
    - Release tracking
    - User context
    - Environment tagging
    """
    if not settings.SENTRY_DSN:
        logger.info("Sentry DSN not configured, skipping initialization")
        return
    
    try:
        sentry_sdk.init(
            dsn=settings.SENTRY_DSN,
            environment=settings.ENVIRONMENT,
            release=settings.VERSION,
            
            # Integrations
            integrations=[
                FastApiIntegration(transaction_style="endpoint"),
                SqlalchemyIntegration(),
                RedisIntegration(),
                CeleryIntegration(),
            ],
            
            # Performance monitoring
            traces_sample_rate=_get_traces_sample_rate(),
            
            # Error sampling
            sample_rate=1.0,  # Capture all errors
            
            # Additional options
            attach_stacktrace=True,
            send_default_pii=False,  # Don't send PII automatically
            max_breadcrumbs=50,
            
            # Filter out health check requests
            before_send=_before_send,
            before_send_transaction=_before_send_transaction,
        )
        
        logger.info(
            f"Sentry initialized successfully: {settings.ENVIRONMENT} "
            f"(release: {settings.VERSION})"
        )
        
    except Exception as e:
        logger.error(f"Failed to initialize Sentry: {e}")


def _get_traces_sample_rate() -> float:
    """Get appropriate trace sample rate based on environment."""
    if settings.ENVIRONMENT == "production":
        return 0.1  # 10% sampling in production
    elif settings.ENVIRONMENT == "staging":
        return 0.5  # 50% sampling in staging
    else:
        return 1.0  # 100% sampling in development


def _before_send(event, hint):
    """
    Filter events before sending to Sentry.
    
    Args:
        event: Sentry event dict
        hint: Additional context
    
    Returns:
        Modified event or None to drop
    """
    # Don't send health check errors
    if event.get("request", {}).get("url", "").endswith("/health"):
        return None
    
    # Filter out specific exceptions
    if "exc_info" in hint:
        exc_type, exc_value, tb = hint["exc_info"]
        
        # Don't track expected exceptions
        if exc_type.__name__ in ["NotFound", "ValidationError"]:
            return None
    
    return event


def _before_send_transaction(event, hint):
    """Filter transactions before sending."""
    # Don't track health check transactions
    transaction_name = event.get("transaction", "")
    if "/health" in transaction_name:
        return None
    
    return event


def set_user_context(user_id: str, email: Optional[str] = None) -> None:
    """
    Set user context for Sentry events.
    
    Args:
        user_id: User ID
        email: User email (optional)
    """
    sentry_sdk.set_user({
        "id": user_id,
        "email": email,
    })


def set_context(key: str, data: dict) -> None:
    """
    Add custom context to Sentry events.
    
    Args:
        key: Context key
        data: Context data
    """
    sentry_sdk.set_context(key, data)


def capture_exception(error: Exception, **kwargs) -> None:
    """
    Manually capture an exception.
    
    Args:
        error: Exception to capture
        **kwargs: Additional context
    """
    sentry_sdk.capture_exception(error, **kwargs)


def capture_message(message: str, level: str = "info", **kwargs) -> None:
    """
    Capture a message event.
    
    Args:
        message: Message to capture
        level: Severity level (debug, info, warning, error, fatal)
        **kwargs: Additional context
    """
    sentry_sdk.capture_message(message, level=level, **kwargs)


def add_breadcrumb(message: str, category: str = "default", level: str = "info", data: Optional[dict] = None) -> None:
    """
    Add a breadcrumb for context.
    
    Args:
        message: Breadcrumb message
        category: Category (e.g., 'http', 'db', 'auth')
        level: Severity level
        data: Additional data
    """
    sentry_sdk.add_breadcrumb(
        message=message,
        category=category,
        level=level,
        data=data or {}
    )
