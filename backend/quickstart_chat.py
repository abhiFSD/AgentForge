"""
Quick Start Script for Chat & RAG Service

Demonstrates how to initialize and use the chat service.
Run this to verify your setup works correctly.
"""

import asyncio
import os
from uuid import uuid4, UUID

# Set up environment variables first
os.environ.setdefault("AWS_REGION", "us-east-1")
os.environ.setdefault("QDRANT_URL", "http://localhost:6333")

# Import services
from app.services.bedrock_service import BedrockService
from app.services.rag_service import RAGService
from app.services.chat_service import ChatService


async def test_bedrock():
    """Test Bedrock service"""
    print("\n=== Testing Bedrock Service ===")
    
    bedrock = BedrockService()
    
    # Test non-streaming chat
    print("\n1. Non-streaming chat:")
    response = await bedrock.converse(
        messages=[
            {"role": "user", "content": "Say 'Hello, AgentForge!' in one sentence."}
        ],
        max_tokens=100
    )
    print(f"Response: {response['content']}")
    print(f"Tokens: {response['usage']}")
    
    # Test streaming chat
    print("\n2. Streaming chat:")
    print("Response: ", end="", flush=True)
    async for chunk in bedrock.converse_stream(
        messages=[
            {"role": "user", "content": "Count from 1 to 5."}
        ],
        max_tokens=100
    ):
        if chunk["type"] == "content":
            print(chunk["data"], end="", flush=True)
    print("\n")
    
    # Test embeddings
    print("3. Embeddings:")
    embedding = await bedrock.embed_text("Hello world")
    print(f"Embedding dimensions: {len(embedding)}")
    
    print("✅ Bedrock service working!")


async def test_rag():
    """Test RAG service"""
    print("\n=== Testing RAG Service ===")
    
    from qdrant_client import QdrantClient
    
    # Initialize services
    qdrant = QdrantClient(url=os.getenv("QDRANT_URL", "http://localhost:6333"))
    bedrock = BedrockService()
    rag = RAGService(qdrant, bedrock)
    
    # Ensure collection
    print("1. Creating collection...")
    rag.ensure_collection()
    
    # Vectorize sample document
    print("2. Vectorizing document...")
    test_user_id = uuid4()
    test_file_id = uuid4()
    test_folder_id = uuid4()
    
    chunk_count = await rag.vectorize_and_store(
        file_id=test_file_id,
        user_id=test_user_id,
        folder_id=test_folder_id,
        content="""
        AgentForge is an AI platform that helps users chat with their documents.
        It uses AWS Bedrock with Claude Sonnet 4.5 for natural language understanding.
        The platform supports Hindi and English languages.
        Users can upload PDFs and CSV files for analysis.
        """,
        metadata={"file_name": "test.txt"}
    )
    print(f"Created {chunk_count} vector chunks")
    
    # Search
    print("3. Searching...")
    results = await rag.search(
        user_id=test_user_id,
        query="What languages does AgentForge support?",
        folder_ids=[test_folder_id],
        top_k=3
    )
    
    print(f"Found {len(results)} results:")
    for i, result in enumerate(results, 1):
        print(f"  {i}. Score: {result['relevance_score']:.3f}")
        print(f"     Content: {result['content'][:100]}...")
    
    # Build context
    print("4. Building context...")
    context = rag.build_context(results)
    print(f"Context length: {len(context)} chars")
    
    # Clean up
    print("5. Cleaning up...")
    await rag.delete_file_vectors(test_file_id)
    
    print("✅ RAG service working!")


