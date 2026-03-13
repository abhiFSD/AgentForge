# AgentForge - Testing Strategy

**Version:** 1.0  
**Date:** February 12, 2026  
**Author:** Testing Team  

---

## 1. Testing Philosophy

### 1.1 Test Pyramid

We follow the testing pyramid approach to balance coverage, speed, and cost:

```
           /\
          /  \
         /E2E \        ← 10% (Critical user flows)
        /------\
       /  INT   \      ← 30% (API endpoints, integrations)
      /----------\
     /    UNIT    \    ← 60% (Business logic, utilities)
    /--------------\
```

**Distribution:**
- **Unit Tests (60%)**: Fast, isolated, test pure functions and business logic
- **Integration Tests (30%)**: Test API endpoints, database operations, external services
- **E2E Tests (10%)**: Test complete user journeys, critical paths only

### 1.2 What to Test

✅ **Always Test:**
- Business logic (services, utilities)
- API endpoints (happy path + error cases)
- Database operations (CRUD, constraints)
- Authentication & authorization
- File upload/download flows
- RAG search and vectorization
- Tool execution logic
- Integration connections
- Payment flows
- User signup/onboarding
- Critical user paths (create agent, chat)

✅ **Test When Complex:**
- React components with logic (forms, complex state)
- Custom hooks
- API mocking layers
- Error handling

❌ **Don't Test:**
- Third-party libraries (Clerk, Bedrock, Qdrant)
- Simple UI components without logic (presentational)
- Generated code (migrations, types)
- Configuration files
- Trivial getters/setters

### 1.3 Coverage Targets

| Layer | Target | Rationale |
|-------|--------|-----------|
| Backend Services | **80%** | Core business logic, high criticality |
| Backend API Endpoints | **90%** | Main interface, must be reliable |
| Backend Utilities | **80%** | Reusable functions, wide impact |
| Frontend Components | **70%** | UI layer, frequent changes |
| Frontend Hooks | **75%** | Reusable logic, medium criticality |
| E2E Critical Paths | **100%** | Must never break |

**Overall Target:** 75% code coverage (backend + frontend combined)

### 1.4 Testing Principles

1. **Fast Feedback**: Unit tests run in <5s, integration tests <30s
2. **Isolated**: Tests don't depend on each other, can run in parallel
3. **Repeatable**: Same input = same output, no flakiness
4. **Readable**: Test names describe behavior, not implementation
5. **Maintainable**: DRY with fixtures, avoid brittle selectors
6. **Realistic**: Integration tests use real DB, mock external APIs only

---

## 2. Backend Testing

### 2.1 Unit Tests

#### Test Structure

```python
# File: backend/tests/services/test_workspace_service.py

import pytest
from uuid import uuid4
from datetime import datetime
from app.services.workspace_service import WorkspaceService
from app.schemas.workspace import WorkspaceCreate, WorkspaceUpdate
from app.models.workspace import Workspace

class TestWorkspaceService:
    """Test suite for WorkspaceService"""
    
    def test_create_workspace_success(self, db_session, test_user):
        """Should create workspace with valid data"""
        # Arrange
        service = WorkspaceService(db_session)
        data = WorkspaceCreate(name="My Business")
        
        # Act
        workspace = service.create_workspace(
            user_id=test_user.id,
            data=data
        )
        
        # Assert
        assert workspace.id is not None
        assert workspace.name == "My Business"
        assert workspace.user_id == test_user.id
        assert isinstance(workspace.created_at, datetime)
    
    def test_create_workspace_empty_name_raises_error(self, db_session, test_user):
        """Should raise validation error for empty name"""
        # Arrange
        service = WorkspaceService(db_session)
        data = WorkspaceCreate(name="")
        
        # Act & Assert
        with pytest.raises(ValueError, match="Name cannot be empty"):
            service.create_workspace(user_id=test_user.id, data=data)
    
    def test_get_workspace_not_found(self, db_session, test_user):
        """Should raise NotFoundError for non-existent workspace"""
        # Arrange
        service = WorkspaceService(db_session)
        fake_id = uuid4()
        
        # Act & Assert
        with pytest.raises(NotFoundError):
            service.get_workspace(workspace_id=fake_id, user_id=test_user.id)
    
    def test_get_workspace_unauthorized(self, db_session, test_user, other_user, test_workspace):
        """Should raise PermissionError when user doesn't own workspace"""
        # Arrange
        service = WorkspaceService(db_session)
        
        # Act & Assert
        with pytest.raises(PermissionError):
            service.get_workspace(
                workspace_id=test_workspace.id,
                user_id=other_user.id  # Different user
            )
    
    def test_list_workspaces_returns_only_user_workspaces(
        self, db_session, test_user, other_user
    ):
        """Should return only workspaces owned by the user"""
        # Arrange
        service = WorkspaceService(db_session)
        
        # Create workspaces for both users
        ws1 = service.create_workspace(test_user.id, WorkspaceCreate(name="WS1"))
        ws2 = service.create_workspace(test_user.id, WorkspaceCreate(name="WS2"))
        ws3 = service.create_workspace(other_user.id, WorkspaceCreate(name="WS3"))
        
        # Act
        user_workspaces = service.list_workspaces(test_user.id)
        
        # Assert
        assert len(user_workspaces) == 2
        assert ws1 in user_workspaces
        assert ws2 in user_workspaces
        assert ws3 not in user_workspaces
    
    def test_delete_workspace_cascades_to_folders_and_files(
        self, db_session, test_user, test_workspace_with_files, mock_s3, mock_qdrant
    ):
        """Should delete workspace and cascade to folders and files"""
        # Arrange
        service = WorkspaceService(db_session)
        workspace = test_workspace_with_files
        
        # Pre-check: workspace has 2 folders, 3 files
        assert len(workspace.folders) == 2
        total_files = sum(len(f.files) for f in workspace.folders)
        assert total_files == 3
        
        # Act
        service.delete_workspace(workspace.id, test_user.id)
        
        # Assert
        # Workspace deleted from DB
        with pytest.raises(NotFoundError):
            service.get_workspace(workspace.id, test_user.id)
        
        # S3 files deleted (3 calls)
        assert mock_s3.delete_object.call_count == 3
        
        # Qdrant vectors deleted (by user_id namespace)
        mock_qdrant.delete.assert_called_once()
```

#### Service Layer Tests

**Test Coverage:**
- ✅ Happy path (valid inputs)
- ✅ Edge cases (empty strings, max lengths)
- ✅ Error cases (not found, unauthorized)
- ✅ Boundary conditions (null values, duplicates)
- ✅ Cascade operations (delete with children)

**Example: RAG Service Tests**

```python
# File: backend/tests/services/test_rag_service.py

import pytest
from app.services.rag_service import RAGService

class TestRAGService:
    """Test suite for RAG search and vectorization"""
    
    @pytest.mark.asyncio
    async def test_vectorize_and_store_chunks_content(
        self, db_session, mock_bedrock, mock_qdrant, test_file
    ):
        """Should chunk content and store vectors in Qdrant"""
        # Arrange
        service = RAGService(mock_qdrant, mock_bedrock)
        content = "This is a test document. " * 200  # Long content
        
        # Mock embeddings (return 1024-dim vectors)
        mock_bedrock.embed_texts.return_value = [
            [0.1] * 1024,  # Chunk 1
            [0.2] * 1024,  # Chunk 2
        ]
        
        # Act
        await service.vectorize_and_store(
            file_id=test_file.id,
            user_id=test_file.folder.workspace.user_id,
            folder_id=test_file.folder_id,
            content=content
        )
        
        # Assert
        # Content was chunked (2 chunks for 400 words)
        assert mock_bedrock.embed_texts.call_count == 1
        chunks = mock_bedrock.embed_texts.call_args[0][0]
        assert len(chunks) == 2
        
        # Vectors stored in Qdrant
        mock_qdrant.upsert.assert_called_once()
        points = mock_qdrant.upsert.call_args[1]['points']
        assert len(points) == 2
        
        # Check metadata
        assert points[0].payload['file_id'] == str(test_file.id)
        assert points[0].payload['chunk_index'] == 0
        assert 'content' in points[0].payload
    
    @pytest.mark.asyncio
    async def test_search_returns_relevant_chunks(
        self, mock_qdrant, mock_bedrock, test_user, test_folder
    ):
        """Should search vectors and return relevant chunks"""
        # Arrange
        service = RAGService(mock_qdrant, mock_bedrock)
        query = "What are the invoice totals?"
        
        # Mock query embedding
        mock_bedrock.embed_text.return_value = [0.5] * 1024
        
        # Mock Qdrant search results
        mock_qdrant.search.return_value = [
            type('Result', (), {
                'id': '123',
                'score': 0.95,
                'payload': {
                    'file_id': 'abc',
                    'content': 'Invoice total: $1,234.56',
                    'chunk_index': 0
                }
            }),
            type('Result', (), {
                'id': '456',
                'score': 0.87,
                'payload': {
                    'file_id': 'def',
                    'content': 'Total amount due: $567.89',
                    'chunk_index': 1
                }
            }),
        ]
        
        # Act
        results = await service.search(
            user_id=test_user.id,
            query=query,
            folder_ids=[test_folder.id],
            top_k=5
        )
        
        # Assert
        assert len(results) == 2
        assert results[0]['content'] == 'Invoice total: $1,234.56'
        assert results[0]['score'] == 0.95
        assert results[1]['score'] == 0.87
        
        # Verify Qdrant search called with correct filters
        mock_qdrant.search.assert_called_once()
        call_kwargs = mock_qdrant.search.call_args[1]
        assert call_kwargs['query_filter'].must[0].key == 'user_id'
        assert call_kwargs['query_filter'].must[1].key == 'folder_id'
    
    @pytest.mark.asyncio
    async def test_search_with_no_results(
        self, mock_qdrant, mock_bedrock, test_user, test_folder
    ):
        """Should return empty list when no matches found"""
        # Arrange
        service = RAGService(mock_qdrant, mock_bedrock)
        mock_bedrock.embed_text.return_value = [0.1] * 1024
        mock_qdrant.search.return_value = []
        
        # Act
        results = await service.search(
            user_id=test_user.id,
            query="nonexistent query",
            folder_ids=[test_folder.id],
            top_k=5
        )
        
        # Assert
        assert results == []
```

