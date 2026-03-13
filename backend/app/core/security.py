"""
Security utilities: JWT validation (Cognito), encryption, authentication.
"""
import jwt
import httpx
from typing import Optional, Dict, Any
from datetime import datetime, timedelta
from cryptography.fernet import Fernet
from functools import lru_cache
from fastapi import HTTPException, status, Header, Depends
from jose import jwk, JWTError
from jose.utils import base64url_decode
from passlib.context import CryptContext
from sqlalchemy.orm import Session

from app.core.config import settings
from app.api.deps import get_db
from app.models.user import User


# Password hashing context
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# Cache for Cognito JWKS
_cognito_keys_cache: Dict[str, Any] = {}


def hash_password(password: str) -> str:
    """Hash a password using bcrypt."""
    return pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a password against a hash."""
    return pwd_context.verify(plain_password, hashed_password)


def get_cognito_jwks() -> Dict[str, Any]:
    """
    Fetch Cognito JWKS (JSON Web Key Set) for token validation.
    Caches keys to avoid repeated HTTP requests.
    """
    global _cognito_keys_cache
    
    if _cognito_keys_cache:
        return _cognito_keys_cache
    
    # Cognito JWKS URL format
    region = settings.COGNITO_REGION or "ap-south-1"
    user_pool_id = settings.COGNITO_USER_POOL_ID
    
    if not user_pool_id:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Cognito User Pool ID not configured"
        )
    
    jwks_url = f"https://cognito-idp.{region}.amazonaws.com/{user_pool_id}/.well-known/jwks.json"
    
    try:
        response = httpx.get(jwks_url, timeout=10)
        response.raise_for_status()
        _cognito_keys_cache = response.json()
        return _cognito_keys_cache
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to fetch Cognito JWKS: {str(e)}"
        )


def verify_cognito_token(token: str) -> Dict[str, Any]:
    """
    Verify a Cognito JWT token and return claims.
    
    Args:
        token: JWT token string (access token or ID token)
        
    Returns:
        Dict containing token claims
        
    Raises:
        HTTPException: If token is invalid
    """
    try:
        # Get the kid from token header
        headers = jwt.get_unverified_header(token)
        kid = headers.get("kid")
        
        if not kid:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Token missing kid header"
            )
        
        # Get JWKS and find matching key
        jwks = get_cognito_jwks()
        key = None
        
        for k in jwks.get("keys", []):
            if k.get("kid") == kid:
                key = k
                break
        
        if not key:
            # Clear cache and retry in case keys rotated
            global _cognito_keys_cache
            _cognito_keys_cache = {}
            jwks = get_cognito_jwks()
            
            for k in jwks.get("keys", []):
                if k.get("kid") == kid:
                    key = k
                    break
        
        if not key:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Token key not found in JWKS"
            )
        
        # Construct public key
        public_key = jwk.construct(key)
        
        # Verify and decode token
        region = settings.COGNITO_REGION or "ap-south-1"
        user_pool_id = settings.COGNITO_USER_POOL_ID
        issuer = f"https://cognito-idp.{region}.amazonaws.com/{user_pool_id}"
        
        payload = jwt.decode(
            token,
            public_key.to_pem().decode('utf-8'),
            algorithms=["RS256"],
            options={
                "verify_aud": False,  # Cognito access tokens don't have aud
                "verify_iss": True,
            },
            issuer=issuer
        )
        
        # Verify expiration
        exp = payload.get("exp")
        if exp and datetime.fromtimestamp(exp) < datetime.utcnow():
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Token has expired"
            )
        
        return payload
        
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
            detail=f"Token validation failed: {str(e)}"
        )


def create_access_token(data: Dict[str, Any], expires_delta: Optional[timedelta] = None) -> str:
    """
    Create a JWT access token (for backwards compatibility / internal use).
    """
    to_encode = data.copy()
    
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(seconds=settings.JWT_EXPIRATION)
    
    to_encode.update({"exp": expire})
    
    encoded_jwt = jwt.encode(
        to_encode,
        settings.NEXTAUTH_SECRET,
        algorithm=settings.JWT_ALGORITHM
    )
    
    return encoded_jwt


# Alias for backwards compatibility
verify_nextauth_token = verify_cognito_token


async def get_current_user(
    authorization: str = Header(...),
    db: Session = Depends(get_db)
) -> User:
    """
    Dependency for FastAPI routes to get current authenticated user.
    Validates Cognito JWT token and returns user from database.
    """
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authorization header format"
        )
    
    token = authorization.replace("Bearer ", "")
    claims = verify_cognito_token(token)
    
    # Cognito tokens have different claim names
    # Access token: username, sub
    # ID token: email, sub, cognito:username
    email = claims.get("email") or claims.get("username")
    cognito_sub = claims.get("sub")
    
    if not email and not cognito_sub:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token missing user identifier"
        )
    
    # Find user in database by email or cognito_sub
    user = None
    if email:
        user = db.query(User).filter(User.email == email).first()
    
    if not user and cognito_sub:
        # Try to find by cognito_sub if stored
        user = db.query(User).filter(User.cognito_sub == cognito_sub).first()
    
    if not user:
        # Auto-create user on first login (Cognito already verified them)
        if email:
            user = User(
                email=email,
                name=claims.get("name", email.split("@")[0]),
                cognito_sub=cognito_sub,
                is_active=True,
                email_verified=claims.get("email_verified", False)
            )
            db.add(user)
            db.commit()
            db.refresh(user)
        else:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found and cannot auto-create without email"
            )
    
    return user


class CredentialEncryption:
    """Encrypt and decrypt sensitive credentials."""
    
    def __init__(self, encryption_key: str):
        self.fernet = Fernet(encryption_key.encode())
    
    def encrypt(self, plaintext: str) -> str:
        if not plaintext:
            return ""
        encrypted = self.fernet.encrypt(plaintext.encode())
        return encrypted.decode()
    
    def decrypt(self, ciphertext: str) -> str:
        if not ciphertext:
            return ""
        try:
            decrypted = self.fernet.decrypt(ciphertext.encode())
            return decrypted.decode()
        except Exception as e:
            raise ValueError(f"Decryption failed: {str(e)}")
    
    def encrypt_dict(self, data: Dict[str, Any]) -> str:
        import json
        json_str = json.dumps(data)
        return self.encrypt(json_str)
    
    def decrypt_dict(self, ciphertext: str) -> Dict[str, Any]:
        import json
        json_str = self.decrypt(ciphertext)
        return json.loads(json_str)


@lru_cache()
def get_encryption() -> CredentialEncryption:
    """Get cached encryption instance."""
    return CredentialEncryption(settings.ENCRYPTION_KEY)


def encrypt_data(plaintext: str) -> str:
    """Encrypt plaintext string using application encryption key."""
    encryption = get_encryption()
    return encryption.encrypt(plaintext)


def decrypt_data(ciphertext: str) -> str:
    """Decrypt ciphertext string using application encryption key."""
    encryption = get_encryption()
    return encryption.decrypt(ciphertext)
