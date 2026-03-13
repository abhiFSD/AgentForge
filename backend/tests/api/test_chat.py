"""
Tests for chat session and messaging endpoints.
"""
import pytest
from httpx import AsyncClient
import json

from tests.utils import MockAsyncGenerator


class TestChatEndpoints:
    """Test suite for chat API endpoints"""
    
    @pytest.mark.asyncio
    async def test_list_chat_sessions(
        self, client: AsyncClient, auth_headers, override_auth, test_user, test_chat_session
    ):
        """Should return user's chat sessions"""
        override_auth()
        
        response = await client.get("/api/v1/chat/sessions", headers=auth_headers)
        
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        assert len(data) >= 1
        assert any(s["id"] == str(test_chat_session.id) for s in data)
    
    @pytest.mark.asyncio
    async def test_list_chat_sessions_filter_by_agent(
        self, client: AsyncClient, auth_headers, override_auth, test_user, test_chat_session, test_agent
    ):
        """Should filter sessions by agent_id"""
        override_auth()
        
        response = await client.get(
            "/api/v1/chat/sessions",
            params={"agent_id": str(test_agent.id)},
            headers=auth_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert all(s["agent_id"] == str(test_agent.id) for s in data if s.get("agent_id"))
    
    @pytest.mark.asyncio
    async def test_create_chat_session(
        self, client: AsyncClient, auth_headers, override_auth, test_user, test_agent
    ):
        """Should create new chat session"""
        override_auth()
        
        payload = {
            "agent_id": str(test_agent.id),
            "title": "Test Chat"
        }
        
        response = await client.post("/api/v1/chat/sessions", json=payload, headers=auth_headers)
        
        assert response.status_code == 201
        data = response.json()
        
        assert "id" in data
        assert data["agent_id"] == str(test_agent.id)
        assert data["title"] == "Test Chat"
    
    @pytest.mark.asyncio
    async def test_create_general_chat_session(
        self, client: AsyncClient, auth_headers, override_auth, test_user
    ):
        """Should create general chat session without agent"""
        override_auth()
        
        payload = {"agent_id": None}
        
        response = await client.post("/api/v1/chat/sessions", json=payload, headers=auth_headers)
        
        assert response.status_code == 201
        data = response.json()
        assert data["agent_id"] is None
    
    @pytest.mark.asyncio
    async def test_get_chat_session_with_messages(
        self, client: AsyncClient, auth_headers, override_auth, test_user, chat_with_messages
    ):
        """Should return session with message history"""
        override_auth()
        
        response = await client.get(
            f"/api/v1/chat/sessions/{chat_with_messages.id}",
            headers=auth_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        
        assert "messages" in data
        assert len(data["messages"]) >= 3  # From fixture
    
    @pytest.mark.asyncio
    async def test_send_message_general_chat(
        self, client: AsyncClient, auth_headers, override_auth, test_user, mock_bedrock
    ):
        """Should send message in general chat and get response"""
        override_auth()
        
        # Mock streaming response
        async def mock_stream():
            yield {"type": "content", "data": "Hello! "}
            yield {"type": "content", "data": "How can I help?"}
            yield {"type": "done", "data": {}}
        
        mock_bedrock.stream_chat.return_value = mock_stream()
        
        payload = {"content": "Hello, how are you?"}
        
        # Note: For streaming, we need to handle SSE differently
        # This is a simplified test
        response = await client.post(
            "/api/v1/chat/general",
            json=payload,
            headers=auth_headers
        )
        
        # Should either return streamed response or 200
        assert response.status_code in [200, 201]
    
    @pytest.mark.asyncio
    async def test_send_message_in_session(
        self, client: AsyncClient, auth_headers, override_auth, test_user, test_chat_session, mock_bedrock
    ):
        """Should send message in existing session"""
        override_auth()
        
        # Mock streaming response
        async def mock_stream():
            yield {"type": "content", "data": "Response text"}
            yield {"type": "done", "data": {}}
        
        mock_bedrock.stream_chat.return_value = mock_stream()
        
        payload = {"content": "What's the weather?"}
        
        response = await client.post(
            f"/api/v1/chat/sessions/{test_chat_session.id}/messages",
            json=payload,
            headers=auth_headers
        )
        
        assert response.status_code in [200, 201]
    
    @pytest.mark.asyncio
    async def test_chat_with_rag_context(
        self, client: AsyncClient, auth_headers, override_auth, test_user,
        agent_with_folders, test_file, mock_bedrock, mock_qdrant, db_session
    ):
        """Should retrieve context from folders and include in chat"""
        override_auth()
        
        # Create session with agent that has folders
        from app.models.chat import ChatSession
        from uuid import uuid4
        from datetime import datetime
        
        session = ChatSession(
            id=uuid4(),
            user_id=test_user.id,
            agent_id=agent_with_folders.id,
            title="RAG Test",
            created_at=datetime.utcnow(),
            last_message_at=datetime.utcnow()
        )
        db_session.add(session)
        db_session.commit()
        
        # Mock Qdrant search results
        class MockResult:
            score = 0.95
            payload = {
                'file_id': str(test_file.id),
                'content': 'Invoice total: $1,234.56',
                'chunk_index': 0
            }
        
        mock_qdrant.search.return_value = [MockResult()]
        
        # Mock Bedrock response
        async def mock_stream():
            yield {"type": "source", "data": [{"file_id": str(test_file.id)}]}
            yield {"type": "content", "data": "Based on the invoice..."}
            yield {"type": "done", "data": {}}
        
        mock_bedrock.stream_chat.return_value = mock_stream()
        
        payload = {"content": "What's the invoice total?"}
        
        response = await client.post(
            f"/api/v1/chat/sessions/{session.id}/messages",
            json=payload,
            headers=auth_headers
        )
        
        assert response.status_code in [200, 201]
        
        # Verify Qdrant search was called
        mock_qdrant.search.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_delete_chat_session(
        self, client: AsyncClient, auth_headers, override_auth, test_user, test_chat_session
    ):
        """Should delete chat session"""
        override_auth()
        
        response = await client.delete(
            f"/api/v1/chat/sessions/{test_chat_session.id}",
            headers=auth_headers
        )
        
        assert response.status_code == 204
        
        # Verify session is deleted
        get_response = await client.get(
            f"/api/v1/chat/sessions/{test_chat_session.id}",
            headers=auth_headers
        )
        assert get_response.status_code == 404
    
    @pytest.mark.asyncio
    async def test_chat_rate_limit_free_plan(
        self, client: AsyncClient, auth_headers, override_auth, free_user, mock_bedrock, db_session
    ):
        """Should enforce rate limits based on plan"""
        # Override auth to use free_user
        def override_free_auth():
            async def mock_get_current_user():
                return free_user
            from app.api.deps import get_current_user
            from app.main import app
            app.dependency_overrides[get_current_user] = mock_get_current_user
        
        override_free_auth()
        
        # Create usage record at limit (20 messages for free plan)
        from app.models.usage import Usage
        from datetime import date
        from uuid import uuid4
        
        usage = Usage(
            id=uuid4(),
            user_id=free_user.id,
            date=date.today(),
            messages_sent=20  # At limit
        )
        db_session.add(usage)
        db_session.commit()
        
        # Try to send message
        payload = {"content": "This should be rate limited"}
        
        response = await client.post(
            "/api/v1/chat/general",
            json=payload,
            headers=auth_headers
        )
        
        # Should return 429 Too Many Requests
        assert response.status_code == 429
    
    @pytest.mark.asyncio
    async def test_chat_invalid_session(
        self, client: AsyncClient, auth_headers, override_auth, test_user
    ):
        """Should return 404 for non-existent session"""
        override_auth()
        
        from uuid import uuid4
        fake_session_id = uuid4()
        
        payload = {"content": "Test message"}
        
        response = await client.post(
            f"/api/v1/chat/sessions/{fake_session_id}/messages",
            json=payload,
            headers=auth_headers
        )
        
        assert response.status_code == 404
    
    @pytest.mark.asyncio
    async def test_chat_unauthorized_session(
        self, client: AsyncClient, auth_headers, override_auth, test_user, other_user, db_session
    ):
        """Should return 403 when accessing other user's session"""
        override_auth()
        
        # Create session for other user
        from app.models.chat import ChatSession
        from uuid import uuid4
        from datetime import datetime
        
        other_session = ChatSession(
            id=uuid4(),
            user_id=other_user.id,
            agent_id=None,
            title="Other User Session",
            created_at=datetime.utcnow(),
            last_message_at=datetime.utcnow()
        )
        db_session.add(other_session)
        db_session.commit()
        
        payload = {"content": "Test message"}
        
        response = await client.post(
            f"/api/v1/chat/sessions/{other_session.id}/messages",
            json=payload,
            headers=auth_headers
        )
        
        assert response.status_code == 403