#### Utility Function Tests

```python
# File: backend/tests/utils/test_encryption.py

import pytest
from app.utils.encryption import encrypt_credentials, decrypt_credentials

class TestEncryption:
    """Test credential encryption/decryption"""
    
    def test_encrypt_decrypt_roundtrip(self):
        """Should encrypt and decrypt back to original"""
        # Arrange
        original = {
            "host": "db.example.com",
            "username": "admin",
            "password": "super_secret_123"
        }
        
        # Act
        encrypted = encrypt_credentials(original)
        decrypted = decrypt_credentials(encrypted)
        
        # Assert
        assert decrypted == original
        assert encrypted != original  # Should be different
        assert "super_secret_123" not in encrypted  # Should not contain plaintext
    
    def test_encrypt_different_output_each_time(self):
        """Should produce different ciphertext for same input (IV randomness)"""
        # Arrange
        data = {"password": "test123"}
        
        # Act
        encrypted1 = encrypt_credentials(data)
        encrypted2 = encrypt_credentials(data)
        
        # Assert
        assert encrypted1 != encrypted2  # Different IVs
        assert decrypt_credentials(encrypted1) == decrypt_credentials(encrypted2)
    
    def test_decrypt_invalid_data_raises_error(self):
        """Should raise error for malformed encrypted data"""
        # Arrange
        invalid_data = "not_valid_encrypted_data"
        
        # Act & Assert
        with pytest.raises(ValueError, match="Invalid encrypted data"):
            decrypt_credentials(invalid_data)
```

```python
# File: backend/tests/utils/test_validators.py

import pytest
from app.utils.validators import (
    validate_file_size,
    validate_file_type,
    validate_s3_key,
    validate_folder_path
)

class TestValidators:
    """Test validation utilities"""
    
    def test_validate_file_size_within_limit(self):
        """Should pass for file within size limit"""
        # Arrange
        file_size = 5 * 1024 * 1024  # 5MB
        max_size = 10 * 1024 * 1024  # 10MB
        
        # Act & Assert
        validate_file_size(file_size, max_size)  # Should not raise
    
    def test_validate_file_size_exceeds_limit(self):
        """Should raise error for file exceeding limit"""
        # Arrange
        file_size = 15 * 1024 * 1024  # 15MB
        max_size = 10 * 1024 * 1024   # 10MB
        
        # Act & Assert
        with pytest.raises(ValueError, match="File size exceeds limit"):
            validate_file_size(file_size, max_size)
    
    def test_validate_file_type_allowed(self):
        """Should pass for allowed file types"""
        # Arrange
        allowed = ['.pdf', '.docx', '.txt']
        
        # Act & Assert
        validate_file_type('document.pdf', allowed)
        validate_file_type('report.docx', allowed)
        validate_file_type('notes.txt', allowed)
    
    def test_validate_file_type_not_allowed(self):
        """Should raise error for disallowed file types"""
        # Arrange
        allowed = ['.pdf', '.docx']
        
        # Act & Assert
        with pytest.raises(ValueError, match="File type not allowed"):
            validate_file_type('virus.exe', allowed)
    
    @pytest.mark.parametrize("key,expected", [
        ("users/123/files/abc.pdf", True),
        ("users/123/files/../../../etc/passwd", False),  # Path traversal
        ("users/123/files/valid_name.pdf", True),
        ("users/123/files/<script>alert()</script>.pdf", False),  # XSS
    ])
    def test_validate_s3_key(self, key, expected):
        """Should validate S3 key for security issues"""
        if expected:
            validate_s3_key(key)  # Should not raise
        else:
            with pytest.raises(ValueError):
                validate_s3_key(key)
```

### 2.2 Integration Tests

#### API Endpoint Tests

```python
# File: backend/tests/api/test_workspaces.py

import pytest
from fastapi.testclient import TestClient
from app.main import app

@pytest.fixture
def client(db_session):
    """FastAPI test client with database"""
    return TestClient(app)

@pytest.fixture
def auth_headers(test_user):
    """Authentication headers for test user"""
    # Mock Clerk JWT token
    token = create_test_jwt(test_user.clerk_id)
    return {"Authorization": f"Bearer {token}"}

class TestWorkspaceEndpoints:
    """Integration tests for workspace API"""
    
    def test_list_workspaces_empty(self, client, auth_headers):
        """GET /api/workspaces should return empty list for new user"""
        # Act
        response = client.get("/api/workspaces", headers=auth_headers)
        
        # Assert
        assert response.status_code == 200
        assert response.json() == []
    
    def test_create_workspace_success(self, client, auth_headers):
        """POST /api/workspaces should create workspace"""
        # Arrange
        payload = {"name": "My Business"}
        
        # Act
        response = client.post(
            "/api/workspaces",
            json=payload,
            headers=auth_headers
        )
        
        # Assert
        assert response.status_code == 201
        data = response.json()
        assert data['name'] == "My Business"
        assert 'id' in data
        assert 'created_at' in data
    
    def test_create_workspace_invalid_name(self, client, auth_headers):
        """POST /api/workspaces should reject empty name"""
        # Arrange
        payload = {"name": ""}
        
        # Act
        response = client.post(
            "/api/workspaces",
            json=payload,
            headers=auth_headers
        )
        
        # Assert
        assert response.status_code == 422
        assert "name" in response.json()['detail'][0]['loc']
    
    def test_get_workspace_success(self, client, auth_headers, test_workspace):
        """GET /api/workspaces/{id} should return workspace"""
        # Act
        response = client.get(
            f"/api/workspaces/{test_workspace.id}",
            headers=auth_headers
        )
        
        # Assert
        assert response.status_code == 200
        data = response.json()
        assert data['id'] == str(test_workspace.id)
        assert data['name'] == test_workspace.name
    
    def test_get_workspace_not_found(self, client, auth_headers):
        """GET /api/workspaces/{id} should return 404 for non-existent"""
        # Arrange
        fake_id = "00000000-0000-0000-0000-000000000000"
        
        # Act
        response = client.get(
            f"/api/workspaces/{fake_id}",
            headers=auth_headers
        )
        
        # Assert
        assert response.status_code == 404
    
    def test_get_workspace_unauthorized(self, client, auth_headers, other_user_workspace):
        """GET /api/workspaces/{id} should return 403 for other user's workspace"""
        # Act
        response = client.get(
            f"/api/workspaces/{other_user_workspace.id}",
            headers=auth_headers
        )
        
        # Assert
        assert response.status_code == 403
    
    def test_delete_workspace_success(self, client, auth_headers, test_workspace, mock_s3):
        """DELETE /api/workspaces/{id} should delete workspace"""
        # Act
        response = client.delete(
            f"/api/workspaces/{test_workspace.id}",
            headers=auth_headers
        )
        
        # Assert
        assert response.status_code == 204
        
        # Verify deleted
        get_response = client.get(
            f"/api/workspaces/{test_workspace.id}",
            headers=auth_headers
        )
        assert get_response.status_code == 404
    
    def test_unauthenticated_request_returns_401(self, client):
        """Should return 401 for unauthenticated requests"""
        # Act
        response = client.get("/api/workspaces")
        
        # Assert
        assert response.status_code == 401
```

#### Chat Streaming Tests

```python
# File: backend/tests/api/test_chat.py

import pytest
import json
from fastapi.testclient import TestClient

class TestChatEndpoints:
    """Integration tests for chat API"""
    
    @pytest.mark.asyncio
    async def test_stream_chat_general(self, client, auth_headers, mock_bedrock):
        """POST /api/chat/general should stream response"""
        # Arrange
        payload = {"content": "Hello, how are you?"}
        
        # Mock Bedrock streaming response
        mock_bedrock.stream_chat.return_value = async_gen([
            {"type": "content", "data": "Hello!"},
            {"type": "content", "data": " I'm doing"},
            {"type": "content", "data": " great!"},
            {"type": "done", "data": {}}
        ])
        
        # Act
        with client.stream(
            "POST",
            "/api/chat/general",
            json=payload,
            headers=auth_headers
        ) as response:
            # Assert
            assert response.status_code == 200
            assert response.headers['content-type'] == 'text/event-stream'
            
            chunks = []
            for line in response.iter_lines():
                if line.startswith("data: "):
                    data = json.loads(line[6:])
                    chunks.append(data)
            
            # Verify chunks
            assert len(chunks) == 4
            assert chunks[0]['type'] == 'content'
            assert chunks[-1]['type'] == 'done'
            
            # Reconstruct full response
            full_text = "".join(c['data'] for c in chunks if c['type'] == 'content')
            assert full_text == "Hello! I'm doing great!"
    
    @pytest.mark.asyncio
    async def test_stream_chat_with_agent_and_rag(
        self, client, auth_headers, test_agent_with_folders, mock_bedrock, mock_qdrant
    ):
        """POST /api/chat/sessions/{id}/messages should use RAG when agent has folders"""
        # Arrange
        session_payload = {"agent_id": str(test_agent_with_folders.id)}
        session_response = client.post(
            "/api/chat/sessions",
            json=session_payload,
            headers=auth_headers
        )
        session_id = session_response.json()['id']
        
        # Mock Qdrant search results (RAG)
        mock_qdrant.search.return_value = [
            type('Result', (), {
                'score': 0.95,
                'payload': {
                    'file_id': 'abc123',
                    'content': 'Relevant context from PDF',
                    'chunk_index': 0
                }
            })
        ]
        
        # Mock Bedrock response
        mock_bedrock.stream_chat.return_value = async_gen([
            {"type": "source", "data": [{"file_id": "abc123", "snippet": "..."}]},
            {"type": "content", "data": "Based on the document, ..."},
            {"type": "done", "data": {}}
        ])
        
        # Act
        payload = {"content": "What does the document say?"}
        with client.stream(
            "POST",
            f"/api/chat/sessions/{session_id}/messages",
            json=payload,
            headers=auth_headers
        ) as response:
            # Assert
            assert response.status_code == 200
            
            chunks = list(parse_sse_chunks(response))
            
            # Should include source citation
            source_chunks = [c for c in chunks if c['type'] == 'source']
            assert len(source_chunks) == 1
            
            # Should include content
            content_chunks = [c for c in chunks if c['type'] == 'content']
            assert len(content_chunks) > 0
    
    def test_chat_rate_limit(self, client, auth_headers, test_user):
        """Should enforce daily message limits based on plan"""
        # Arrange: User on free plan (20 messages/day)
        test_user.plan = "free"
        
        # Send 20 messages (should succeed)
        for i in range(20):
            response = client.post(
                "/api/chat/general",
                json={"content": f"Message {i}"},
                headers=auth_headers
            )
            assert response.status_code in [200, 201]
        
        # 21st message should fail
        response = client.post(
            "/api/chat/general",
            json={"content": "Message 21"},
            headers=auth_headers
        )
        
        # Assert
        assert response.status_code == 429
        assert "rate limit" in response.json()['detail'].lower()
```

