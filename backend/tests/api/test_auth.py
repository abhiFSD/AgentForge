"""
Comprehensive tests for authentication endpoints.

Tests:
- User registration (success and error cases)
- User login (success and error cases)
- Google OAuth integration
- Token validation
- Password requirements
"""
import pytest
from httpx import AsyncClient
from sqlalchemy.orm import Session
from app.models.user import User
from app.core.security import hash_password


class TestRegistration:
    """Test user registration endpoint: POST /auth/register"""
    
    @pytest.mark.asyncio
    async def test_register_success(self, client: AsyncClient, db_session: Session):
        """Should successfully register a new user with valid data"""
        payload = {
            "email": "newuser@example.com",
            "password": "SecurePass123!",
            "name": "New User",
            "language": "en"
        }
        
        response = await client.post("/api/v1/auth/register", json=payload)
        
        assert response.status_code == 201
        data = response.json()
        
        # Check response structure
        assert "access_token" in data
        assert data["token_type"] == "bearer"
        assert "user" in data
        
        # Check user data
        user_data = data["user"]
        assert user_data["email"] == payload["email"]
        assert user_data["name"] == payload["name"]
        assert user_data["language"] == payload["language"]
        assert "id" in user_data
        assert "plan" in user_data
        
        # Verify user was created in database
        user = db_session.query(User).filter(User.email == payload["email"]).first()
        assert user is not None
        assert user.email == payload["email"]
        assert user.name == payload["name"]
        assert user.password_hash is not None
    
    @pytest.mark.asyncio
    async def test_register_duplicate_email(self, client: AsyncClient, test_user: User):
        """Should reject registration with existing email"""
        payload = {
            "email": test_user.email,
            "password": "SecurePass123!",
            "name": "Duplicate User"
        }
        
        response = await client.post("/api/v1/auth/register", json=payload)
        
        assert response.status_code == 400
        data = response.json()
        assert "detail" in data
        assert "already registered" in data["detail"].lower()
    
    @pytest.mark.asyncio
    async def test_register_invalid_email(self, client: AsyncClient):
        """Should reject registration with invalid email format"""
        payload = {
            "email": "not-an-email",
            "password": "SecurePass123!",
            "name": "Test User"
        }
        
        response = await client.post("/api/v1/auth/register", json=payload)
        
        assert response.status_code == 422  # Validation error
    
    @pytest.mark.asyncio
    async def test_register_short_password(self, client: AsyncClient):
        """Should reject password shorter than 8 characters"""
        payload = {
            "email": "test@example.com",
            "password": "short",
            "name": "Test User"
        }
        
        response = await client.post("/api/v1/auth/register", json=payload)
        
        assert response.status_code == 422
    
    @pytest.mark.asyncio
    async def test_register_missing_fields(self, client: AsyncClient):
        """Should reject registration with missing required fields"""
        # Missing email
        response = await client.post("/api/v1/auth/register", json={
            "password": "SecurePass123!",
            "name": "Test User"
        })
        assert response.status_code == 422
        
        # Missing password
        response = await client.post("/api/v1/auth/register", json={
            "email": "test@example.com",
            "name": "Test User"
        })
        assert response.status_code == 422
        
        # Missing name
        response = await client.post("/api/v1/auth/register", json={
            "email": "test@example.com",
            "password": "SecurePass123!"
        })
        assert response.status_code == 422
    
    @pytest.mark.asyncio
    async def test_register_default_language(self, client: AsyncClient, db_session: Session):
        """Should use default language 'en' if not provided"""
        payload = {
            "email": "langtest@example.com",
            "password": "SecurePass123!",
            "name": "Language Test"
        }
        
        response = await client.post("/api/v1/auth/register", json=payload)
        
        assert response.status_code == 201
        data = response.json()
        assert data["user"]["language"] == "en"
    
    @pytest.mark.asyncio
    async def test_register_creates_default_workspace(self, client: AsyncClient, db_session: Session):
        """Should create a default workspace for new user"""
        payload = {
            "email": "workspace@example.com",
            "password": "SecurePass123!",
            "name": "Workspace Test"
        }
        
        response = await client.post("/api/v1/auth/register", json=payload)
        
        assert response.status_code == 201
        
        # Verify workspace was created
        user = db_session.query(User).filter(User.email == payload["email"]).first()
        assert user is not None
        assert len(user.workspaces) > 0
        assert user.workspaces[0].name == "My Workspace"


