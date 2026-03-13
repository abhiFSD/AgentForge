"""
Pytest configuration and fixtures for AgentForge backend tests.
"""
import pytest
import pytest_asyncio
import asyncio
from uuid import uuid4
from datetime import datetime, date
from typing import AsyncGenerator, Generator
from unittest.mock import Mock, AsyncMock, MagicMock
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.pool import StaticPool
from httpx import AsyncClient
import json

from app.db.base import Base
from app.main import app
from app.api.deps import get_db, get_current_user
from app.models.user import User, PlanType
from app.models.workspace import Workspace
from app.models.folder import Folder
from app.models.file import File, VectorStatus
from app.models.agent import Agent, AgentFolder, AgentTool, AgentIntegration
from app.models.integration import Integration, IntegrationType, IntegrationStatus
from app.models.chat import ChatSession, ChatMessage, MessageRole
from app.models.usage import Usage


# ============================================================================
# Database Fixtures
# ============================================================================

@pytest.fixture(scope="function")
def db_engine():
    """PostgreSQL database engine for tests (uses test schema)"""
    import os
    # Use the same database but with a test schema
    database_url = os.getenv(
        "TEST_DATABASE_URL",
        "postgresql://agentforge:password123@postgres:5432/agentforge"
    )
    engine = create_engine(database_url)
    # Create tables in test run
    Base.metadata.create_all(bind=engine)
    yield engine
    # Clean up - drop all data but keep schema
    for table in reversed(Base.metadata.sorted_tables):
        with engine.connect() as conn:
            conn.execute(table.delete())
            conn.commit()


@pytest.fixture(scope="function")
def db_session(db_engine) -> Generator[Session, None, None]:
    """Database session for tests"""
    SessionLocal = sessionmaker(bind=db_engine, autocommit=False, autoflush=False)
    session = SessionLocal()
    try:
        yield session
    finally:
        session.rollback()
        session.close()


# ============================================================================
# HTTP Client Fixtures
# ============================================================================

@pytest_asyncio.fixture
async def client(db_session) -> AsyncGenerator[AsyncClient, None]:
    """Async HTTP client for testing API endpoints"""
    
    # Override database dependency to use the same session as tests
    def override_get_db():
        yield db_session
    
    app.dependency_overrides[get_db] = override_get_db
    
    async with AsyncClient(app=app, base_url="http://test") as ac:
        yield ac
    
    # Don't clear all overrides here - let individual fixtures handle cleanup
    if get_db in app.dependency_overrides:
        del app.dependency_overrides[get_db]


@pytest.fixture
def auth_headers(test_user):
    """Authentication headers for test user"""
    # In real implementation, this would generate a valid JWT
    # For tests, we'll override the auth dependency
    return {"Authorization": f"Bearer test_token_{test_user.id}"}


# ============================================================================
# Mock External Services
# ============================================================================

@pytest.fixture
def mock_s3():
    """Mock AWS S3 client"""
    mock = Mock()
    mock.upload_fileobj = Mock(return_value=None)
    mock.delete_object = Mock(return_value=None)
    mock.generate_presigned_url = Mock(return_value="https://s3.example.com/presigned-url")
    mock.list_objects_v2 = Mock(return_value={"Contents": []})
    return mock


@pytest.fixture
def mock_qdrant():
    """Mock Qdrant client"""
    mock = Mock()
    mock.create_collection = Mock(return_value=None)
    mock.get_collections = Mock(return_value=Mock(collections=[]))
    mock.upsert = Mock(return_value=None)
    mock.search = Mock(return_value=[])
    mock.delete = Mock(return_value=None)
    mock.count = Mock(return_value=Mock(count=0))
    return mock


@pytest.fixture
def mock_bedrock():
    """Mock AWS Bedrock client"""
    mock = AsyncMock()
    
    # Mock text embedding
    mock.embed_text = AsyncMock(return_value=[0.1] * 1024)
    mock.embed_texts = AsyncMock(return_value=[[0.1] * 1024, [0.2] * 1024])
    
    # Mock streaming chat
    async def mock_stream():
        yield {"type": "content", "data": "Hello! "}
        yield {"type": "content", "data": "How can I "}
        yield {"type": "content", "data": "help you?"}
        yield {"type": "done", "data": {}}
    
    mock.stream_chat = AsyncMock(return_value=mock_stream())
    
    # Mock regular chat
    mock.chat = AsyncMock(return_value="This is a mock response from Bedrock.")
    
    return mock


@pytest.fixture
def mock_clerk():
    """Mock Clerk authentication"""
    mock = Mock()
    mock.verify_token = Mock(return_value={"sub": "clerk_test_user"})
    mock.get_user = Mock(return_value={
        "id": "clerk_test_user",
        "email_addresses": [{"email_address": "test@example.com"}],
        "first_name": "Test",
        "last_name": "User"
    })
    return mock


# ============================================================================
# User Fixtures
# ============================================================================