#### File Upload Tests

```python
# File: backend/tests/api/test_files.py

import pytest
import io
from fastapi.testclient import TestClient

class TestFileEndpoints:
    """Integration tests for file upload/download"""
    
    def test_upload_file_success(self, client, auth_headers, test_folder, mock_s3):
        """POST /api/folders/{id}/files should upload file"""
        # Arrange
        file_content = b"PDF content here..."
        file = ("invoice.pdf", io.BytesIO(file_content), "application/pdf")
        
        # Act
        response = client.post(
            f"/api/folders/{test_folder.id}/files",
            files={"file": file},
            headers=auth_headers
        )
        
        # Assert
        assert response.status_code == 201
        data = response.json()[0]  # Returns array
        assert data['name'] == 'invoice.pdf'
        assert data['file_type'] == 'pdf'
        assert data['size_bytes'] == len(file_content)
        assert data['vector_status'] == 'pending'
        
        # Verify S3 upload called
        mock_s3.upload_fileobj.assert_called_once()
    
    def test_upload_file_exceeds_size_limit(self, client, auth_headers, test_folder):
        """Should reject files exceeding size limit"""
        # Arrange
        large_content = b"X" * (11 * 1024 * 1024)  # 11MB (limit: 10MB)
        file = ("large.pdf", io.BytesIO(large_content), "application/pdf")
        
        # Act
        response = client.post(
            f"/api/folders/{test_folder.id}/files",
            files={"file": file},
            headers=auth_headers
        )
        
        # Assert
        assert response.status_code == 413
        assert "size" in response.json()['detail'].lower()
    
    def test_upload_disallowed_file_type(self, client, auth_headers, test_folder):
        """Should reject disallowed file types"""
        # Arrange
        file = ("virus.exe", io.BytesIO(b"malware"), "application/x-msdownload")
        
        # Act
        response = client.post(
            f"/api/folders/{test_folder.id}/files",
            files={"file": file},
            headers=auth_headers
        )
        
        # Assert
        assert response.status_code == 400
        assert "file type" in response.json()['detail'].lower()
    
    def test_download_file_success(self, client, auth_headers, test_file, mock_s3):
        """GET /api/files/{id}/download should return presigned URL"""
        # Arrange
        mock_s3.generate_presigned_url.return_value = "https://s3.amazonaws.com/presigned-url"
        
        # Act
        response = client.get(
            f"/api/files/{test_file.id}/download",
            headers=auth_headers,
            follow_redirects=False
        )
        
        # Assert
        assert response.status_code == 307  # Redirect
        assert response.headers['location'] == "https://s3.amazonaws.com/presigned-url"
        
        # Verify presigned URL generated
        mock_s3.generate_presigned_url.assert_called_once()
    
    def test_delete_file_success(
        self, client, auth_headers, test_file, mock_s3, mock_qdrant
    ):
        """DELETE /api/files/{id} should delete file from S3, Qdrant, DB"""
        # Act
        response = client.delete(
            f"/api/files/{test_file.id}",
            headers=auth_headers
        )
        
        # Assert
        assert response.status_code == 204
        
        # Verify S3 deletion
        mock_s3.delete_object.assert_called_once()
        
        # Verify Qdrant deletion
        mock_qdrant.delete.assert_called_once()
        
        # Verify DB deletion
        get_response = client.get(
            f"/api/files/{test_file.id}",
            headers=auth_headers
        )
        assert get_response.status_code == 404
```

### 2.3 Test Fixtures

```python
# File: backend/tests/conftest.py

import pytest
from uuid import uuid4
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from datetime import datetime
from unittest.mock import Mock, AsyncMock

from app.db.base import Base
from app.models.user import User, PlanType
from app.models.workspace import Workspace
from app.models.folder import Folder
from app.models.file import File, VectorStatus
from app.models.agent import Agent, AgentTool, AgentFolder
from app.models.integration import Integration, IntegrationType

# Database Fixtures

@pytest.fixture(scope="function")
def db_engine():
    """In-memory SQLite database engine for tests"""
    engine = create_engine(
        "sqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(bind=engine)
    yield engine
    Base.metadata.drop_all(bind=engine)

@pytest.fixture(scope="function")
def db_session(db_engine):
    """Database session for tests"""
    SessionLocal = sessionmaker(bind=db_engine)
    session = SessionLocal()
    try:
        yield session
    finally:
        session.rollback()
        session.close()

# User Fixtures

@pytest.fixture
def test_user(db_session):
    """Create a test user"""
    user = User(
        id=uuid4(),
        clerk_id="clerk_test_user_123",
        email="test@example.com",
        name="Test User",
        plan=PlanType.STARTER,
        language="en",
        created_at=datetime.utcnow()
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    return user

@pytest.fixture
def other_user(db_session):
    """Create another test user (for permission tests)"""
    user = User(
        id=uuid4(),
        clerk_id="clerk_other_user_456",
        email="other@example.com",
        name="Other User",
        plan=PlanType.FREE,
        language="en"
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    return user

@pytest.fixture
def pro_user(db_session):
    """Create a user with Pro plan"""
    user = User(
        id=uuid4(),
        clerk_id="clerk_pro_user_789",
        email="pro@example.com",
        name="Pro User",
        plan=PlanType.PRO,
        language="hi"
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    return user

# Workspace Fixtures

@pytest.fixture
def test_workspace(db_session, test_user):
    """Create a test workspace"""
    workspace = Workspace(
        id=uuid4(),
        user_id=test_user.id,
        name="Test Workspace"
    )
    db_session.add(workspace)
    db_session.commit()
    db_session.refresh(workspace)
    return workspace

@pytest.fixture
def other_user_workspace(db_session, other_user):
    """Create workspace for other user (permission tests)"""
    workspace = Workspace(
        id=uuid4(),
        user_id=other_user.id,
        name="Other Workspace"
    )
    db_session.add(workspace)
    db_session.commit()
    db_session.refresh(workspace)
    return workspace

# Folder Fixtures

@pytest.fixture
def test_folder(db_session, test_workspace):
    """Create a test folder"""
    folder = Folder(
        id=uuid4(),
        workspace_id=test_workspace.id,
        name="Invoices",
        parent_id=None
    )
    db_session.add(folder)
    db_session.commit()
    db_session.refresh(folder)
    return folder

@pytest.fixture
def test_subfolder(db_session, test_folder):
    """Create a subfolder"""
    subfolder = Folder(
        id=uuid4(),
        workspace_id=test_folder.workspace_id,
        name="2024",
        parent_id=test_folder.id
    )
    db_session.add(subfolder)
    db_session.commit()
    db_session.refresh(subfolder)
    return subfolder

# File Fixtures

@pytest.fixture
def test_file(db_session, test_folder):
    """Create a test file"""
    file = File(
        id=uuid4(),
        folder_id=test_folder.id,
        name="invoice_march.pdf",
        s3_key=f"users/{test_folder.workspace.user_id}/files/test.pdf",
        file_type="pdf",
        size_bytes=245678,
        vector_status=VectorStatus.READY
    )
    db_session.add(file)
    db_session.commit()
    db_session.refresh(file)
    return file

@pytest.fixture
def pending_file(db_session, test_folder):
    """Create a file with pending vectorization"""
    file = File(
        id=uuid4(),
        folder_id=test_folder.id,
        name="pending.pdf",
        s3_key="users/test/pending.pdf",
        file_type="pdf",
        size_bytes=100000,
        vector_status=VectorStatus.PENDING
    )
    db_session.add(file)
    db_session.commit()
    db_session.refresh(file)
    return file

@pytest.fixture
def test_workspace_with_files(db_session, test_user):
    """Create workspace with folders and files"""
    workspace = Workspace(id=uuid4(), user_id=test_user.id, name="WS with Files")
    db_session.add(workspace)
    
    folder1 = Folder(id=uuid4(), workspace_id=workspace.id, name="Folder1")
    folder2 = Folder(id=uuid4(), workspace_id=workspace.id, name="Folder2")
    db_session.add_all([folder1, folder2])
    
    file1 = File(
        id=uuid4(), folder_id=folder1.id, name="file1.pdf",
        s3_key="key1", file_type="pdf", size_bytes=1000
    )
    file2 = File(
        id=uuid4(), folder_id=folder1.id, name="file2.pdf",
        s3_key="key2", file_type="pdf", size_bytes=2000
    )
    file3 = File(
        id=uuid4(), folder_id=folder2.id, name="file3.pdf",
        s3_key="key3", file_type="pdf", size_bytes=3000
    )
    db_session.add_all([file1, file2, file3])
    
    db_session.commit()
    db_session.refresh(workspace)
    return workspace

# Agent Fixtures

@pytest.fixture
def test_agent(db_session, test_workspace):
    """Create a test agent"""
    agent = Agent(
        id=uuid4(),
        workspace_id=test_workspace.id,
        name="PDF Analyzer",
        avatar="📄",
        system_prompt="You are a PDF analysis assistant.",
        language="en"
    )
    db_session.add(agent)
    db_session.commit()
    db_session.refresh(agent)
    return agent

@pytest.fixture
def test_agent_with_folders(db_session, test_agent, test_folder):
    """Create agent with folder access"""
    agent_folder = AgentFolder(
        agent_id=test_agent.id,
        folder_id=test_folder.id
    )
    db_session.add(agent_folder)
    db_session.commit()
    db_session.refresh(test_agent)
    return test_agent

@pytest.fixture
def test_agent_with_tools(db_session, test_agent):
    """Create agent with tools enabled"""
    tools = [
        AgentTool(agent_id=test_agent.id, tool_name="pdf_extract", enabled=True),
        AgentTool(agent_id=test_agent.id, tool_name="summarize", enabled=True),
    ]
    db_session.add_all(tools)
    db_session.commit()
    db_session.refresh(test_agent)
    return test_agent

# Integration Fixtures

@pytest.fixture
def test_integration(db_session, test_user):
    """Create a test integration (Google Calendar)"""
    integration = Integration(
        id=uuid4(),
        user_id=test_user.id,
        type=IntegrationType.GOOGLE_CALENDAR,
        name="My Calendar",
        config="encrypted_config_here",
        status="active"
    )
    db_session.add(integration)
    db_session.commit()
    db_session.refresh(integration)
    return integration

# Mock External Services

@pytest.fixture
def mock_s3():
    """Mock AWS S3 client"""
    mock = Mock()
    mock.upload_fileobj.return_value = None
    mock.delete_object.return_value = None
    mock.generate_presigned_url.return_value = "https://s3.example.com/presigned"
    return mock

@pytest.fixture
def mock_qdrant():
    """Mock Qdrant client"""
    mock = Mock()
    mock.create_collection.return_value = None
    mock.upsert.return_value = None
    mock.search.return_value = []
    mock.delete.return_value = None
    return mock

@pytest.fixture
def mock_bedrock():
    """Mock AWS Bedrock client"""
    mock = AsyncMock()
    mock.embed_text.return_value = [0.1] * 1024
    mock.embed_texts.return_value = [[0.1] * 1024]
    
    async def mock_stream():
        yield {"type": "content", "data": "Mock response"}
        yield {"type": "done", "data": {}}
    
    mock.stream_chat.return_value = mock_stream()
    return mock

# Helpers

def async_gen(items):
    """Helper to create async generator for mocking"""
    async def _gen():
        for item in items:
            yield item
    return _gen()

def parse_sse_chunks(response):
    """Parse Server-Sent Events chunks"""
    chunks = []
    for line in response.iter_lines():
        if line.startswith("data: "):
            data = json.loads(line[6:])
            chunks.append(data)
    return chunks

def create_test_jwt(clerk_id: str) -> str:
    """Create a mock JWT token for testing"""
    # Simplified - actual implementation would use PyJWT
    import base64
    payload = {"sub": clerk_id, "exp": 9999999999}
    return base64.b64encode(json.dumps(payload).encode()).decode()
```