class TestLogin:
    """Test user login endpoint: POST /auth/login"""
    
    @pytest.mark.asyncio
    async def test_login_success(self, client: AsyncClient, db_session: Session):
        """Should successfully login with valid credentials"""
        # Create user with known password
        password = "TestPassword123!"
        user = User(
            email="login@example.com",
            name="Login Test",
            password_hash=hash_password(password),
            language="en"
        )
        db_session.add(user)
        db_session.commit()
        
        payload = {
            "email": user.email,
            "password": password
        }
        
        response = await client.post("/api/v1/auth/login", json=payload)
        
        assert response.status_code == 200
        data = response.json()
        
        # Check response structure
        assert "access_token" in data
        assert data["token_type"] == "bearer"
        assert "user" in data
        
        # Check user data
        assert data["user"]["email"] == user.email
        assert data["user"]["name"] == user.name
    
    @pytest.mark.asyncio
    async def test_login_wrong_password(self, client: AsyncClient, db_session: Session):
        """Should reject login with incorrect password"""
        # Create user
        user = User(
            email="wrongpass@example.com",
            name="Wrong Pass",
            password_hash=hash_password("CorrectPass123!"),
            language="en"
        )
        db_session.add(user)
        db_session.commit()
        
        payload = {
            "email": user.email,
            "password": "WrongPassword123!"
        }
        
        response = await client.post("/api/v1/auth/login", json=payload)
        
        assert response.status_code == 401
        data = response.json()
        assert "detail" in data
        assert "invalid" in data["detail"].lower()
    
    @pytest.mark.asyncio
    async def test_login_nonexistent_user(self, client: AsyncClient):
        """Should reject login for non-existent user"""
        payload = {
            "email": "notexist@example.com",
            "password": "SomePassword123!"
        }
        
        response = await client.post("/api/v1/auth/login", json=payload)
        
        assert response.status_code == 401
        data = response.json()
        assert "invalid" in data["detail"].lower()
    
    @pytest.mark.asyncio
    async def test_login_oauth_user_without_password(self, client: AsyncClient, db_session: Session):
        """Should reject password login for OAuth-only users"""
        # Create OAuth user without password
        user = User(
            email="oauth@example.com",
            name="OAuth User",
            google_id="google_123",
            password_hash=None,  # No password set
            language="en"
        )
        db_session.add(user)
        db_session.commit()
        
        payload = {
            "email": user.email,
            "password": "SomePassword123!"
        }
        
        response = await client.post("/api/v1/auth/login", json=payload)
        
        assert response.status_code == 400
        data = response.json()
        assert "oauth" in data["detail"].lower() or "google" in data["detail"].lower()
    
    @pytest.mark.asyncio
    async def test_login_invalid_email_format(self, client: AsyncClient):
        """Should reject login with invalid email format"""
        payload = {
            "email": "not-an-email",
            "password": "Password123!"
        }
        
        response = await client.post("/api/v1/auth/login", json=payload)
        
        assert response.status_code == 422
    
    @pytest.mark.asyncio
    async def test_login_missing_fields(self, client: AsyncClient):
        """Should reject login with missing fields"""
        # Missing email
        response = await client.post("/api/v1/auth/login", json={
            "password": "Password123!"
        })
        assert response.status_code == 422
        
        # Missing password
        response = await client.post("/api/v1/auth/login", json={
            "email": "test@example.com"
        })
        assert response.status_code == 422