@pytest.fixture
def test_user(db_session) -> User:
    """Create a test user with Starter plan"""
    user = User(
        id=uuid4(),
        email="test@example.com",
        name="Test User",
        plan=PlanType.STARTER,
        language="en",
        email_verified=True,
        is_active=True,
        created_at=datetime.utcnow(),
        updated_at=datetime.utcnow()
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    return user


@pytest.fixture
def free_user(db_session) -> User:
    """Create a user with Free plan"""
    user = User(
        id=uuid4(),
        email="free@example.com",
        name="Free User",
        plan=PlanType.FREE,
        language="en",
        email_verified=True,
        is_active=True,
        created_at=datetime.utcnow(),
        updated_at=datetime.utcnow()
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    return user


@pytest.fixture
def pro_user(db_session) -> User:
    """Create a user with Pro plan"""
    user = User(
        id=uuid4(),
        email="pro@example.com",
        name="Pro User",
        plan=PlanType.PRO,
        language="hi",
        email_verified=True,
        is_active=True,
        created_at=datetime.utcnow(),
        updated_at=datetime.utcnow()
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    return user


@pytest.fixture
def other_user(db_session) -> User:
    """Create another test user for permission tests"""
    user = User(
        id=uuid4(),
        email="other@example.com",
        name="Other User",
        plan=PlanType.STARTER,
        language="en",
        email_verified=True,
        is_active=True,
        created_at=datetime.utcnow(),
        updated_at=datetime.utcnow()
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    return user


# ============================================================================
# Workspace Fixtures
# ============================================================================

@pytest.fixture
def test_workspace(db_session, test_user) -> Workspace:
    """Create a test workspace"""
    workspace = Workspace(
        id=uuid4(),
        user_id=test_user.id,
        name="Test Workspace",
        created_at=datetime.utcnow(),
        updated_at=datetime.utcnow()
    )
    db_session.add(workspace)
    db_session.commit()
    db_session.refresh(workspace)
    return workspace


@pytest.fixture
def other_user_workspace(db_session, other_user) -> Workspace:
    """Create workspace for other user (permission tests)"""
    workspace = Workspace(
        id=uuid4(),
        user_id=other_user.id,
        name="Other Workspace",
        created_at=datetime.utcnow(),
        updated_at=datetime.utcnow()
    )
    db_session.add(workspace)
    db_session.commit()
    db_session.refresh(workspace)
    return workspace


# ============================================================================
# Folder Fixtures
# ============================================================================

@pytest.fixture
def test_folder(db_session, test_workspace) -> Folder:
    """Create a test folder"""
    folder = Folder(
        id=uuid4(),
        workspace_id=test_workspace.id,
        name="Invoices",
        parent_id=None,
        created_at=datetime.utcnow(),
        updated_at=datetime.utcnow()
    )
    db_session.add(folder)
    db_session.commit()
    db_session.refresh(folder)
    return folder


@pytest.fixture
def test_subfolder(db_session, test_folder) -> Folder:
    """Create a subfolder"""
    subfolder = Folder(
        id=uuid4(),
        workspace_id=test_folder.workspace_id,
        name="2024",
        parent_id=test_folder.id,
        created_at=datetime.utcnow(),
        updated_at=datetime.utcnow()
    )
    db_session.add(subfolder)
    db_session.commit()
    db_session.refresh(subfolder)
    return subfolder


@pytest.fixture
def folder_tree(db_session, test_workspace) -> dict:
    """Create a folder tree structure for testing"""
    root = Folder(
        id=uuid4(),
        workspace_id=test_workspace.id,
        name="Documents",
        parent_id=None
    )
    db_session.add(root)
    db_session.flush()
    
    child1 = Folder(
        id=uuid4(),
        workspace_id=test_workspace.id,
        name="Reports",
        parent_id=root.id
    )
    child2 = Folder(
        id=uuid4(),
        workspace_id=test_workspace.id,
        name="Archives",
        parent_id=root.id
    )
    db_session.add_all([child1, child2])
    db_session.commit()
    
    return {"root": root, "child1": child1, "child2": child2}


# ============================================================================
# File Fixtures
# ============================================================================

@pytest.fixture
def test_file(db_session, test_folder) -> File:
    """Create a test file with ready vector status"""
    file = File(
        id=uuid4(),
        folder_id=test_folder.id,
        name="invoice_march.pdf",
        s3_key=f"users/{test_folder.workspace.user_id}/files/test.pdf",
        file_type="pdf",
        size_bytes=245678,
        vector_status=VectorStatus.READY,
        created_at=datetime.utcnow(),
        updated_at=datetime.utcnow()
    )
    db_session.add(file)
    db_session.commit()
    db_session.refresh(file)
    return file


@pytest.fixture
def pending_file(db_session, test_folder) -> File:
    """Create a file with pending vectorization"""
    file = File(
        id=uuid4(),
        folder_id=test_folder.id,
        name="pending.pdf",
        s3_key="users/test/pending.pdf",
        file_type="pdf",
        size_bytes=100000,
        vector_status=VectorStatus.PENDING,
        created_at=datetime.utcnow(),
        updated_at=datetime.utcnow()
    )
    db_session.add(file)
    db_session.commit()
    db_session.refresh(file)
    return file


@pytest.fixture
def multiple_files(db_session, test_folder) -> list:
    """Create multiple test files"""
    files = []
    for i in range(5):
        file = File(
            id=uuid4(),
            folder_id=test_folder.id,
            name=f"document_{i}.pdf",
            s3_key=f"users/test/doc_{i}.pdf",
            file_type="pdf",
            size_bytes=100000 + i * 1000,
            vector_status=VectorStatus.READY if i % 2 == 0 else VectorStatus.PENDING
        )
        files.append(file)
    
    db_session.add_all(files)
    db_session.commit()
    return files


# ============================================================================
# Agent Fixtures
# ============================================================================

@pytest.fixture
def test_agent(db_session, test_workspace) -> Agent:
    """Create a basic test agent"""
    agent = Agent(
        id=uuid4(),
        workspace_id=test_workspace.id,
        name="PDF Analyzer",
        avatar="📄",
        system_prompt="You are a helpful PDF analysis assistant.",
        language="en",
        is_public=False,
        created_at=datetime.utcnow(),
        updated_at=datetime.utcnow()
    )
    db_session.add(agent)
    db_session.commit()
    db_session.refresh(agent)
    return agent


@pytest.fixture
def agent_with_folders(db_session, test_agent, test_folder) -> Agent:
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
def agent_with_tools(db_session, test_agent) -> Agent:
    """Create agent with tools enabled"""
    tools = [
        AgentTool(
            agent_id=test_agent.id,
            tool_name="pdf_extract",
            enabled=True,
            config=json.dumps({})
        ),
        AgentTool(
            agent_id=test_agent.id,
            tool_name="summarize",
            enabled=True,
            config=json.dumps({})
        ),
    ]
    db_session.add_all(tools)
    db_session.commit()
    db_session.refresh(test_agent)
    return test_agent


# ============================================================================
# Integration Fixtures
# ============================================================================

@pytest.fixture
def test_integration(db_session, test_user) -> Integration:
    """Create a test integration (Google Calendar)"""
    integration = Integration(
        id=uuid4(),
        user_id=test_user.id,
        type=IntegrationType.GOOGLE_CALENDAR,
        name="My Calendar",
        config="encrypted_config_here",
        status=IntegrationStatus.ACTIVE,
        created_at=datetime.utcnow(),
        updated_at=datetime.utcnow()
    )
    db_session.add(integration)
    db_session.commit()
    db_session.refresh(integration)
    return integration


# ============================================================================
# Chat Fixtures
# ============================================================================

@pytest.fixture
def test_chat_session(db_session, test_user, test_agent) -> ChatSession:
    """Create a test chat session"""
    session = ChatSession(
        id=uuid4(),
        user_id=test_user.id,
        agent_id=test_agent.id,
        title="Test Chat",
        created_at=datetime.utcnow(),
        last_message_at=datetime.utcnow()
    )
    db_session.add(session)
    db_session.flush()  # Flush to make visible in same session
    db_session.refresh(session)
    return session


@pytest.fixture
def chat_with_messages(db_session, test_chat_session) -> ChatSession:
    """Create chat session with message history"""
    messages = [
        ChatMessage(
            id=uuid4(),
            session_id=test_chat_session.id,
            role=MessageRole.USER,
            content="Hello, can you help me?",
            created_at=datetime.utcnow()
        ),
        ChatMessage(
            id=uuid4(),
            session_id=test_chat_session.id,
            role=MessageRole.ASSISTANT,
            content="Of course! How can I assist you today?",
            created_at=datetime.utcnow()
        ),
        ChatMessage(
            id=uuid4(),
            session_id=test_chat_session.id,
            role=MessageRole.USER,
            content="What's in my invoices?",
            created_at=datetime.utcnow()
        ),
    ]
    db_session.add_all(messages)
    db_session.commit()
    db_session.refresh(test_chat_session)
    return test_chat_session


# ============================================================================
# Usage Fixtures
# ============================================================================

@pytest.fixture
def test_usage(db_session, test_user) -> Usage:
    """Create usage record for today"""
    usage = Usage(
        id=uuid4(),
        user_id=test_user.id,
        date=date.today(),
        input_tokens=5000,
        output_tokens=2000,
        files_uploaded=3,
        messages_sent=10
    )
    db_session.add(usage)
    db_session.commit()
    db_session.refresh(usage)
    return usage


# ============================================================================
# Helper Functions
# ============================================================================

@pytest.fixture
def override_auth(test_user, db_session):
    """Override authentication dependency for tests"""
    def _override():
        def mock_get_current_user():
            # Refresh user from current session to ensure it's attached
            return db_session.merge(test_user)
        app.dependency_overrides[get_current_user] = mock_get_current_user
    
    yield _override
    
    # Cleanup after test
    if get_current_user in app.dependency_overrides:
        del app.dependency_overrides[get_current_user]


# Configure asyncio for tests
@pytest.fixture(scope="session")
def event_loop():
    """Create event loop for async tests"""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()