---

## 3. Frontend Testing

### 3.1 Unit Tests (Components)

#### Component Testing with React Testing Library

```typescript
// File: frontend/tests/components/AgentCard.test.tsx

import { render, screen, fireEvent } from '@testing-library/react';
import { AgentCard } from '@/components/agents/AgentCard';

describe('AgentCard', () => {
  const mockAgent = {
    id: 'agent-123',
    name: 'PDF Analyzer',
    avatar: '📄',
    description: 'Analyze PDF documents',
    messageCount: 42,
    lastUsed: new Date('2026-02-10'),
  };

  it('should render agent information', () => {
    // Arrange & Act
    render(<AgentCard agent={mockAgent} />);

    // Assert
    expect(screen.getByText('PDF Analyzer')).toBeInTheDocument();
    expect(screen.getByText('Analyze PDF documents')).toBeInTheDocument();
    expect(screen.getByText('📄')).toBeInTheDocument();
  });

  it('should call onClick when card is clicked', () => {
    // Arrange
    const handleClick = jest.fn();
    render(<AgentCard agent={mockAgent} onClick={handleClick} />);

    // Act
    fireEvent.click(screen.getByRole('button', { name: /pdf analyzer/i }));

    // Assert
    expect(handleClick).toHaveBeenCalledTimes(1);
  });

  it('should show message count badge', () => {
    // Arrange & Act
    render(<AgentCard agent={mockAgent} />);

    // Assert
    expect(screen.getByText('42 messages')).toBeInTheDocument();
  });

  it('should format last used date', () => {
    // Arrange & Act
    render(<AgentCard agent={mockAgent} />);

    // Assert
    expect(screen.getByText(/Last used 2 days ago/i)).toBeInTheDocument();
  });

  it('should render actions when provided', () => {
    // Arrange
    const actions = (
      <>
        <button>Edit</button>
        <button>Delete</button>
      </>
    );

    // Act
    render(<AgentCard agent={mockAgent} actions={actions} />);

    // Assert
    expect(screen.getByRole('button', { name: /edit/i })).toBeInTheDocument();
    expect(screen.getByRole('button', { name: /delete/i })).toBeInTheDocument();
  });

  it('should apply hover styles', () => {
    // Arrange
    render(<AgentCard agent={mockAgent} onClick={() => {}} />);
    const card = screen.getByRole('button');

    // Assert
    expect(card).toHaveClass('hover:shadow-md');
  });
});
```

#### Form Component Tests

```typescript
// File: frontend/tests/components/AgentBuilder.test.tsx

import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { AgentBuilder } from '@/components/agents/AgentBuilder';

describe('AgentBuilder', () => {
  const mockFolders = [
    { id: 'folder-1', name: 'Invoices', fileCount: 5 },
    { id: 'folder-2', name: 'Reports', fileCount: 12 },
  ];

  const mockTools = [
    { id: 'pdf_extract', name: 'PDF Extract', description: 'Extract PDF content' },
    { id: 'summarize', name: 'Summarize', description: 'Summarize text' },
  ];

  it('should render all form sections', () => {
    // Act
    render(
      <AgentBuilder
        folders={mockFolders}
        tools={mockTools}
        onSave={jest.fn()}
        onCancel={jest.fn()}
      />
    );

    // Assert
    expect(screen.getByLabelText(/agent name/i)).toBeInTheDocument();
    expect(screen.getByLabelText(/avatar/i)).toBeInTheDocument();
    expect(screen.getByLabelText(/system prompt/i)).toBeInTheDocument();
    expect(screen.getByText(/knowledge folders/i)).toBeInTheDocument();
    expect(screen.getByText(/tools/i)).toBeInTheDocument();
  });

  it('should validate required fields', async () => {
    // Arrange
    const handleSave = jest.fn();
    render(<AgentBuilder folders={[]} tools={[]} onSave={handleSave} onCancel={jest.fn()} />);

    // Act
    fireEvent.click(screen.getByRole('button', { name: /save/i }));

    // Assert
    await waitFor(() => {
      expect(screen.getByText(/name is required/i)).toBeInTheDocument();
    });
    expect(handleSave).not.toHaveBeenCalled();
  });

  it('should call onSave with form data when valid', async () => {
    // Arrange
    const handleSave = jest.fn();
    const user = userEvent.setup();
    render(
      <AgentBuilder
        folders={mockFolders}
        tools={mockTools}
        onSave={handleSave}
        onCancel={jest.fn()}
      />
    );

    // Act - Fill form
    await user.type(screen.getByLabelText(/agent name/i), 'Finance Assistant');
    await user.type(
      screen.getByLabelText(/system prompt/i),
      'You are a finance helper.'
    );

    // Select folders
    await user.click(screen.getByRole('button', { name: /select folders/i }));
    await user.click(screen.getByText('Invoices'));

    // Enable tools
    await user.click(screen.getByLabelText(/pdf extract/i));

    // Submit
    await user.click(screen.getByRole('button', { name: /save/i }));

    // Assert
    await waitFor(() => {
      expect(handleSave).toHaveBeenCalledWith({
        name: 'Finance Assistant',
        avatar: expect.any(String),
        systemPrompt: 'You are a finance helper.',
        language: 'en',
        folderIds: ['folder-1'],
        toolIds: ['pdf_extract'],
        integrationIds: [],
      });
    });
  });

  it('should pre-fill form when editing existing agent', () => {
    // Arrange
    const existingAgent = {
      id: 'agent-123',
      name: 'PDF Analyzer',
      avatar: '📄',
      systemPrompt: 'Existing prompt',
      language: 'en',
      folderIds: ['folder-1'],
      toolIds: ['pdf_extract'],
      integrationIds: [],
    };

    // Act
    render(
      <AgentBuilder
        agent={existingAgent}
        folders={mockFolders}
        tools={mockTools}
        onSave={jest.fn()}
        onCancel={jest.fn()}
      />
    );

    // Assert
    expect(screen.getByDisplayValue('PDF Analyzer')).toBeInTheDocument();
    expect(screen.getByDisplayValue('Existing prompt')).toBeInTheDocument();
    expect(screen.getByText('📄')).toBeInTheDocument();
  });

  it('should call onCancel when cancel button clicked', async () => {
    // Arrange
    const handleCancel = jest.fn();
    render(<AgentBuilder folders={[]} tools={[]} onSave={jest.fn()} onCancel={handleCancel} />);

    // Act
    fireEvent.click(screen.getByRole('button', { name: /cancel/i }));

    // Assert
    expect(handleCancel).toHaveBeenCalled();
  });
});
```

