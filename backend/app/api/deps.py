"""
API dependencies for dependency injection

Provides common dependencies used across API endpoints:
- Database sessions
- Authentication (current user via Cognito)
- External service clients (Bedrock, Qdrant, S3)
- Authorization helpers (workspace/folder/agent access)
"""
import logging
from typing import Generator, Optional
from uuid import UUID
import json
import time

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from jose import jwt, jwk, JWTError
from jose.utils import base64url_decode
import httpx
from qdrant_client import QdrantClient

from app.db.session import SessionLocal
from app.models.user import User
from app.models.workspace import Workspace
from app.models.folder import Folder
from app.models.agent import Agent
from app.core.config import settings
from app.core.exceptions import unauthorized, forbidden, not_found

logger = logging.getLogger(__name__)

# HTTP Bearer token scheme
security = HTTPBearer()

# Cache for Cognito JWKS
_cognito_jwks_cache = None
_cognito_jwks_cache_time = 0
JWKS_CACHE_DURATION = 3600  # 1 hour


# ======================
# Database Session
# ======================

def get_db() -> Generator[Session, None, None]:
    """Database session dependency"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# ======================
# Cognito JWT Verification
# ======================

def get_cognito_jwks():
    """Get Cognito JWKS (JSON Web Key Set) with caching"""
    global _cognito_jwks_cache, _cognito_jwks_cache_time
    
    current_time = time.time()
    if _cognito_jwks_cache and (current_time - _cognito_jwks_cache_time) < JWKS_CACHE_DURATION:
        return _cognito_jwks_cache
    
    # Fetch JWKS from Cognito
    region = settings.COGNITO_REGION
    pool_id = settings.COGNITO_USER_POOL_ID
    jwks_url = f"https://cognito-idp.{region}.amazonaws.com/{pool_id}/.well-known/jwks.json"
    
    try:
        response = httpx.get(jwks_url, timeout=10)
        response.raise_for_status()
        _cognito_jwks_cache = response.json()
        _cognito_jwks_cache_time = current_time
        logger.info("Fetched Cognito JWKS successfully")
        return _cognito_jwks_cache
    except Exception as e:
        logger.error(f"Failed to fetch Cognito JWKS: {e}")
        if _cognito_jwks_cache:
            return _cognito_jwks_cache  # Return stale cache on error
        raise unauthorized("Unable to verify token")


def verify_cognito_token(token: str) -> dict:
    """
    Verify Cognito JWT token and return claims
    
    Args:
        token: JWT access token from Cognito
        
    Returns:
        Token payload/claims
        
    Raises:
        HTTPException 401: If token is invalid
    """
    try:
        # Get the kid from the token header
        headers = jwt.get_unverified_header(token)
        kid = headers.get("kid")
        
        if not kid:
            raise unauthorized("Invalid token: missing kid")
        
        # Get JWKS and find matching key
        jwks = get_cognito_jwks()
        key = None
        for k in jwks.get("keys", []):
            if k.get("kid") == kid:
                key = k
                break
        
        if not key:
            logger.warning(f"Key not found for kid: {kid}")
            raise unauthorized("Invalid token: key not found")
        
        # Construct public key
        public_key = jwk.construct(key)
        
        # Verify and decode token
        claims = jwt.decode(
            token,
            public_key,
            algorithms=["RS256"],
            audience=settings.COGNITO_CLIENT_ID,
            issuer=f"https://cognito-idp.{settings.COGNITO_REGION}.amazonaws.com/{settings.COGNITO_USER_POOL_ID}"
        )
        
        # Verify token use (should be 'access' for access tokens)
        token_use = claims.get("token_use")
        if token_use not in ["access", "id"]:
            logger.warning(f"Invalid token_use: {token_use}")
            raise unauthorized("Invalid token type")
        
        return claims
        
    except JWTError as e:
        logger.warning(f"JWT verification failed: {e}")
        raise unauthorized("Invalid token")
    except Exception as e:
        logger.error(f"Token verification error: {e}", exc_info=True)
        raise unauthorized("Authentication failed")


# ======================
# Authentication
# ======================

def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
) -> User:
    """
    Get current authenticated user from Cognito JWT token
    
    Verifies JWT token from Authorization header and returns/creates User object.
    
    Args:
        credentials: Bearer token from Authorization header
        db: Database session
        
    Returns:
        User object
        
    Raises:
        HTTPException 401: If token invalid or user not found
    """
    token = credentials.credentials
    
    # Verify token with Cognito
    claims = verify_cognito_token(token)
    
    # Extract user info from token
    cognito_sub = claims.get("sub")  # Cognito user ID
    email = claims.get("email") or claims.get("username")
    name = claims.get("name", "")
    
    if not cognito_sub:
        logger.warning("Token missing 'sub' claim")
        raise unauthorized("Invalid token")
    
    # Find or create user
    user = db.query(User).filter(User.cognito_sub == cognito_sub).first()
    
    if not user:
        # Try finding by email
        if email:
            user = db.query(User).filter(User.email == email).first()
            if user:
                # Update existing user with Cognito ID
                user.cognito_sub = cognito_sub
                db.commit()
    
    if not user:
        # Create new user
        logger.info(f"Creating new user for Cognito ID: {cognito_sub}, email: {email}")
        user = User(
            cognito_sub=cognito_sub,
            email=email if email else f"user-{cognito_sub[:8]}@example.com",
            name=name if name else "User",
            password_hash="",  # Not used with Cognito
        )
        db.add(user)
        db.commit()
        db.refresh(user)
        
        # Create default workspace for new user
        from app.models.workspace import Workspace
        workspace = Workspace(
            name="My Workspace",
            user_id=user.id
        )
        db.add(workspace)
        db.commit()
        logger.info(f"Created user {user.id} with default workspace")
    
    return user


def get_current_active_user(
    current_user: User = Depends(get_current_user)
) -> User:
    """Get current active user with additional checks"""
    return current_user


# ======================
# External Service Clients
# ======================

def get_bedrock_client():
    """Get AWS Bedrock client"""
    from app.services.bedrock_service import get_bedrock_client as _get_bedrock_client
    return _get_bedrock_client()


def get_qdrant_client() -> QdrantClient:
    """Get Qdrant client"""
    from app.services.rag_service import get_qdrant_client as _get_qdrant_client
    return _get_qdrant_client()


def get_s3_client():
    """Get AWS S3 client"""
    from app.utils.s3 import get_s3_client as _get_s3_client
    return _get_s3_client()


# ======================
# Authorization Helpers
# ======================

def verify_workspace_access(
    workspace_id: UUID,
    user_id: UUID,
    db: Session
) -> Workspace:
    """Verify user owns workspace"""
    workspace = db.query(Workspace).filter(Workspace.id == workspace_id).first()
    
    if not workspace:
        raise not_found("Workspace not found")
    
    if workspace.user_id != user_id:
        raise forbidden("You don't have access to this workspace")
    
    return workspace


def verify_folder_access(
    folder_id: UUID,
    user_id: UUID,
    db: Session
) -> Folder:
    """Verify user owns folder (via workspace)"""
    folder = db.query(Folder).filter(Folder.id == folder_id).first()
    
    if not folder:
        raise not_found("Folder not found")
    
    workspace = db.query(Workspace).filter(Workspace.id == folder.workspace_id).first()
    if not workspace or workspace.user_id != user_id:
        raise forbidden("You don't have access to this folder")
    
    return folder


def verify_agent_access(
    agent_id: UUID,
    user_id: UUID,
    db: Session
) -> Agent:
    """Verify user owns agent (via workspace)"""
    agent = db.query(Agent).filter(Agent.id == agent_id).first()
    
    if not agent:
        raise not_found("Agent not found")
    
    workspace = db.query(Workspace).filter(Workspace.id == agent.workspace_id).first()
    if not workspace or workspace.user_id != user_id:
        raise forbidden("You don't have access to this agent")
    
    return agent


async def check_rate_limit(user: User = Depends(get_current_user)):
    """Check rate limit for user based on plan (TODO: implement with Redis)"""
    pass


def get_optional_user(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(HTTPBearer(auto_error=False)),
    db: Session = Depends(get_db)
) -> Optional[User]:
    """Get current user if authenticated, None otherwise"""
    if not credentials:
        return None
    
    try:
        return get_current_user(credentials, db)
    except HTTPException:
        return None
