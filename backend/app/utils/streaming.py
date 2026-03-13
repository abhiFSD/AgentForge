"""
Server-Sent Events (SSE) streaming utilities

Provides helpers for streaming chat responses to the frontend.
"""

import json
import asyncio
from typing import AsyncGenerator, Any, Dict
from app.schemas.chat import ChatStreamChunk


async def format_sse(chunk: ChatStreamChunk) -> str:
    """
    Format a chunk as Server-Sent Event
    
    SSE format:
    data: {json}\n\n
    
    Args:
        chunk: ChatStreamChunk to format
        
    Returns:
        Formatted SSE string
    """
    data = chunk.model_dump()
    return f"data: {json.dumps(data)}\n\n"


async def stream_sse_response(
    generator: AsyncGenerator[ChatStreamChunk, None]
) -> AsyncGenerator[str, None]:
    """
    Convert ChatStreamChunk generator to SSE formatted strings
    
    Args:
        generator: Async generator of ChatStreamChunks
        
    Yields:
        SSE formatted strings
    """
    try:
        async for chunk in generator:
            yield await format_sse(chunk)
    except Exception as e:
        # Send error chunk
        error_chunk = ChatStreamChunk(type="error", data={"message": str(e)})
        yield await format_sse(error_chunk)
    finally:
        # Send done chunk
        done_chunk = ChatStreamChunk(type="done", data={})
        yield await format_sse(done_chunk)


async def send_chunk(chunk_type: str, data: Any) -> ChatStreamChunk:
    """
    Helper to create a ChatStreamChunk
    
    Args:
        chunk_type: Type of chunk (content, tool_call, etc.)
        data: Chunk data
        
    Returns:
        ChatStreamChunk instance
    """
    return ChatStreamChunk(type=chunk_type, data=data)


class StreamBuffer:
    """
    Buffer for accumulating streaming content
    
    Useful for collecting chunks while streaming and saving the complete
    message to the database after streaming is complete.
    """
    
    def __init__(self):
        self.content: str = ""
        self.tool_calls: list = []
        self.sources: list = []
        
    def add_content(self, text: str) -> None:
        """Add text content to buffer"""
        self.content += text
        
    def add_tool_call(self, tool_call: Dict[str, Any]) -> None:
        """Add tool call to buffer"""
        self.tool_calls.append(tool_call)
        
    def add_source(self, source: Dict[str, Any]) -> None:
        """Add RAG source to buffer"""
        if source not in self.sources:
            self.sources.append(source)
    
    def get_complete_message(self) -> Dict[str, Any]:
        """Get the complete accumulated message"""
        return {
            "content": self.content,
            "tool_calls": self.tool_calls if self.tool_calls else None,
            "sources": self.sources if self.sources else None
        }


async def test_stream() -> AsyncGenerator[ChatStreamChunk, None]:
    """
    Test streaming function for development
    
    Yields sample chunks to verify SSE streaming works correctly
    """
    test_chunks = [
        ChatStreamChunk(type="source", data={"file_name": "test.pdf", "relevance_score": 0.9}),
        ChatStreamChunk(type="content", data="Hello "),
        ChatStreamChunk(type="content", data="world!"),
        ChatStreamChunk(type="done", data={"message_id": "test-123"})
    ]
    
    for chunk in test_chunks:
        await asyncio.sleep(0.1)  # Simulate delay
        yield chunk


# Example usage for documentation
"""
Usage in FastAPI endpoint:

@app.post("/chat/stream")
async def chat_stream():
    async def generate():
        async for chunk in chat_service.process_message(...):
            yield await format_sse(chunk)
    
    return StreamingResponse(
        generate(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no"  # Disable nginx buffering
        }
    )

Frontend EventSource usage:

const eventSource = new EventSource('/api/chat/stream');
eventSource.onmessage = (event) => {
    const chunk = JSON.parse(event.data);
    if (chunk.type === 'content') {
        appendText(chunk.data);
    } else if (chunk.type === 'done') {
        eventSource.close();
    }
};
"""