### 3.2 Custom Hook Tests

```typescript
// File: frontend/tests/hooks/useChat.test.ts

import { renderHook, act, waitFor } from '@testing-library/react';
import { useChat } from '@/hooks/useChat';
import { mockApiClient } from '../mocks/api';

jest.mock('@/lib/api', () => ({
  apiClient: mockApiClient,
}));

describe('useChat', () => {
  beforeEach(() => {
    jest.clearAllMocks();
  });

  it('should initialize with empty messages', () => {
    // Act
    const { result } = renderHook(() => useChat({ sessionId: 'session-123' }));

    // Assert
    expect(result.current.messages).toEqual([]);
    expect(result.current.loading).toBe(false);
    expect(result.current.streaming).toBe(false);
  });

  it('should fetch message history on mount', async () => {
    // Arrange
    const mockMessages = [
      { id: 'msg-1', role: 'user', content: 'Hello', timestamp: new Date() },
      { id: 'msg-2', role: 'assistant', content: 'Hi there!', timestamp: new Date() },
    ];
    mockApiClient.get.mockResolvedValue({ data: { messages: mockMessages } });

    // Act
    const { result } = renderHook(() => useChat({ sessionId: 'session-123' }));

    // Assert
    await waitFor(() => {
      expect(result.current.messages).toEqual(mockMessages);
    });
    expect(mockApiClient.get).toHaveBeenCalledWith('/api/chat/sessions/session-123');
  });

  it('should send message and update state', async () => {
    // Arrange
    const { result } = renderHook(() => useChat({ sessionId: 'session-123' }));
    
    mockApiClient.post.mockImplementation(() => {
      return new Promise((resolve) => {
        setTimeout(() => {
          resolve({
            data: {
              id: 'msg-3',
              role: 'assistant',
              content: 'Response',
              timestamp: new Date(),
            },
          });
        }, 100);
      });
    });

    // Act
    await act(async () => {
      await result.current.sendMessage('Test message');
    });

    // Assert
    await waitFor(() => {
      expect(result.current.messages).toHaveLength(2); // User + assistant
      expect(result.current.messages[0].content).toBe('Test message');
      expect(result.current.messages[1].content).toBe('Response');
    });
  });

  it('should handle streaming responses', async () => {
    // Arrange
    const { result } = renderHook(() => useChat({ sessionId: 'session-123', streaming: true }));
    
    // Mock SSE stream
    const mockStream = {
      async *[Symbol.asyncIterator]() {
        yield { type: 'content', data: 'Hello' };
        yield { type: 'content', data: ' world' };
        yield { type: 'done', data: {} };
      },
    };
    mockApiClient.stream.mockResolvedValue(mockStream);

    // Act
    await act(async () => {
      await result.current.sendMessage('Test');
    });

    // Assert
    await waitFor(() => {
      expect(result.current.streaming).toBe(false);
      const lastMessage = result.current.messages[result.current.messages.length - 1];
      expect(lastMessage.content).toBe('Hello world');
    });
  });

  it('should handle errors gracefully', async () => {
    // Arrange
    const { result } = renderHook(() => useChat({ sessionId: 'session-123' }));
    mockApiClient.post.mockRejectedValue(new Error('Network error'));

    // Act
    await act(async () => {
      await result.current.sendMessage('Test');
    });

    // Assert
    await waitFor(() => {
      expect(result.current.error).toBe('Failed to send message');
      expect(result.current.loading).toBe(false);
    });
  });
});
```

### 3.3 Integration Tests (API Mocking with MSW)

```typescript
// File: frontend/tests/mocks/handlers.ts

import { rest } from 'msw';

export const handlers = [
  // Workspaces
  rest.get('/api/workspaces', (req, res, ctx) => {
    return res(
      ctx.status(200),
      ctx.json([
        { id: 'ws-1', name: 'My Business', created_at: '2026-02-01T10:00:00Z' },
        { id: 'ws-2', name: 'Personal', created_at: '2026-02-05T10:00:00Z' },
      ])
    );
  }),

  rest.post('/api/workspaces', async (req, res, ctx) => {
    const body = await req.json();
    return res(
      ctx.status(201),
      ctx.json({
        id: 'ws-new',
        name: body.name,
        created_at: new Date().toISOString(),
      })
    );
  }),

  // Agents
  rest.get('/api/agents', (req, res, ctx) => {
    return res(
      ctx.status(200),
      ctx.json([
        {
          id: 'agent-1',
          name: 'PDF Analyzer',
          avatar: '📄',
          description: 'Analyze PDFs',
          messageCount: 42,
        },
      ])
    );
  }),

  rest.post('/api/agents', async (req, res, ctx) => {
    const body = await req.json();
    return res(
      ctx.status(201),
      ctx.json({
        id: 'agent-new',
        ...body,
        created_at: new Date().toISOString(),
      })
    );
  }),

  // Chat
  rest.post('/api/chat/general', (req, res, ctx) => {
    return res(
      ctx.status(200),
      ctx.json({
        id: 'msg-1',
        role: 'assistant',
        content: 'Mock response',
        timestamp: new Date().toISOString(),
      })
    );
  }),

  // Files
  rest.post('/api/folders/:folderId/files', async (req, res, ctx) => {
    return res(
      ctx.status(201),
      ctx.json([
        {
          id: 'file-new',
          name: 'uploaded.pdf',
          size_bytes: 100000,
          vector_status: 'pending',
        },
      ])
    );
  }),
];
```

```typescript
// File: frontend/tests/pages/agents.test.tsx

import { render, screen, waitFor } from '@testing-library/react';
import { server } from '../mocks/server';
import { rest } from 'msw';
import AgentsPage from '@/app/agents/page';

describe('Agents Page', () => {
  it('should render agent list', async () => {
    // Act
    render(<AgentsPage />);

    // Assert
    await waitFor(() => {
      expect(screen.getByText('PDF Analyzer')).toBeInTheDocument();
      expect(screen.getByText('Analyze PDFs')).toBeInTheDocument();
    });
  });

  it('should show loading state initially', () => {
    // Act
    render(<AgentsPage />);

    // Assert
    expect(screen.getByTestId('loading-spinner')).toBeInTheDocument();
  });

  it('should handle API errors', async () => {
    // Arrange - Override handler to return error
    server.use(
      rest.get('/api/agents', (req, res, ctx) => {
        return res(ctx.status(500), ctx.json({ error: 'Server error' }));
      })
    );

    // Act
    render(<AgentsPage />);

    // Assert
    await waitFor(() => {
      expect(screen.getByText(/failed to load agents/i)).toBeInTheDocument();
    });
  });

  it('should filter agents by search query', async () => {
    // Arrange
    render(<AgentsPage />);
    await waitFor(() => screen.getByText('PDF Analyzer'));

    // Act
    const searchInput = screen.getByPlaceholderText(/search agents/i);
    fireEvent.change(searchInput, { target: { value: 'PDF' } });

    // Assert
    expect(screen.getByText('PDF Analyzer')).toBeInTheDocument();
    // Other agents should be filtered out (if any)
  });

  it('should navigate to agent details on click', async () => {
    // Arrange
    const mockPush = jest.fn();
    jest.mock('next/navigation', () => ({
      useRouter: () => ({ push: mockPush }),
    }));

    render(<AgentsPage />);
    await waitFor(() => screen.getByText('PDF Analyzer'));

    // Act
    fireEvent.click(screen.getByText('PDF Analyzer'));

    // Assert
    expect(mockPush).toHaveBeenCalledWith('/agents/agent-1');
  });
});
```

### 3.4 E2E Tests (Playwright)

```typescript
// File: frontend/tests/e2e/auth.spec.ts

import { test, expect } from '@playwright/test';

test.describe('Authentication', () => {
  test('should allow user to sign up', async ({ page }) => {
    // Navigate to signup page
    await page.goto('/signup');

    // Fill signup form (Clerk UI)
    await page.fill('input[name="emailAddress"]', 'newuser@example.com');
    await page.fill('input[name="password"]', 'SecurePassword123!');
    await page.click('button:has-text("Continue")');

    // Wait for verification code (in test mode, skip)
    // In real E2E, you'd use a test email service

    // Should redirect to onboarding
    await expect(page).toHaveURL('/onboarding/welcome');
    await expect(page.locator('h1')).toContainText('Welcome');
  });

  test('should allow user to log in', async ({ page }) => {
    // Navigate to login page
    await page.goto('/login');

    // Fill login form
    await page.fill('input[name="identifier"]', 'test@example.com');
    await page.fill('input[name="password"]', 'TestPassword123!');
    await page.click('button:has-text("Continue")');

    // Should redirect to dashboard
    await expect(page).toHaveURL('/dashboard');
    await expect(page.locator('h1')).toContainText('Dashboard');
  });

  test('should show error for invalid credentials', async ({ page }) => {
    // Navigate to login
    await page.goto('/login');

    // Fill with wrong password
    await page.fill('input[name="identifier"]', 'test@example.com');
    await page.fill('input[name="password"]', 'WrongPassword');
    await page.click('button:has-text("Continue")');

    // Should show error
    await expect(page.locator('.error-message')).toContainText('Invalid credentials');
  });
});
```

