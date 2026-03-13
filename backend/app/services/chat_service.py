"""
Chat Service - Main Orchestration

Handles:
- Chat session management
- Message processing with RAG
- Tool execution
- Streaming responses
"""

import logging
import json
from typing import AsyncGenerator, List, Dict, Any, Optional
from uuid import UUID
from datetime import datetime
from sqlalchemy.orm import Session

from app.schemas.chat import ChatStreamChunk, Source, ToolCall
from app.services.bedrock_service import BedrockService
from app.services.rag_service import RAGService
from app.utils.streaming import StreamBuffer


logger = logging.getLogger(__name__)


class ChatService:
    """
    Main chat orchestration service
    
    Coordinates:
    - RAG context retrieval
    - Bedrock LLM calls
    - Tool execution
    - Streaming responses
    """
    
    def __init__(
        self,
        db: Session,
        bedrock_service: BedrockService,
        rag_service: RAGService,
        tool_registry: Optional[Any] = None  # Import ToolRegistry when available
    ):
        """
        Initialize chat service
        
        Args:
            db: Database session
            bedrock_service: Bedrock service for LLM calls
            rag_service: RAG service for document search
            tool_registry: Tool registry for function calling
        """
        self.db = db
        self.bedrock = bedrock_service
        self.rag = rag_service
        self.tools = tool_registry
        
    async def process_message(
        self,
        session_id: UUID,
        user_id: UUID,
        user_message: str,
        agent: Optional[Any] = None  # Agent model when available
    ) -> AsyncGenerator[ChatStreamChunk, None]:
        """
        Main message processing pipeline with streaming
        
        Flow:
        1. Save user message
        2. Get agent configuration
        3. Retrieve RAG context (if agent has folders)
        4. Build conversation history
        5. Stream LLM response
        6. Execute tools if needed
        7. Save assistant message
        
        Args:
            session_id: Chat session UUID
            user_id: User UUID
            user_message: User's message content
            agent: Agent model instance (optional)
            
        Yields:
            ChatStreamChunks for streaming to frontend
        """
        buffer = StreamBuffer()
        
        try:
            # 1. Save user message to database
            # (Implementation depends on your models)
            logger.info(f"Processing message in session {session_id}")
            yield ChatStreamChunk(type="thinking", data={"status": "processing"})
            
            # 2. Retrieve RAG context if agent has folders
            context_docs = []
            if agent and hasattr(agent, 'folders') and agent.folders:
                folder_ids = [af.folder_id for af in agent.folders]
                
                context_docs = await self.rag.search(
                    user_id=user_id,
                    query=user_message,
                    folder_ids=folder_ids,
                    top_k=5,
                    score_threshold=0.7
                )
                
                # Send source citations to frontend
                if context_docs:
                    for doc in context_docs:
                        source = Source(
                            file_id=doc["file_id"],
                            file_name=doc["file_name"],
                            chunk_index=doc["chunk_index"],
                            page_number=doc.get("page_number"),
                            relevance_score=doc["relevance_score"],
                            content=doc["content"][:200]  # Preview only
                        )
                        buffer.add_source(source.model_dump())
                        yield ChatStreamChunk(type="source", data=source.model_dump())
            
            # 3. Build messages for LLM
            messages = await self._build_messages(
                session_id=session_id,
                user_message=user_message,
                context_docs=context_docs
            )
            
            # 4. Get system prompt and tools
            system_prompt = self._build_system_prompt(agent, context_docs)
            tools = self._get_agent_tools(agent) if agent else None
            
            # 5. Stream LLM response
            async for chunk in self.bedrock.converse_stream(
                messages=messages,
                system_prompt=system_prompt,
                tools=tools,
                max_tokens=4096,
                temperature=1.0
            ):
                if chunk["type"] == "content":
                    # Text content
                    buffer.add_content(chunk["data"])
                    yield ChatStreamChunk(type="content", data=chunk["data"])
                    
                elif chunk["type"] == "tool_call":
                    # Tool invocation
                    tool_call = chunk["data"]
                    buffer.add_tool_call(tool_call)
                    yield ChatStreamChunk(type="tool_call", data=tool_call)
                    
                    # Execute tool
                    if self.tools:
                        tool_result = await self._execute_tool(
                            tool_name=tool_call["name"],
                            tool_input=tool_call["input"],
                            user_id=user_id,
                            agent=agent
                        )
                        yield ChatStreamChunk(type="tool_result", data=tool_result)
                        
                elif chunk["type"] == "done":
                    # Save usage stats
                    usage = chunk["data"].get("usage", {})
                    await self._track_usage(
                        user_id=user_id,
                        input_tokens=usage.get("input_tokens", 0),
                        output_tokens=usage.get("output_tokens", 0)
                    )
            
            # 6. Save assistant message
            message_id = await self._save_assistant_message(
                session_id=session_id,
                content=buffer.content,
                tool_calls=buffer.tool_calls,
                sources=buffer.sources
            )
            
            # 7. Send final done chunk
            yield ChatStreamChunk(
                type="done",
                data={"message_id": str(message_id)}
            )
            
        except Exception as e:
            logger.error(f"Error in process_message: {e}", exc_info=True)
            yield ChatStreamChunk(
                type="error",
                data={"message": f"An error occurred: {str(e)}"}
            )
    
    async def general_chat(
        self,
        user_id: UUID,
        message: str,
        language: str = "en"
    ) -> AsyncGenerator[ChatStreamChunk, None]:
        """
        General chat without session or agent
        
        Simple conversation without RAG or persistent history.
        
        Args:
            user_id: User UUID
            message: User message
            language: Response language (en, hi)
            
        Yields:
            ChatStreamChunks
        """
        try:
            # Build simple system prompt based on language
            if language == "hi":
                system_prompt = "You are a helpful assistant. Respond in Hindi (हिन्दी) unless asked otherwise."
            else:
                system_prompt = "You are a helpful assistant."
            
            messages = [
                {"role": "user", "content": message}
            ]
            
            # Stream response
            async for chunk in self.bedrock.converse_stream(
                messages=messages,
                system_prompt=system_prompt,
                tools=None,
                max_tokens=2048
            ):
                if chunk["type"] == "content":
                    yield ChatStreamChunk(type="content", data=chunk["data"])
                    
                elif chunk["type"] == "done":
                    usage = chunk["data"].get("usage", {})
                    await self._track_usage(
                        user_id=user_id,
                        input_tokens=usage.get("input_tokens", 0),
                        output_tokens=usage.get("output_tokens", 0)
                    )
                    yield ChatStreamChunk(type="done", data={})
            
        except Exception as e:
            logger.error(f"Error in general_chat: {e}")
            yield ChatStreamChunk(
                type="error",
                data={"message": str(e)}
            )
    
    async def _build_messages(
        self,
        session_id: UUID,
        user_message: str,
        context_docs: List[Dict[str, Any]]
    ) -> List[Dict[str, str]]:
        """
        Build conversation history for LLM
        
        Args:
            session_id: Chat session UUID
            user_message: Current user message
            context_docs: RAG search results
            
        Returns:
            List of messages for LLM
        """
        messages = []
        
        # Add RAG context if available
        if context_docs:
            context = self.rag.build_context(context_docs, max_tokens=8000)
            messages.append({
                "role": "user",
                "content": context
            })
        
        # Get conversation history (last 10 messages)
        # TODO: Implement database query to fetch previous messages
        # For now, just add the current message
        
        messages.append({
            "role": "user",
            "content": user_message
        })
        
        return messages
    
    def _build_system_prompt(
        self,
        agent: Optional[Any],
        context_docs: List[Dict[str, Any]]
    ) -> str:
        """
        Build system prompt for LLM
        
        Args:
            agent: Agent model instance
            context_docs: RAG search results
            
        Returns:
            System prompt string
        """
        if agent and hasattr(agent, 'system_prompt') and agent.system_prompt:
            prompt = agent.system_prompt
        else:
            prompt = "You are a helpful AI assistant."
        
        # Add RAG instruction if context is available
        if context_docs:
            prompt += "\n\nYou have been provided with relevant context from the user's documents. Use this context to answer questions accurately. Always cite your sources by mentioning the document name when you use information from the context."
        
        # Add language instruction if specified
        if agent and hasattr(agent, 'language'):
            if agent.language == "hi":
                prompt += "\n\nRespond in Hindi (हिन्दी) unless asked otherwise."
            elif agent.language == "en":
                prompt += "\n\nRespond in English."
        
        return prompt
    
    def _get_agent_tools(self, agent: Optional[Any]) -> Optional[List[Dict[str, Any]]]:
        """
        Get tool definitions for agent
        
        Args:
            agent: Agent model instance
            
        Returns:
            List of tool definitions for Bedrock
        """
        if not agent or not hasattr(agent, 'tools') or not self.tools:
            return None
        
        tool_defs = []
        for agent_tool in agent.tools:
            if agent_tool.enabled:
                # Get tool definition from registry
                tool_def = self.tools.get_definition(agent_tool.tool_name)
                if tool_def:
                    tool_defs.append(tool_def)
        
        return tool_defs if tool_defs else None
    
    async def _execute_tool(
        self,
        tool_name: str,
        tool_input: Dict[str, Any],
        user_id: UUID,
        agent: Optional[Any]
    ) -> Dict[str, Any]:
        """
        Execute a tool call
        
        Args:
            tool_name: Name of tool to execute
            tool_input: Tool input parameters
            user_id: User UUID for context
            agent: Agent model for permissions
            
        Returns:
            Tool execution result
        """
        if not self.tools:
            return {"error": "Tool execution not available"}
        
        try:
            result = await self.tools.execute(
                tool_name=tool_name,
                arguments=tool_input,
                user_id=user_id,
                agent=agent
            )
            return result
        except Exception as e:
            logger.error(f"Tool execution error ({tool_name}): {e}")
            return {"error": str(e)}
    
    async def _save_assistant_message(
        self,
        session_id: UUID,
        content: str,
        tool_calls: Optional[List[Dict[str, Any]]],
        sources: Optional[List[Dict[str, Any]]]
    ) -> UUID:
        """
        Save assistant message to database
        
        Args:
            session_id: Chat session UUID
            content: Message content
            tool_calls: Tool calls made
            sources: RAG sources used
            
        Returns:
            Message UUID
        """
        # TODO: Implement database save
        # For now, return a dummy UUID
        from uuid import uuid4
        message_id = uuid4()
        logger.info(f"Saved assistant message {message_id} to session {session_id}")
        return message_id
    
    async def _track_usage(
        self,
        user_id: UUID,
        input_tokens: int,
        output_tokens: int
    ) -> None:
        """
        Track token usage for billing
        
        Args:
            user_id: User UUID
            input_tokens: Input tokens used
            output_tokens: Output tokens used
        """
        # TODO: Implement usage tracking
        logger.info(
            f"Usage for user {user_id}: "
            f"input={input_tokens}, output={output_tokens}"
        )
    
    # Session management methods
    
    async def create_session(
        self,
        user_id: UUID,
        agent_id: Optional[UUID] = None,
        title: Optional[str] = None
    ) -> "ChatSession":
        """
        Create a new chat session
        
        Args:
            user_id: User UUID
            agent_id: Agent UUID (optional)
            title: Session title (optional)
            
        Returns:
            ChatSession object
        """
        from app.models.chat import ChatSession
        from uuid import uuid4
        
        session = ChatSession(
            id=uuid4(),
            user_id=user_id,
            agent_id=agent_id,
            title=title or "New Chat",
            created_at=datetime.utcnow(),
            last_message_at=datetime.utcnow()
        )
        self.db.add(session)
        self.db.commit()
        self.db.refresh(session)
        logger.info(f"Created session {session.id} for user {user_id}")
        return session
    
    async def get_session(
        self,
        session_id: UUID,
        user_id: UUID,
        include_messages: bool = False,
        check_ownership: bool = True
    ) -> Optional["ChatSession"]:
        """
        Get session details
        
        Args:
            session_id: Session UUID
            user_id: User UUID for authorization
            include_messages: Whether to include messages
            check_ownership: If True, raises 403 if user doesn't own session
            
        Returns:
            ChatSession object or None
            
        Raises:
            ValueError: If session exists but user doesn't own it (when check_ownership=True)
        """
        from app.models.chat import ChatSession
        
        # First check if session exists
        session = self.db.query(ChatSession).filter(ChatSession.id == session_id).first()
        
        if not session:
            return None
            
        # Check ownership
        if check_ownership and session.user_id != user_id:
            raise PermissionError("You don't have access to this session")
        
        return session
    
    async def list_sessions(
        self,
        user_id: UUID,
        agent_id: Optional[UUID] = None,
        limit: int = 20,
        offset: int = 0
    ) -> List["ChatSession"]:
        """
        List user's chat sessions
        
        Args:
            user_id: User UUID
            agent_id: Filter by agent (optional)
            limit: Max results
            offset: Pagination offset
            
        Returns:
            List of ChatSession objects
        """
        from app.models.chat import ChatSession
        
        query = self.db.query(ChatSession).filter(ChatSession.user_id == user_id)
        
        if agent_id:
            query = query.filter(ChatSession.agent_id == agent_id)
        
        sessions = query.order_by(ChatSession.last_message_at.desc()).offset(offset).limit(limit).all()
        return sessions
    
    async def delete_session(
        self,
        session_id: UUID,
        user_id: UUID
    ) -> bool:
        """
        Delete a chat session
        
        Args:
            session_id: Session UUID
            user_id: User UUID for authorization
            
        Returns:
            True if deleted, False if not found
        """
        from app.models.chat import ChatSession, ChatMessage
        
        session = self.db.query(ChatSession).filter(
            ChatSession.id == session_id,
            ChatSession.user_id == user_id
        ).first()
        
        if not session:
            return False
        
        # Delete messages first
        self.db.query(ChatMessage).filter(ChatMessage.session_id == session_id).delete()
        
        # Delete session
        self.db.delete(session)
        self.db.commit()
        logger.info(f"Deleted session {session_id}")
        return True


# Example usage
"""
# Initialize services
bedrock = BedrockService()
qdrant = QdrantClient(...)
rag = RAGService(qdrant, bedrock)
chat = ChatService(db, bedrock, rag)

# Process a message with streaming
async for chunk in chat.process_message(
    session_id=UUID("..."),
    user_id=UUID("..."),
    user_message="Summarize my invoices",
    agent=agent_instance
):
    if chunk.type == "content":
        print(chunk.data, end="", flush=True)
    elif chunk.type == "source":
        print(f"\n[Source: {chunk.data['file_name']}]")
    elif chunk.type == "done":
        print("\n[Done]")
"""
