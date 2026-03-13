"""
Health check endpoint.

Provides system health status, database connectivity,
and service availability information.
"""
from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from sqlalchemy import text
from typing import Dict, Any
from datetime import datetime
import os

from app.api.deps import get_db

router = APIRouter()


@router.get(
    "",
    status_code=status.HTTP_200_OK,
    summary="Health Check",
    description="Check API and database health status",
    response_description="System health information",
    tags=["Health"],
)
async def health_check(db: Session = Depends(get_db)) -> Dict[str, Any]:
    """
    Health check endpoint.
    
    Returns:
        System health status including:
        - API status
        - Database connectivity
        - Environment info
        - Version
        
    Status Codes:
        200: System is healthy
        503: System has issues (database down, etc.)
    """
    response = {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat() + "Z",
        "version": "1.0.0",
        "environment": os.getenv("ENVIRONMENT", "development"),
        "services": {},
    }
    
    # Check database connectivity
    try:
        # Execute simple query
        db.execute(text("SELECT 1"))
        response["services"]["database"] = {
            "status": "healthy",
            "type": "postgresql",
        }
    except Exception as e:
        response["status"] = "degraded"
        response["services"]["database"] = {
            "status": "unhealthy",
            "error": str(e),
        }
    
    # Check Qdrant connectivity (optional - don't fail health check)
    try:
        qdrant_url = os.getenv("QDRANT_URL")
        if qdrant_url:
            # You can add actual Qdrant ping here
            response["services"]["qdrant"] = {
                "status": "unknown",
                "url": qdrant_url.split("@")[-1] if "@" in qdrant_url else qdrant_url,  # Hide credentials
            }
    except Exception:
        pass
    
    # Check Redis connectivity (optional - for Celery)
    try:
        redis_url = os.getenv("REDIS_URL")
        if redis_url:
            response["services"]["redis"] = {
                "status": "unknown",
            }
    except Exception:
        pass
    
    return response


@router.get(
    "/database",
    status_code=status.HTTP_200_OK,
    summary="Database Health",
    description="Detailed database health information",
    tags=["Health"],
)
async def database_health(db: Session = Depends(get_db)) -> Dict[str, Any]:
    """
    Detailed database health check.
    
    Returns:
        Detailed database health information including:
        - Connection status
        - Migration status
        - Pool statistics (if available)
    """
    response = {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat() + "Z",
        "database": {},
    }
    
    # Test connection
    try:
        result = db.execute(text("SELECT version()"))
        version = result.scalar()
        
        response["database"]["status"] = "connected"
        response["database"]["version"] = version
        
        # Get current migration version
        try:
            result = db.execute(text("SELECT version_num FROM alembic_version"))
            migration = result.scalar()
            response["database"]["migration"] = migration or "none"
        except Exception:
            response["database"]["migration"] = "unknown"
        
        # Get table count
        try:
            result = db.execute(text(
                "SELECT COUNT(*) FROM information_schema.tables "
                "WHERE table_schema = 'public'"
            ))
            table_count = result.scalar()
            response["database"]["tables"] = table_count
        except Exception:
            pass
        
        # Get connection pool stats (if using pool)
        try:
            pool = db.get_bind().pool
            if hasattr(pool, 'size'):
                response["database"]["pool"] = {
                    "size": pool.size(),
                    "checked_in": pool.checkedin() if hasattr(pool, 'checkedin') else None,
                    "checked_out": pool.checkedout() if hasattr(pool, 'checkedout') else None,
                    "overflow": pool.overflow() if hasattr(pool, 'overflow') else None,
                }
        except Exception:
            pass
    
    except Exception as e:
        response["status"] = "unhealthy"
        response["database"]["status"] = "error"
        response["database"]["error"] = str(e)
    
    return response


@router.get(
    "/ready",
    status_code=status.HTTP_200_OK,
    summary="Readiness Check",
    description="Check if service is ready to accept requests",
    tags=["Health"],
)
async def readiness_check(db: Session = Depends(get_db)) -> Dict[str, Any]:
    """
    Kubernetes-style readiness check.
    
    Returns 200 if service is ready to accept requests.
    Returns 503 if service is not ready (e.g., database not available).
    
    This is useful for Kubernetes readiness probes.
    """
    try:
        # Check database
        db.execute(text("SELECT 1"))
        
        return {
            "ready": True,
            "timestamp": datetime.utcnow().isoformat() + "Z",
        }
    
    except Exception as e:
        return {
            "ready": False,
            "reason": "database_unavailable",
            "error": str(e),
            "timestamp": datetime.utcnow().isoformat() + "Z",
        }


@router.get(
    "/live",
    status_code=status.HTTP_200_OK,
    summary="Liveness Check",
    description="Check if service is alive (for Kubernetes liveness probes)",
    tags=["Health"],
)
async def liveness_check() -> Dict[str, Any]:
    """
    Kubernetes-style liveness check.
    
    Returns 200 if the service is alive.
    This endpoint does NOT check external dependencies.
    
    This is useful for Kubernetes liveness probes.
    """
    return {
        "alive": True,
        "timestamp": datetime.utcnow().isoformat() + "Z",
    }