```typescript
// File: frontend/tests/e2e/workspace-flow.spec.ts

import { test, expect } from '@playwright/test';

test.describe('Workspace and File Upload Flow', () => {
  test.beforeEach(async ({ page }) => {
    // Login first
    await page.goto('/login');
    await page.fill('input[name="identifier"]', 'test@example.com');
    await page.fill('input[name="password"]', 'TestPassword123!');
    await page.click('button:has-text("Continue")');
    await expect(page).toHaveURL('/dashboard');
  });

  test('should create workspace and upload file', async ({ page }) => {
    // Step 1: Create workspace
    await page.goto('/dashboard');
    await page.click('button:has-text("New Workspace")');
    
    await page.fill('input[name="name"]', 'E2E Test Workspace');
    await page.click('button:has-text("Create")');

    await expect(page.locator('.success-toast')).toContainText('Workspace created');

    // Step 2: Navigate to files
    await page.click('a:has-text("Files")');
    await expect(page).toHaveURL(/\/files/);

    // Step 3: Create folder
    await page.click('button:has-text("New Folder")');
    await page.fill('input[name="folderName"]', 'Test Documents');
    await page.click('button:has-text("Create Folder")');

    await expect(page.locator('text=Test Documents')).toBeVisible();

    // Step 4: Upload file
    await page.click('text=Test Documents'); // Open folder
    await page.click('button:has-text("Upload")');

    // Upload a test file
    const fileInput = await page.locator('input[type="file"]');
    await fileInput.setInputFiles('./tests/fixtures/test-document.pdf');

    await page.click('button:has-text("Upload Files")');

    // Wait for upload
    await expect(page.locator('.upload-progress')).toBeVisible();
    await expect(page.locator('.upload-progress')).not.toBeVisible({ timeout: 10000 });

    // Verify file appears
    await expect(page.locator('text=test-document.pdf')).toBeVisible();

    // Verify vector status
    await expect(page.locator('[data-testid="vector-status"]')).toContainText('Processing');
  });
});
```

```typescript
// File: frontend/tests/e2e/agent-creation.spec.ts

import { test, expect } from '@playwright/test';

test.describe('Create Custom Agent', () => {
  test.beforeEach(async ({ page }) => {
    // Login
    await page.goto('/login');
    await page.fill('input[name="identifier"]', 'test@example.com');
    await page.fill('input[name="password"]', 'TestPassword123!');
    await page.click('button:has-text("Continue")');
  });

  test('should create custom agent with folders and tools', async ({ page }) => {
    // Step 1: Navigate to agents
    await page.goto('/agents');
    await page.click('button:has-text("Create Agent")');

    // Step 2: Fill basic info
    await page.fill('input[name="name"]', 'Finance Assistant');
    await page.click('button[aria-label="Select emoji"]');
    await page.click('button:has-text("💰")'); // Select emoji

    // Step 3: Set system prompt
    await page.fill(
      'textarea[name="systemPrompt"]',
      'You are a finance assistant. Help analyze invoices and expenses.'
    );

    // Step 4: Select language
    await page.selectOption('select[name="language"]', 'en');

    // Step 5: Select folders
    await page.click('button:has-text("Select Folders")');
    await page.click('input[type="checkbox"][value="folder-invoices"]');
    await page.click('input[type="checkbox"][value="folder-reports"]');
    await page.click('button:has-text("Done")');

    // Step 6: Enable tools
    await page.click('input[type="checkbox"][name="tool-pdf_extract"]');
    await page.click('input[type="checkbox"][name="tool-csv_parse"]');
    await page.click('input[type="checkbox"][name="tool-summarize"]');

    // Step 7: Save agent
    await page.click('button:has-text("Save Agent")');

    // Assert: Success message and redirect
    await expect(page.locator('.success-toast')).toContainText('Agent created');
    await expect(page).toHaveURL(/\/agents\/[a-f0-9-]+$/);

    // Verify agent details page
    await expect(page.locator('h1')).toContainText('Finance Assistant');
    await expect(page.locator('text=💰')).toBeVisible();
    await expect(page.locator('text=2 folders')).toBeVisible();
    await expect(page.locator('text=3 tools')).toBeVisible();
  });
});
```

```typescript
// File: frontend/tests/e2e/chat-with-agent.spec.ts

import { test, expect } from '@playwright/test';

test.describe('Chat with Agent', () => {
  test.beforeEach(async ({ page }) => {
    // Login
    await page.goto('/login');
    await page.fill('input[name="identifier"]', 'test@example.com');
    await page.fill('input[name="password"]', 'TestPassword123!');
    await page.click('button:has-text("Continue")');
  });

  test('should chat with agent and see RAG sources', async ({ page }) => {
    // Step 1: Navigate to agent
    await page.goto('/agents');
    await page.click('text=Finance Assistant'); // Click agent card

    // Step 2: Open chat tab
    await page.click('button:has-text("Chat")');

    // Step 3: Send message
    const chatInput = page.locator('textarea[placeholder*="Type a message"]');
    await chatInput.fill('What is the total amount in the March invoice?');
    await page.click('button[aria-label="Send message"]');

    // Step 4: Wait for response
    await expect(page.locator('.typing-indicator')).toBeVisible();
    await expect(page.locator('.typing-indicator')).not.toBeVisible({ timeout: 15000 });

    // Step 5: Verify response appears
    const assistantMessage = page.locator('[data-role="assistant"]').last();
    await expect(assistantMessage).toContainText('total', { ignoreCase: true });

    // Step 6: Verify RAG sources shown
    await expect(page.locator('.source-citation')).toBeVisible();
    await expect(page.locator('.source-citation')).toContainText('invoice_march.pdf');

    // Step 7: Click on source to preview
    await page.click('.source-citation');
    await expect(page.locator('.file-preview-modal')).toBeVisible();
    await expect(page.locator('.file-preview-modal h2')).toContainText('invoice_march.pdf');
  });

  test('should show tool execution', async ({ page }) => {
    // Navigate to agent chat
    await page.goto('/agents/finance-assistant/chat');

    // Send message that triggers tool
    await page.fill('textarea[placeholder*="message"]', 'Extract text from the invoice');
    await page.click('button[aria-label="Send"]');

    // Wait for tool execution indicator
    await expect(page.locator('.tool-execution')).toBeVisible();
    await expect(page.locator('.tool-execution')).toContainText('Extracting PDF');

    // Wait for completion
    await expect(page.locator('.tool-execution .status-success')).toBeVisible({ timeout: 10000 });

    // Verify response includes extracted text
    const response = page.locator('[data-role="assistant"]').last();
    await expect(response).toContainText('extracted', { ignoreCase: true });
  });

  test('should handle multi-turn conversation', async ({ page }) => {
    await page.goto('/agents/finance-assistant/chat');

    // Turn 1
    await page.fill('textarea', 'How many invoices do I have?');
    await page.click('button[aria-label="Send"]');
    await expect(page.locator('[data-role="assistant"]').last()).toContainText('invoices');

    // Turn 2 (follow-up)
    await page.fill('textarea', 'What is the total of all of them?');
    await page.click('button[aria-label="Send"]');
    await expect(page.locator('[data-role="assistant"]').last()).toContainText('total');

    // Turn 3
    await page.fill('textarea', 'Which one is the largest?');
    await page.click('button[aria-label="Send"]');
    await expect(page.locator('[data-role="assistant"]').last()).toContainText('largest');

    // Verify conversation history shows all turns
    const messages = page.locator('.message-bubble');
    await expect(messages).toHaveCount(6); // 3 user + 3 assistant
  });
});
```

```typescript
// File: frontend/tests/e2e/integration-connect.spec.ts

import { test, expect } from '@playwright/test';

test.describe('Connect Integration', () => {
  test.beforeEach(async ({ page }) => {
    // Login
    await page.goto('/login');
    await page.fill('input[name="identifier"]', 'test@example.com');
    await page.fill('input[name="password"]', 'TestPassword123!');
    await page.click('button:has-text("Continue")');
  });

  test('should connect Google Calendar via OAuth', async ({ page, context }) => {
    // Step 1: Navigate to integrations
    await page.goto('/integrations');
    await page.click('button:has-text("Add Integration")');

    // Step 2: Select Google Calendar
    await page.click('button:has-text("Google Calendar")');

    // Step 3: Click Connect (opens OAuth popup)
    const [popup] = await Promise.all([
      context.waitForEvent('page'),
      page.click('button:has-text("Connect with Google")'),
    ]);

    // Step 4: Handle OAuth flow (mock in test)
    // In real test, use Google OAuth test credentials
    await popup.waitForLoadState();
    await popup.fill('input[type="email"]', 'test@gmail.com');
    await popup.click('button:has-text("Next")');
    await popup.fill('input[type="password"]', 'password');
    await popup.click('button:has-text("Next")');

    // Grant permissions
    await popup.click('button:has-text("Allow")');

    // Step 5: Popup closes, wait for success
    await popup.waitForEvent('close');

    // Step 6: Verify integration appears
    await expect(page.locator('.success-toast')).toContainText('Connected');
    await expect(page.locator('text=My Google Calendar')).toBeVisible();
    await expect(page.locator('[data-status="active"]')).toBeVisible();
  });

  test('should test integration connection', async ({ page }) => {
    // Arrange: Integration already connected
    await page.goto('/integrations');
    await page.click('text=My Google Calendar');

    // Act: Click test button
    await page.click('button:has-text("Test Connection")');

    // Assert: Shows loading then success
    await expect(page.locator('.test-loading')).toBeVisible();
    await expect(page.locator('.test-success')).toBeVisible({ timeout: 5000 });
    await expect(page.locator('.test-success')).toContainText('Connection successful');
  });
});
```