class TestGoogleOAuth:
    """Test Google OAuth endpoint: POST /auth/google"""
    
    @pytest.mark.asyncio
    async def test_google_oauth_new_user(self, client: AsyncClient, db_session: Session):
        """Should create new user from Google OAuth"""
        payload = {
            "email": "google@example.com",
            "name": "Google User",
            "google_id": "google_12345"
        }
        
        response = await client.post("/api/v1/auth/google", params=payload)
        
        assert response.status_code == 200
        data = response.json()
        
        # Check response
        assert "access_token" in data
        assert "user" in data
        assert data["user"]["email"] == payload["email"]
        
        # Verify user created in database
        user = db_session.query(User).filter(User.email == payload["email"]).first()
        assert user is not None
        assert user.google_id == payload["google_id"]
        assert user.password_hash is None  # OAuth users don't have password
    
    @pytest.mark.asyncio
    async def test_google_oauth_existing_user_by_email(self, client: AsyncClient, db_session: Session):
        """Should update existing user when email matches"""
        # Create user without Google ID
        user = User(
            email="existing@example.com",
            name="Existing User",
            password_hash=hash_password("Password123!"),
            language="en"
        )
        db_session.add(user)
        db_session.commit()
        user_id = user.id
        
        payload = {
            "email": user.email,
            "name": "Updated Name",
            "google_id": "google_99999"
        }
        
        response = await client.post("/api/v1/auth/google", params=payload)
        
        assert response.status_code == 200
        
        # Verify user updated
        db_session.refresh(user)
        assert user.id == user_id  # Same user
        assert user.google_id == payload["google_id"]
        assert user.name == payload["name"]
    
    @pytest.mark.asyncio
    async def test_google_oauth_existing_user_by_google_id(self, client: AsyncClient, db_session: Session):
        """Should find existing user by google_id"""
        # Create OAuth user
        google_id = "google_existing_123"
        user = User(
            email="oauth@example.com",
            name="OAuth User",
            google_id=google_id,
            language="en"
        )
        db_session.add(user)
        db_session.commit()
        user_id = user.id
        
        payload = {
            "email": "newemail@example.com",  # Different email
            "name": "Updated OAuth User",
            "google_id": google_id
        }
        
        response = await client.post("/api/v1/auth/google", params=payload)
        
        assert response.status_code == 200
        
        # Verify user updated (email changed)
        db_session.refresh(user)
        assert user.id == user_id
        assert user.email == payload["email"]
    
    @pytest.mark.asyncio
    async def test_google_oauth_creates_default_workspace(self, client: AsyncClient, db_session: Session):
        """Should create default workspace for new OAuth user"""
        payload = {
            "email": "newgoogle@example.com",
            "name": "New Google User",
            "google_id": "google_workspace_test"
        }
        
        response = await client.post("/api/v1/auth/google", params=payload)
        
        assert response.status_code == 200
        
        # Verify workspace created
        user = db_session.query(User).filter(User.email == payload["email"]).first()
        assert user is not None
        assert len(user.workspaces) > 0


class TestTokenValidation:
    """Test JWT token validation and authentication"""
    
    @pytest.mark.asyncio
    async def test_protected_endpoint_requires_auth(self, client: AsyncClient):
        """Should reject requests to protected endpoints without token"""
        response = await client.get("/api/v1/workspaces")
        
        assert response.status_code == 403  # No credentials
    
    @pytest.mark.asyncio
    async def test_protected_endpoint_with_invalid_token(self, client: AsyncClient):
        """Should reject requests with invalid token"""
        headers = {"Authorization": "Bearer invalid_token_here"}
        
        response = await client.get("/api/v1/workspaces", headers=headers)
        
        assert response.status_code in [401, 403]
    
    @pytest.mark.asyncio
    async def test_token_contains_user_info(self, client: AsyncClient, db_session: Session):
        """Should include user information in JWT token"""
        # Register user
        payload = {
            "email": "tokentest@example.com",
            "password": "SecurePass123!",
            "name": "Token Test"
        }
        
        response = await client.post("/api/v1/auth/register", json=payload)
        
        assert response.status_code == 201
        data = response.json()
        
        # Token should be present and non-empty
        assert data["access_token"]
        assert len(data["access_token"]) > 20
        
        # User data should be included
        assert data["user"]["email"] == payload["email"]
        assert data["user"]["name"] == payload["name"]
