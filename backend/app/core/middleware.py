"""
Custom middleware for request handling

Provides:
- Request ID tracking
- Request timing/logging
- Error handling
- Request validation
"""
import time
import uuid
import logging
from typing import Callable

from fastapi import Request, Response, status
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.types import ASGIApp

from app.core.config import settings

logger = logging.getLogger(__name__)


class RequestIDMiddleware(BaseHTTPMiddleware):
    """
    Add unique request ID to each request
    
    Generates UUID for each request and adds it to:
    - Response headers (X-Request-ID)
    - Logger context
    """
    
    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        # Get or generate request ID
        request_id = request.headers.get("X-Request-ID") or str(uuid.uuid4())
        
        # Store in request state for access in endpoints
        request.state.request_id = request_id
        
        # Process request
        response = await call_next(request)
        
        # Add to response headers
        response.headers["X-Request-ID"] = request_id
        
        return response


class TimingMiddleware(BaseHTTPMiddleware):
    """
    Add request timing information
    
    Measures request processing time and adds to:
    - Response headers (X-Process-Time)
    - Logs (for slow request detection)
    """
    
    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        start_time = time.time()
        
        # Process request
        response = await call_next(request)
        
        # Calculate processing time
        process_time = time.time() - start_time
        process_time_ms = round(process_time * 1000, 2)
        
        # Add to response headers
        response.headers["X-Process-Time"] = f"{process_time_ms}ms"
        
        # Log slow requests (> 1 second)
        if process_time > 1.0:
            logger.warning(
                f"Slow request: {request.method} {request.url.path} took {process_time_ms}ms",
                extra={
                    "method": request.method,
                    "path": request.url.path,
                    "duration_ms": process_time_ms,
                    "request_id": getattr(request.state, "request_id", None)
                }
            )
        
        return response


class RequestLoggingMiddleware(BaseHTTPMiddleware):
    """
    Log all incoming requests
    
    Logs request details for monitoring and debugging.
    """
    
    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        # Log request
        logger.info(
            f"{request.method} {request.url.path}",
            extra={
                "method": request.method,
                "path": request.url.path,
                "query_params": dict(request.query_params),
                "client_host": request.client.host if request.client else None,
                "request_id": getattr(request.state, "request_id", None)
            }
        )
        
        # Process request
        response = await call_next(request)
        
        # Log response
        logger.info(
            f"{request.method} {request.url.path} → {response.status_code}",
            extra={
                "method": request.method,
                "path": request.url.path,
                "status_code": response.status_code,
                "request_id": getattr(request.state, "request_id", None)
            }
        )
        
        return response


class RequestValidationMiddleware(BaseHTTPMiddleware):
    """
    Validate incoming requests
    
    Checks:
    - Content-Type for POST/PUT/PATCH requests
    - Request body size limits
    """
    
    # Max request body size (bytes)
    # 10MB for regular requests, 100MB for file uploads
    MAX_BODY_SIZE = 10 * 1024 * 1024  # 10MB
    MAX_FILE_UPLOAD_SIZE = 100 * 1024 * 1024  # 100MB
    
    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        # Check Content-Length header
        content_length = request.headers.get("content-length")
        
        if content_length:
            content_length = int(content_length)
            
            # Determine size limit based on path
            is_file_upload = "/files" in request.url.path and request.method == "POST"
            max_size = self.MAX_FILE_UPLOAD_SIZE if is_file_upload else self.MAX_BODY_SIZE
            
            if content_length > max_size:
                return JSONResponse(
                    status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
                    content={
                        "error": True,
                        "message": f"Request body too large (max: {max_size / (1024*1024):.0f}MB)",
                        "max_size_bytes": max_size,
                        "actual_size_bytes": content_length
                    }
                )
        
        # Validate Content-Type for POST/PUT/PATCH
        if request.method in ["POST", "PUT", "PATCH"]:
            content_type = request.headers.get("content-type", "")
            
            # Skip validation for file uploads (multipart/form-data)
            if content_type.startswith("multipart/form-data"):
                pass
            # Require JSON for other requests
            elif not content_type.startswith("application/json"):
                # Skip for auth webhook (may use different content types)
                if "/auth/webhook" not in request.url.path:
                    logger.warning(
                        f"Invalid Content-Type: {content_type} for {request.method} {request.url.path}"
                    )
        
        # Process request
        response = await call_next(request)
        
        return response


class ErrorHandlingMiddleware(BaseHTTPMiddleware):
    """
    Global error handling middleware
    
    Catches all unhandled exceptions and returns consistent error responses.
    Hides internal details in production.
    """
    
    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        try:
            response = await call_next(request)
            return response
        except Exception as exc:
            # Log the error
            request_id = getattr(request.state, "request_id", "unknown")
            logger.error(
                f"Unhandled exception in {request.method} {request.url.path}",
                exc_info=True,
                extra={
                    "request_id": request_id,
                    "method": request.method,
                    "path": request.url.path,
                }
            )
            
            # Return error response
            if settings.is_production:
                # Hide internal details in production
                return JSONResponse(
                    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                    content={
                        "error": True,
                        "message": "Internal server error",
                        "request_id": request_id
                    }
                )
            else:
                # Show details in development
                return JSONResponse(
                    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                    content={
                        "error": True,
                        "message": str(exc),
                        "type": type(exc).__name__,
                        "request_id": request_id
                    }
                )


# Export all middleware
__all__ = [
    "RequestIDMiddleware",
    "TimingMiddleware",
    "RequestLoggingMiddleware",
    "RequestValidationMiddleware",
    "ErrorHandlingMiddleware",
]