---

## 4. Test Data

### 4.1 Seed Data for Tests

```python
# File: backend/tests/seed_data.py

"""Test data factories for consistent test data generation"""

from factory import Factory, Faker, SubFactory, LazyAttribute
from factory.alchemy import SQLAlchemyModelFactory
from app.models.user import User, PlanType
from app.models.workspace import Workspace
from app.models.folder import Folder
from app.models.file import File, VectorStatus
from app.models.agent import Agent

class UserFactory(SQLAlchemyModelFactory):
    class Meta:
        model = User
        sqlalchemy_session_persistence = 'commit'
    
    clerk_id = Faker('uuid4')
    email = Faker('email')
    name = Faker('name')
    plan = PlanType.FREE
    language = 'en'

class WorkspaceFactory(SQLAlchemyModelFactory):
    class Meta:
        model = Workspace
        sqlalchemy_session_persistence = 'commit'
    
    name = Faker('company')
    user = SubFactory(UserFactory)

class FolderFactory(SQLAlchemyModelFactory):
    class Meta:
        model = Folder
        sqlalchemy_session_persistence = 'commit'
    
    name = Faker('word')
    workspace = SubFactory(WorkspaceFactory)
    parent_id = None

class FileFactory(SQLAlchemyModelFactory):
    class Meta:
        model = File
        sqlalchemy_session_persistence = 'commit'
    
    name = Faker('file_name', extension='pdf')
    s3_key = LazyAttribute(lambda o: f"users/{o.folder.workspace.user_id}/files/{o.name}")
    file_type = 'pdf'
    size_bytes = Faker('random_int', min=1000, max=1000000)
    vector_status = VectorStatus.READY
    folder = SubFactory(FolderFactory)

class AgentFactory(SQLAlchemyModelFactory):
    class Meta:
        model = Agent
        sqlalchemy_session_persistence = 'commit'
    
    name = Faker('catch_phrase')
    avatar = '🤖'
    system_prompt = Faker('text', max_nb_chars=200)
    language = 'en'
    workspace = SubFactory(WorkspaceFactory)

# Usage in tests:
# user = UserFactory(plan=PlanType.PRO)
# workspace = WorkspaceFactory(user=user, name="My Workspace")
# file = FileFactory(folder__workspace=workspace)
```

### 4.2 Test Fixtures (Frontend)

```typescript
// File: frontend/tests/fixtures/agents.ts

export const mockAgents = [
  {
    id: 'agent-1',
    name: 'PDF Analyzer',
    avatar: '📄',
    description: 'Analyze and extract data from PDF documents',
    systemPrompt: 'You are a PDF analysis assistant.',
    language: 'en',
    folderIds: ['folder-1', 'folder-2'],
    toolIds: ['pdf_extract', 'summarize'],
    integrationIds: [],
    messageCount: 42,
    lastUsed: new Date('2026-02-10T14:30:00Z'),
    createdAt: new Date('2026-01-15T10:00:00Z'),
  },
  {
    id: 'agent-2',
    name: 'Hindi Assistant',
    avatar: '🗣️',
    description: 'Chat in Hindi and translate',
    systemPrompt: 'आप एक सहायक हैं।',
    language: 'hi',
    folderIds: [],
    toolIds: ['translate', 'web_search'],
    integrationIds: [],
    messageCount: 18,
    lastUsed: new Date('2026-02-11T09:15:00Z'),
    createdAt: new Date('2026-01-20T11:00:00Z'),
  },
];

export const mockAgentTemplates = [
  {
    templateId: 'template-pdf',
    name: 'PDF Analyzer',
    avatar: '📄',
    description: 'Extract, summarize, and analyze PDF documents',
    category: 'productivity',
    defaultSystemPrompt: 'You are a PDF analysis assistant...',
    defaultTools: ['pdf_extract', 'summarize'],
    isPro: false,
  },
  {
    templateId: 'template-finance',
    name: 'Finance Helper',
    avatar: '💰',
    description: 'Analyze expenses and invoices',
    category: 'finance',
    defaultSystemPrompt: 'You are a finance assistant...',
    defaultTools: ['pdf_extract', 'csv_parse', 'calculate'],
    isPro: true,
  },
];
```

```typescript
// File: frontend/tests/fixtures/files.ts

export const mockFiles = [
  {
    id: 'file-1',
    name: 'invoice_march.pdf',
    folderId: 'folder-1',
    fileType: 'pdf',
    sizeBytes: 245678,
    vectorStatus: 'ready',
    createdAt: new Date('2026-02-01T10:00:00Z'),
    s3Key: 'users/user-1/files/file-1.pdf',
  },
  {
    id: 'file-2',
    name: 'report.docx',
    folderId: 'folder-1',
    fileType: 'docx',
    sizeBytes: 123456,
    vectorStatus: 'processing',
    createdAt: new Date('2026-02-05T15:30:00Z'),
    s3Key: 'users/user-1/files/file-2.docx',
  },
  {
    id: 'file-3',
    name: 'data.csv',
    folderId: 'folder-2',
    fileType: 'csv',
    sizeBytes: 89012,
    vectorStatus: 'ready',
    createdAt: new Date('2026-02-08T11:20:00Z'),
    s3Key: 'users/user-1/files/file-3.csv',
  },
];

export const mockFolders = [
  {
    id: 'folder-1',
    name: 'Invoices',
    workspaceId: 'workspace-1',
    parentId: null,
    fileCount: 2,
    createdAt: new Date('2026-01-15T10:00:00Z'),
  },
  {
    id: 'folder-2',
    name: 'Reports',
    workspaceId: 'workspace-1',
    parentId: null,
    fileCount: 1,
    createdAt: new Date('2026-01-20T10:00:00Z'),
  },
  {
    id: 'folder-3',
    name: '2024',
    workspaceId: 'workspace-1',
    parentId: 'folder-1',
    fileCount: 0,
    createdAt: new Date('2026-01-25T10:00:00Z'),
  },
];
```

---

## 5. CI Integration

### 5.1 GitHub Actions Workflow

```yaml
# File: .github/workflows/test.yml

name: Test Suite

on:
  pull_request:
    branches: [main, develop]
  push:
    branches: [main, develop]

jobs:
  backend-tests:
    name: Backend Tests
    runs-on: ubuntu-latest
    
    services:
      postgres:
        image: postgres:15
        env:
          POSTGRES_USER: test
          POSTGRES_PASSWORD: test
          POSTGRES_DB: happen_test
        options: >-
          --health-cmd pg_isready
          --health-interval 10s
          --health-timeout 5s
          --health-retries 5
        ports:
          - 5432:5432
    
    steps:
      - uses: actions/checkout@v3
      
      - name: Set up Python
        uses: actions/setup-python@v4
        with:
          python-version: '3.11'
      
      - name: Cache dependencies
        uses: actions/cache@v3
        with:
          path: ~/.cache/pip
          key: ${{ runner.os }}-pip-${{ hashFiles('backend/requirements.txt') }}
      
      - name: Install dependencies
        working-directory: backend
        run: |
          pip install -r requirements.txt
          pip install -r requirements-dev.txt
      
      - name: Run unit tests
        working-directory: backend
        env:
          DATABASE_URL: postgresql://test:test@localhost:5432/happen_test
        run: |
          pytest tests/ \
            --cov=app \
            --cov-report=xml \
            --cov-report=term \
            --junit-xml=test-results.xml \
            -v
      
      - name: Upload coverage to Codecov
        uses: codecov/codecov-action@v3
        with:
          file: ./backend/coverage.xml
          flags: backend
          fail_ci_if_error: true
      
      - name: Check coverage threshold
        working-directory: backend
        run: |
          coverage report --fail-under=80

  frontend-tests:
    name: Frontend Tests
    runs-on: ubuntu-latest
    
    steps:
      - uses: actions/checkout@v3
      
      - name: Set up Node.js
        uses: actions/setup-node@v3
        with:
          node-version: '20'
          cache: 'npm'
          cache-dependency-path: frontend/package-lock.json
      
      - name: Install dependencies
        working-directory: frontend
        run: npm ci
      
      - name: Run unit tests
        working-directory: frontend
        run: |
          npm run test:ci -- \
            --coverage \
            --coverageReporters=text \
            --coverageReporters=lcov
      
      - name: Upload coverage
        uses: codecov/codecov-action@v3
        with:
          file: ./frontend/coverage/lcov.info
          flags: frontend
          fail_ci_if_error: true
      
      - name: Check coverage threshold
        working-directory: frontend
        run: |
          npm run test:coverage -- --coverageThreshold='{"global":{"lines":70}}'

  e2e-tests:
    name: E2E Tests
    runs-on: ubuntu-latest
    
    steps:
      - uses: actions/checkout@v3
      
      - name: Set up Node.js
        uses: actions/setup-node@v3
        with:
          node-version: '20'
          cache: 'npm'
          cache-dependency-path: frontend/package-lock.json
      
      - name: Install dependencies
        working-directory: frontend
        run: npm ci
      
      - name: Install Playwright browsers
        working-directory: frontend
        run: npx playwright install --with-deps
      
      - name: Run E2E tests
        working-directory: frontend
        run: npm run test:e2e
        env:
          CI: true
      
      - name: Upload Playwright report
        if: always()
        uses: actions/upload-artifact@v3
        with:
          name: playwright-report
          path: frontend/playwright-report/
          retention-days: 7

  lint:
    name: Lint & Type Check
    runs-on: ubuntu-latest
    
    steps:
      - uses: actions/checkout@v3
      
      # Backend linting
      - name: Set up Python
        uses: actions/setup-python@v4
        with:
          python-version: '3.11'
      
      - name: Install backend dependencies
        working-directory: backend
        run: |
          pip install ruff mypy
          pip install -r requirements.txt
      
      - name: Run Ruff (Python linter)
        working-directory: backend
        run: ruff check app/ tests/
      
      - name: Run MyPy (type checker)
        working-directory: backend
        run: mypy app/
      
      # Frontend linting
      - name: Set up Node.js
        uses: actions/setup-node@v3
        with:
          node-version: '20'
      
      - name: Install frontend dependencies
        working-directory: frontend
        run: npm ci
      
      - name: Run ESLint
        working-directory: frontend
        run: npm run lint
      
      - name: Run TypeScript type check
        working-directory: frontend
        run: npm run type-check

  security-scan:
    name: Security Scan
    runs-on: ubuntu-latest
    
    steps:
      - uses: actions/checkout@v3
      
      - name: Run Trivy vulnerability scanner
        uses: aquasecurity/trivy-action@master
        with:
          scan-type: 'fs'
          scan-ref: '.'
          format: 'sarif'
          output: 'trivy-results.sarif'
      
      - name: Upload Trivy results to GitHub Security
        uses: github/codeql-action/upload-sarif@v2
        with:
          sarif_file: 'trivy-results.sarif'
```