async def test_chat():
    """Test chat service (mock mode without database)"""
    print("\n=== Testing Chat Service ===")
    
    from qdrant_client import QdrantClient
    
    # Initialize services
    qdrant = QdrantClient(url=os.getenv("QDRANT_URL", "http://localhost:6333"))
    bedrock = BedrockService()
    rag = RAGService(qdrant, bedrock)
    chat = ChatService(
        db=None,  # Mock - would be real database session
        bedrock_service=bedrock,
        rag_service=rag,
        tool_registry=None  # No tools for this test
    )
    
    # Test general chat (no RAG)
    print("1. General chat (streaming):")
    print("User: Hello, what can you do?")
    print("Assistant: ", end="", flush=True)
    
    async for chunk in chat.general_chat(
        user_id=uuid4(),
        message="Hello, what can you do? Answer in one sentence.",
        language="en"
    ):
        if chunk.type == "content":
            print(chunk.data, end="", flush=True)
        elif chunk.type == "done":
            print()
    
    print("\n✅ Chat service working!")


async def test_full_rag_chat():
    """Test chat with RAG"""
    print("\n=== Testing Chat with RAG ===")
    
    from qdrant_client import QdrantClient
    
    # Initialize
    qdrant = QdrantClient(url=os.getenv("QDRANT_URL", "http://localhost:6333"))
    bedrock = BedrockService()
    rag = RAGService(qdrant, bedrock)
    
    # Store test document
    test_user_id = uuid4()
    test_file_id = uuid4()
    test_folder_id = uuid4()
    
    print("1. Storing document...")
    await rag.vectorize_and_store(
        file_id=test_file_id,
        user_id=test_user_id,
        folder_id=test_folder_id,
        content="""
        Invoice #12345
        Date: February 12, 2026
        Customer: Acme Corp
        Items:
        - Widget A: ₹10,000
        - Widget B: ₹15,000
        - Widget C: ₹20,000
        Total: ₹45,000
        """,
        metadata={"file_name": "invoice_feb.pdf"}
    )
    
    # Search and chat
    print("2. Searching for context...")
    results = await rag.search(
        user_id=test_user_id,
        query="What is the total invoice amount?",
        folder_ids=[test_folder_id]
    )
    
    print(f"Found {len(results)} relevant chunks")
    
    # Build context and send to LLM
    print("3. Asking LLM with context:")
    context = rag.build_context(results)
    
    messages = [
        {"role": "user", "content": context},
        {"role": "user", "content": "What is the total invoice amount?"}
    ]
    
    print("Response: ", end="", flush=True)
    async for chunk in bedrock.converse_stream(
        messages=messages,
        system_prompt="You are a helpful assistant. Use the provided context to answer questions.",
        max_tokens=200
    ):
        if chunk["type"] == "content":
            print(chunk["data"], end="", flush=True)
    print("\n")
    
    # Clean up
    await rag.delete_file_vectors(test_file_id)
    
    print("✅ RAG chat working!")


async def main():
    """Run all tests"""
    print("=" * 60)
    print("AgentForge - Chat & RAG Service Quick Start")
    print("=" * 60)
    
    try:
        # Test 1: Bedrock
        await test_bedrock()
        
        # Test 2: RAG
        # Uncomment if you have Qdrant running
        # await test_rag()
        
        # Test 3: Chat Service
        await test_chat()
        
        # Test 4: Full RAG Chat
        # Uncomment if you have Qdrant running
        # await test_full_rag_chat()
        
        print("\n" + "=" * 60)
        print("✅ All tests passed! Your setup is ready.")
        print("=" * 60)
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    asyncio.run(main())


"""
Setup Instructions:

1. Install dependencies:
   pip install -r requirements-chat.txt

2. Set environment variables:
   export AWS_ACCESS_KEY_ID="your_key"
   export AWS_SECRET_ACCESS_KEY="your_secret"
   export AWS_REGION="us-east-1"
   export QDRANT_URL="http://localhost:6333"

3. Start Qdrant (optional, for RAG tests):
   docker run -p 6333:6333 qdrant/qdrant

4. Run this script:
   python quickstart_chat.py

Expected output:
- Bedrock should respond to chat messages
- Embeddings should be generated (1536 dimensions)
- Qdrant should store and retrieve vectors (if running)
- Chat service should stream responses
"""
