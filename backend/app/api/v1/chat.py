"""
Chat API Endpoints

Provides REST API for:
- Chat session management
- Streaming chat messages
- General chat without session
"""

import logging
from typing import List, Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session

from app.schemas.chat import (
    ChatSessionCreate,
    ChatSessionResponse,
    ChatMessageCreate,
    ChatMessageResponse,
    GeneralChatRequest
)
from app.services.chat_service import ChatService
from app.services.bedrock_service import BedrockService
from app.services.rag_service import RAGService
from app.utils.streaming import stream_sse_response
from app.api.deps import get_db, get_current_user, get_optional_user
from app.models.user import User


logger = logging.getLogger(__name__)
router = APIRouter(tags=["chat"])


def get_chat_service(db: Session = Depends(get_db)) -> ChatService:
    """Get chat service instance"""
    bedrock = BedrockService()
    rag = RAGService()
    return ChatService(db, bedrock, rag)


# ============================================================================
# Chat Session Endpoints
# ============================================================================

@router.get("/sessions", response_model=List[ChatSessionResponse])
async def list_chat_sessions(
    agent_id: Optional[UUID] = Query(None, description="Filter by agent ID"),
    limit: int = Query(20, ge=1, le=100, description="Max results"),
    offset: int = Query(0, ge=0, description="Pagination offset"),
    current_user: User = Depends(get_current_user),
    chat_service: ChatService = Depends(get_chat_service)
):
    """
    List user's chat sessions
    
    Returns sessions sorted by last_message_at (most recent first).
    """
    try:
        sessions = await chat_service.list_sessions(
            user_id=current_user.id,
            agent_id=agent_id,
            limit=limit,
            offset=offset
        )
        # Convert to response format
        return [
            {
                "id": s.id,
                "user_id": s.user_id,
                "agent_id": s.agent_id,
                "title": s.title,
                "created_at": s.created_at,
                "last_message_at": s.last_message_at,
                "messages": None
            }
            for s in sessions
        ]
    except Exception as e:
        logger.error(f"Error listing sessions: {e}")
        raise HTTPException(status_code=500, detail="Failed to list sessions")


@router.post("/sessions", response_model=ChatSessionResponse, status_code=201)
async def create_chat_session(
    session_data: ChatSessionCreate,
    current_user: User = Depends(get_current_user),
    chat_service: ChatService = Depends(get_chat_service)
):
    """
    Create a new chat session
    
    Optional: Specify an agent_id to chat with a specific agent.
    Optional: Provide a title (or let it auto-generate from first message).
    """
    try:
        # Verify agent belongs to user if agent_id provided
        if session_data.agent_id:
            # TODO: Verify agent ownership
            pass
        
        session = await chat_service.create_session(
            user_id=current_user.id,
            agent_id=session_data.agent_id,
            title=session_data.title
        )
        
        # Return proper response format
        return {
            "id": session.id,
            "user_id": session.user_id,
            "agent_id": session.agent_id,
            "title": session.title,
            "created_at": session.created_at,
            "last_message_at": session.last_message_at,
            "messages": None
        }
    except Exception as e:
        logger.error(f"Error creating session: {e}")
        raise HTTPException(status_code=500, detail="Failed to create session")


@router.get("/sessions/{session_id}", response_model=ChatSessionResponse)
async def get_chat_session(
    session_id: UUID,
    current_user: User = Depends(get_current_user),
    chat_service: ChatService = Depends(get_chat_service)
):
    """
    Get chat session with full message history
    """
    try:
        session = await chat_service.get_session(
            session_id=session_id,
            user_id=current_user.id,
            include_messages=True
        )
        
        if not session:
            raise HTTPException(status_code=404, detail="Session not found")
        
        # Convert messages to proper response format
        messages = []
        if hasattr(session, 'messages') and session.messages:
            for msg in session.messages:
                messages.append({
                    "id": msg.id,
                    "session_id": msg.session_id,
                    "role": msg.role.value if hasattr(msg.role, 'value') else str(msg.role),
                    "content": msg.content,
                    "tool_calls": msg.tool_calls,
                    "sources": msg.sources,
                    "created_at": msg.created_at
                })
        
        return {
            "id": session.id,
            "user_id": session.user_id,
            "agent_id": session.agent_id,
            "title": session.title,
            "created_at": session.created_at,
            "last_message_at": session.last_message_at,
            "messages": messages
        }
    except PermissionError:
        raise HTTPException(status_code=403, detail="You don't have access to this session")
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting session: {e}")
        raise HTTPException(status_code=500, detail="Failed to get session")


@router.delete("/sessions/{session_id}", status_code=204)
async def delete_chat_session(
    session_id: UUID,
    current_user: User = Depends(get_current_user),
    chat_service: ChatService = Depends(get_chat_service)
):
    """
    Delete a chat session and all its messages
    """
    try:
        # Verify ownership
        session = await chat_service.get_session(
            session_id=session_id,
            user_id=current_user.id
        )
        
        if not session:
            raise HTTPException(status_code=404, detail="Session not found")
        
        await chat_service.delete_session(
            session_id=session_id,
            user_id=current_user.id
        )
        
        return None
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting session: {e}")
        raise HTTPException(status_code=500, detail="Failed to delete session")