### 5.2 Coverage Reports

**Backend coverage config:**

```ini
# File: backend/.coveragerc

[run]
source = app
omit =
    app/tests/*
    app/alembic/*
    app/__init__.py

[report]
exclude_lines =
    pragma: no cover
    def __repr__
    raise AssertionError
    raise NotImplementedError
    if __name__ == .__main__.:
    if TYPE_CHECKING:
    @abstractmethod

precision = 2
show_missing = True
skip_covered = False

[html]
directory = htmlcov
```

**Frontend coverage config:**

```javascript
// File: frontend/jest.config.js

module.exports = {
  coverageThreshold: {
    global: {
      branches: 70,
      functions: 70,
      lines: 70,
      statements: 70,
    },
  },
  collectCoverageFrom: [
    'app/**/*.{ts,tsx}',
    'components/**/*.{ts,tsx}',
    'lib/**/*.{ts,tsx}',
    'hooks/**/*.{ts,tsx}',
    '!**/*.d.ts',
    '!**/node_modules/**',
    '!**/.next/**',
  ],
};
```

### 5.3 Fail Thresholds

```yaml
# Thresholds that will fail CI if not met:

Backend:
  - Overall coverage: >=80%
  - Services: >=80%
  - API endpoints: >=90%
  - Critical paths: 100%
  - No security vulnerabilities (high/critical)
  - All unit + integration tests pass

Frontend:
  - Overall coverage: >=70%
  - Custom hooks: >=75%
  - Complex components: >=70%
  - E2E critical paths: 100%
  - No linting errors
  - No type errors

E2E:
  - All critical user journeys pass:
    ✓ User signup
    ✓ Create workspace + upload file
    ✓ Create agent
    ✓ Chat with agent
    ✓ Connect integration
```

---

## 6. Testing Checklist

### 6.1 Pre-Release Testing Checklist

```markdown
## Backend Tests
- [ ] All unit tests pass (>= 80% coverage)
- [ ] All integration tests pass
- [ ] Database migrations tested (up + down)
- [ ] External service mocks verified (Bedrock, S3, Qdrant)
- [ ] API endpoint authentication tested
- [ ] Rate limiting tested
- [ ] File upload limits tested (size, type)
- [ ] Vector storage and retrieval tested
- [ ] Tool execution tested (all tools)
- [ ] Integration connections tested (OAuth flows)
- [ ] Error handling tested (400, 401, 403, 404, 500)
- [ ] Webhook handlers tested (Clerk, Stripe)

## Frontend Tests
- [ ] All unit tests pass (>= 70% coverage)
- [ ] Component rendering tested
- [ ] Form validation tested
- [ ] API mocking tested (MSW)
- [ ] Loading states tested
- [ ] Error states tested
- [ ] Mobile responsiveness tested (manual)
- [ ] Dark mode tested (if implemented)

## E2E Tests (Critical Paths)
- [ ] ✅ User signup flow
- [ ] ✅ User login flow
- [ ] ✅ Create workspace
- [ ] ✅ Upload file to folder
- [ ] ✅ Create custom agent
- [ ] ✅ Chat with agent (RAG + tools)
- [ ] ✅ Connect integration (OAuth)
- [ ] ✅ Billing/upgrade flow
- [ ] ✅ Delete workspace (cascade)

## Security
- [ ] Security scan passed (no high/critical vulnerabilities)
- [ ] SQL injection prevention tested
- [ ] XSS prevention tested
- [ ] CSRF protection enabled
- [ ] Rate limiting enforced
- [ ] File upload validation (type, size, malware)
- [ ] Credential encryption tested
- [ ] OAuth token refresh tested
- [ ] Sensitive data not logged

## Performance
- [ ] API response times < 500ms (p95)
- [ ] File upload handles large files (10MB+)
- [ ] RAG search < 2s
- [ ] Chat streaming latency < 1s
- [ ] Database queries optimized (N+1 checks)
- [ ] Frontend bundle size < 500KB (gzipped)
- [ ] Lighthouse score > 90

## Integrations
- [ ] Google Calendar connection works
- [ ] Google Drive connection works
- [ ] Database proxy (PostgreSQL/MySQL) works
- [ ] Custom API integration works
- [ ] All integration test connections work
- [ ] OAuth token expiry handled

## Edge Cases
- [ ] Empty states tested (no workspaces, no agents, no files)
- [ ] Rate limit warnings shown before hitting limit
- [ ] File vectorization error handling
- [ ] Bedrock API errors handled gracefully
- [ ] S3 upload failures handled
- [ ] Qdrant connection failures handled
- [ ] Concurrent user actions tested
- [ ] Large folder structures tested (100+ files)

## User Experience
- [ ] Loading spinners shown appropriately
- [ ] Success/error toasts displayed
- [ ] Form validation messages clear
- [ ] Mobile navigation works
- [ ] Keyboard navigation works
- [ ] Screen reader accessibility tested (basic)
- [ ] Language toggle works (EN/HI)

## Documentation
- [ ] API documentation updated
- [ ] README updated with setup instructions
- [ ] Environment variables documented
- [ ] Deployment guide updated
```

### 6.2 Release Criteria

**Requirements to merge to `main` and deploy:**

1. ✅ All CI tests pass (unit + integration + E2E)
2. ✅ Code coverage meets thresholds (80% backend, 70% frontend)
3. ✅ No security vulnerabilities (high/critical)
4. ✅ Manual testing checklist completed
5. ✅ Code review approved (2 approvals)
6. ✅ Database migrations reviewed
7. ✅ Changelog updated
8. ✅ Staging environment tested

---

## 7. Running Tests

### 7.1 Backend Tests

```bash
# Run all tests
cd backend
pytest

# Run specific test file
pytest tests/services/test_workspace_service.py

# Run with coverage
pytest --cov=app --cov-report=html

# Run only unit tests (fast)
pytest tests/services/ tests/utils/

# Run only integration tests (slower)
pytest tests/api/

# Run with verbose output
pytest -v

# Run parallel (faster)
pytest -n auto

# Watch mode (re-run on file changes)
pytest-watch
```

### 7.2 Frontend Tests

```bash
# Run all tests
cd frontend
npm test

# Run with coverage
npm run test:coverage

# Run specific test file
npm test -- AgentCard.test.tsx

# Run in watch mode
npm test -- --watch

# Run E2E tests
npm run test:e2e

# Run E2E tests in headed mode (see browser)
npm run test:e2e -- --headed

# Run specific E2E test
npm run test:e2e -- auth.spec.ts

# Update snapshots (if using snapshot tests)
npm test -- -u
```

### 7.3 Local Full Test Suite

```bash
# Run everything (from project root)
./scripts/test-all.sh

# Or manually:
cd backend && pytest && cd ../frontend && npm test && npm run test:e2e
```

---

## 8. Testing Best Practices

### 8.1 Writing Good Tests

**DO:**
- ✅ Test behavior, not implementation
- ✅ Use descriptive test names (`test_create_workspace_with_valid_data`)
- ✅ Follow AAA pattern (Arrange, Act, Assert)
- ✅ Use fixtures/factories for test data
- ✅ Mock external dependencies (S3, Bedrock)
- ✅ Test edge cases and error conditions
- ✅ Keep tests independent and isolated
- ✅ Use parameterized tests for multiple scenarios
- ✅ Test both happy path and error path

**DON'T:**
- ❌ Test private methods directly
- ❌ Couple tests to implementation details
- ❌ Write flaky tests (random failures)
- ❌ Skip cleaning up test data
- ❌ Test third-party libraries
- ❌ Use sleep/wait without timeout
- ❌ Share state between tests
- ❌ Write tests that depend on order of execution

### 8.2 Test Maintenance

- Review and update tests when refactoring
- Delete tests for removed features
- Keep test fixtures up to date
- Update E2E tests when UI changes
- Refactor duplicate test code into fixtures
- Monitor test execution time (slow tests → optimize)
- Fix flaky tests immediately (don't ignore)

---

**Testing Strategy Complete!** 🎉

This document provides a comprehensive testing approach for AgentForge. All test examples are ready to implement and cover the full stack from unit tests to E2E flows.
