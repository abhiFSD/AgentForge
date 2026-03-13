"""
Structured Logging Configuration

Provides JSON-formatted logging for production with CloudWatch compatibility.
Human-readable logs in development.
"""

import logging
import sys
import json
from datetime import datetime
from typing import Any, Dict
from contextvars import ContextVar

from app.core.config import settings

# Context variables for request tracking
request_id_ctx: ContextVar[str] = ContextVar("request_id", default="")
user_id_ctx: ContextVar[str] = ContextVar("user_id", default="")


class JSONFormatter(logging.Formatter):
    """
    Custom JSON formatter for structured logging.
    
    Outputs logs in JSON format compatible with CloudWatch Logs Insights.
    """
    
    def format(self, record: logging.LogRecord) -> str:
        """Format log record as JSON."""
        
        # Base log data
        log_data: Dict[str, Any] = {
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
        }
        
        # Add request context if available
        request_id = request_id_ctx.get()
        if request_id:
            log_data["request_id"] = request_id
        
        user_id = user_id_ctx.get()
        if user_id:
            log_data["user_id"] = user_id
        
        # Add exception info if present
        if record.exc_info:
            log_data["exception"] = self.formatException(record.exc_info)
            log_data["exc_type"] = record.exc_info[0].__name__
        
        # Add extra fields
        if hasattr(record, "extra_fields"):
            log_data.update(record.extra_fields)
        
        # Add file/line info in debug mode
        if settings.DEBUG:
            log_data["file"] = record.pathname
            log_data["line"] = record.lineno
            log_data["function"] = record.funcName
        
        return json.dumps(log_data, default=str)


class ColoredFormatter(logging.Formatter):
    """
    Colored formatter for development environment.
    
    Provides human-readable, colored console output.
    """
    
    # ANSI color codes
    COLORS = {
        "DEBUG": "\033[36m",      # Cyan
        "INFO": "\033[32m",       # Green
        "WARNING": "\033[33m",    # Yellow
        "ERROR": "\033[31m",      # Red
        "CRITICAL": "\033[35m",   # Magenta
        "RESET": "\033[0m",       # Reset
    }
    
    def format(self, record: logging.LogRecord) -> str:
        """Format log record with colors."""
        
        # Get color for level
        color = self.COLORS.get(record.levelname, self.COLORS["RESET"])
        reset = self.COLORS["RESET"]
        
        # Format timestamp
        timestamp = datetime.utcnow().strftime("%H:%M:%S")
        
        # Build message
        parts = [
            f"{color}[{timestamp}]{reset}",
            f"{color}[{record.levelname}]{reset}",
            f"{record.name}:",
            record.getMessage(),
        ]
        
        # Add request ID if available
        request_id = request_id_ctx.get()
        if request_id:
            parts.insert(3, f"[req:{request_id[:8]}]")
        
        message = " ".join(parts)
        
        # Add exception if present
        if record.exc_info:
            message += "\n" + self.formatException(record.exc_info)
        
        return message


def configure_logging() -> None:
    """
    Configure application logging.
    
    Uses JSON formatter in production, colored formatter in development.
    """
    
    # Get log level from settings
    log_level = getattr(logging, settings.LOG_LEVEL.upper(), logging.INFO)
    
    # Create root logger
    root_logger = logging.getLogger()
    root_logger.setLevel(log_level)
    
    # Remove existing handlers
    root_logger.handlers.clear()
    
    # Create console handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(log_level)
    
    # Set formatter based on environment
    if settings.ENVIRONMENT == "production" or settings.LOG_FORMAT == "json":
        formatter = JSONFormatter()
    else:
        formatter = ColoredFormatter()
    
    console_handler.setFormatter(formatter)
    root_logger.addHandler(console_handler)
    
    # Configure third-party loggers
    _configure_third_party_loggers()
    
    # Log startup message
    logger = logging.getLogger(__name__)
    logger.info(
        f"Logging configured: level={settings.LOG_LEVEL}, "
        f"environment={settings.ENVIRONMENT}, "
        f"format={'JSON' if isinstance(formatter, JSONFormatter) else 'colored'}"
    )


def _configure_third_party_loggers() -> None:
    """Configure log levels for third-party libraries."""
    
    # Reduce noise from third-party libraries
    third_party_levels = {
        "uvicorn": logging.INFO,
        "uvicorn.access": logging.WARNING,
        "fastapi": logging.INFO,
        "sqlalchemy": logging.WARNING,
        "sqlalchemy.engine": logging.WARNING,
        "boto3": logging.WARNING,
        "botocore": logging.WARNING,
        "urllib3": logging.WARNING,
        "celery": logging.INFO,
    }
    
    for logger_name, level in third_party_levels.items():
        logging.getLogger(logger_name).setLevel(level)


def get_logger(name: str) -> logging.Logger:
    """
    Get a logger instance.
    
    Args:
        name: Logger name (usually __name__)
    
    Returns:
        Logger instance
    """
    return logging.getLogger(name)


def log_with_context(logger: logging.Logger, level: str, message: str, **extra_fields):
    """
    Log message with additional context fields.
    
    Args:
        logger: Logger instance
        level: Log level (debug, info, warning, error, critical)
        message: Log message
        **extra_fields: Additional fields to include
    """
    log_record = logger.makeRecord(
        name=logger.name,
        level=getattr(logging, level.upper()),
        fn="",
        lno=0,
        msg=message,
        args=(),
        exc_info=None,
    )
    
    log_record.extra_fields = extra_fields
    logger.handle(log_record)


def set_request_context(request_id: str, user_id: str = "") -> None:
    """
    Set request context for logging.
    
    Args:
        request_id: Request ID
        user_id: User ID (optional)
    """
    request_id_ctx.set(request_id)
    if user_id:
        user_id_ctx.set(user_id)


def clear_request_context() -> None:
    """Clear request context."""
    request_id_ctx.set("")
    user_id_ctx.set("")


# Example usage:
# 
# from app.core.logging import get_logger, log_with_context
# 
# logger = get_logger(__name__)
# 
# # Simple log
# logger.info("User logged in")
# 
# # Log with extra fields
# log_with_context(
#     logger,
#     "info",
#     "File uploaded successfully",
#     file_id="abc123",
#     file_size=1024000,
#     user_plan="pro"
# )