# ============================================================================
# Chat Message Endpoints
# ============================================================================

@router.post("/sessions/{session_id}/messages")
async def send_message(
    session_id: UUID,
    message: ChatMessageCreate,
    current_user: User = Depends(get_current_user),
    chat_service: ChatService = Depends(get_chat_service)
):
    """
    Send a message in a chat session (STREAMING)
    
    Returns Server-Sent Events (SSE) stream of ChatStreamChunks.
    
    Stream event types:
    - source: RAG source citation
    - content: LLM text content (streamed word by word)
    - tool_call: Tool invocation
    - tool_result: Tool execution result
    - thinking: Processing status
    - error: Error message
    - done: Stream completed
    
    Example frontend code:
    ```javascript
    const eventSource = new EventSource('/api/chat/sessions/{id}/messages');
    eventSource.onmessage = (event) => {
        const chunk = JSON.parse(event.data);
        if (chunk.type === 'content') {
            appendText(chunk.data);
        } else if (chunk.type === 'done') {
            eventSource.close();
        }
    };
    ```
    """
    try:
        # Verify session ownership
        session = await chat_service.get_session(
            session_id=session_id,
            user_id=current_user.id
        )
        
        if not session:
            raise HTTPException(status_code=404, detail="Session not found")
        
        # Check rate limits
        # TODO: Implement rate limiting based on user plan
        
        # Get agent if session has one
        agent = None
        if session.agent_id:
            # TODO: Fetch agent from database
            pass
        
        # Stream response
        async def generate():
            async for chunk in chat_service.process_message(
                session_id=session_id,
                user_id=current_user.id,
                user_message=message.content,
                agent=agent
            ):
                # Format as SSE
                import json
                yield f"data: {json.dumps(chunk.model_dump())}\n\n"
        
        return StreamingResponse(
            generate(),
            media_type="text/event-stream",
            headers={
                "Cache-Control": "no-cache",
                "Connection": "keep-alive",
                "X-Accel-Buffering": "no",  # Disable nginx buffering
                "Access-Control-Allow-Origin": "*"  # CORS for SSE
            }
        )
        
    except PermissionError:
        raise HTTPException(status_code=403, detail="You don't have access to this session")
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error processing message: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="Failed to process message")


# ============================================================================
# General Chat Endpoint
# ============================================================================

@router.post("/general")
async def general_chat(
    request: GeneralChatRequest,
    current_user: User = Depends(get_current_user),
    chat_service: ChatService = Depends(get_chat_service)
):
    """
    General chat without session or agent (STREAMING)
    
    Quick chat for simple questions without context or persistence.
    No RAG, no tools, no history.
    
    Returns SSE stream same as /sessions/{id}/messages.
    
    Rate limits:
    - Free: 20 messages/day
    - Starter: 100 messages/day
    - Pro: Unlimited
    """
    try:
        # Check rate limits
        # TODO: Implement rate limiting based on user plan
        
        # Stream response
        async def generate():
            async for chunk in chat_service.general_chat(
                user_id=current_user.id,
                message=request.message,
                language=request.language or "en"
            ):
                import json
                yield f"data: {json.dumps(chunk.model_dump())}\n\n"
        
        return StreamingResponse(
            generate(),
            media_type="text/event-stream",
            headers={
                "Cache-Control": "no-cache",
                "Connection": "keep-alive",
                "X-Accel-Buffering": "no",
                "Access-Control-Allow-Origin": "*"
            }
        )
        
    except Exception as e:
        logger.error(f"Error in general chat: {e}")
        raise HTTPException(status_code=500, detail="Failed to process message")


# ============================================================================
# Health Check
# ============================================================================

@router.get("/health")
async def chat_health():
    """
    Health check for chat service
    """
    return {
        "status": "healthy",
        "service": "chat",
        "streaming": "enabled"
    }


# Example curl commands for testing
"""
# Create session
curl -X POST http://localhost:8000/api/v1/chat/sessions \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"agent_id": null, "title": "Test Chat"}'

# Send message (streaming)
curl -N http://localhost:8000/api/v1/chat/sessions/{session_id}/messages \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"content": "Hello, how are you?"}'

# General chat
curl -N http://localhost:8000/api/v1/chat/general \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"message": "What is the capital of France?", "language": "en"}'

# List sessions
curl http://localhost:8000/api/v1/chat/sessions \
  -H "Authorization: Bearer YOUR_TOKEN"

# Get session with messages
curl http://localhost:8000/api/v1/chat/sessions/{session_id} \
  -H "Authorization: Bearer YOUR_TOKEN"

# Delete session
curl -X DELETE http://localhost:8000/api/v1/chat/sessions/{session_id} \
  -H "Authorization: Bearer YOUR_TOKEN"
"""
