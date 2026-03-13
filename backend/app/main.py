"""
AgentForge - Main Application

FastAPI backend for AgentForge platform.
"""

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import uuid
import time

from app.core.config import settings
from app.core.logging import configure_logging, set_request_context, clear_request_context, get_logger
from app.core.sentry import init_sentry

# Configure logging first
configure_logging()
logger = get_logger(__name__)

# Initialize Sentry (error tracking)
init_sentry()

# Create FastAPI app
app = FastAPI(
    title="AgentForge API",
    description="Intelligent AI assistant with RAG and integrations",
    version=settings.VERSION,
    docs_url="/docs" if settings.DEBUG else None,  # Disable docs in production
    redoc_url="/redoc" if settings.DEBUG else None,
)

# ==========================================
# Middleware
# ==========================================

@app.middleware("http")
async def request_middleware(request: Request, call_next):
    """
    Request middleware for:
    - Request ID generation
    - Request logging
    - Performance tracking
    - Context cleanup
    """
    # Generate request ID
    request_id = request.headers.get("X-Request-ID") or str(uuid.uuid4())
    
    # Set request context for logging
    set_request_context(request_id)
    
    # Start timer
    start_time = time.time()
    
    # Log request
    logger.info(
        f"Request started: {request.method} {request.url.path}",
        extra={
            "method": request.method,
            "path": request.url.path,
            "request_id": request_id,
            "client_ip": request.client.host if request.client else None,
        }
    )
    
    # Process request
    try:
        response = await call_next(request)
        
        # Calculate duration
        duration_ms = (time.time() - start_time) * 1000
        
        # Add custom headers
        response.headers["X-Request-ID"] = request_id
        response.headers["X-Response-Time"] = f"{duration_ms:.2f}ms"
        
        # Log response
        logger.info(
            f"Request completed: {request.method} {request.url.path} - {response.status_code}",
            extra={
                "method": request.method,
                "path": request.url.path,
                "status_code": response.status_code,
                "duration_ms": duration_ms,
                "request_id": request_id,
            }
        )
        
        return response
        
    except Exception as e:
        # Log error
        logger.error(
            f"Request failed: {request.method} {request.url.path}",
            exc_info=True,
            extra={
                "method": request.method,
                "path": request.url.path,
                "request_id": request_id,
            }
        )
        raise
    
    finally:
        # Clean up context
        clear_request_context()


@app.middleware("http")
async def security_headers_middleware(request: Request, call_next):
    """Add security headers to all responses"""
    response = await call_next(request)
    
    # Security headers
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["X-XSS-Protection"] = "1; mode=block"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    
    # Cache control for API responses
    if request.url.path.startswith("/api/"):
        response.headers["Cache-Control"] = "no-store, no-cache, must-revalidate, private"
        response.headers["Pragma"] = "no-cache"
    
    return response


# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    max_age=3600,
)

# ==========================================
# Exception Handlers
# ==========================================

@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """Global exception handler for unhandled errors"""
    request_id = request.headers.get("X-Request-ID", "unknown")
    
    # Log error
    logger.error(
        f"Unhandled exception: {str(exc)}",
        exc_info=True,
        extra={"request_id": request_id}
    )
    
    # Return error response
    return JSONResponse(
        status_code=500,
        content={
            "error": {
                "code": "INTERNAL_ERROR",
                "message": "An unexpected error occurred" if not settings.DEBUG else str(exc),
                "request_id": request_id,
            }
        }
    )


# ==========================================
# Routes
# ==========================================

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "name": "AgentForge API",
        "version": settings.VERSION,
        "environment": settings.ENVIRONMENT,
        "docs": "/docs" if settings.DEBUG else "disabled",
    }


@app.get("/health")
async def health():
    """
    Health check endpoint.
    
    Returns service health status including dependencies.
    """
    # TODO: Add actual health checks for:
    # - Database connection
    # - Qdrant connection
    # - Redis connection
    
    return {
        "status": "healthy",
        "version": settings.VERSION,
        "environment": settings.ENVIRONMENT,
        "services": {
            "api": "healthy",
            # "database": "healthy",
            # "qdrant": "healthy",
            # "redis": "healthy",
        }
    }


# ==========================================
# Startup / Shutdown Events
# ==========================================

@app.on_event("startup")
async def startup_event():
    """Application startup tasks"""
    logger.info(
        f"Starting AgentForge API v{settings.VERSION} in {settings.ENVIRONMENT} mode"
    )
    
    # TODO: Initialize connections
    # - Database connection pool
    # - Qdrant client
    # - Redis client


@app.on_event("shutdown")
async def shutdown_event():
    """Application shutdown tasks"""
    logger.info("Shutting down AgentForge API")
    
    # TODO: Close connections
    # - Database pool
    # - Qdrant client
    # - Redis client


# ==========================================
# API Routers (TODO: Add when created)
# ==========================================

from app.api.v1.router import api_router as api_v1_router
app.include_router(api_v1_router, prefix="/api/v1")

logger.info("AgentForge API initialized successfully")
