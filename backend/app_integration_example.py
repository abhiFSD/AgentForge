"""
Example FastAPI Application Integration

Shows how to wire up the chat service with FastAPI, dependencies, and database.
"""

from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from qdrant_client import QdrantClient
from contextlib import asynccontextmanager
import os

from app.api.v1 import chat as chat_router
from app.services.bedrock_service import BedrockService
from app.services.rag_service import RAGService
from app.services.chat_service import ChatService


# ============================================================================
# Configuration
# ============================================================================

class Settings:
    """Application settings"""
    # AWS
    AWS_REGION = os.getenv("AWS_REGION", "us-east-1")
    BEDROCK_MODEL_ID = os.getenv("BEDROCK_MODEL_ID", "anthropic.claude-sonnet-4-5-v1:0")
    BEDROCK_EMBEDDING_MODEL_ID = os.getenv("BEDROCK_EMBEDDING_MODEL_ID", "amazon.titan-embed-text-v1")
    
    # Qdrant
    QDRANT_URL = os.getenv("QDRANT_URL", "http://localhost:6333")
    QDRANT_API_KEY = os.getenv("QDRANT_API_KEY")
    QDRANT_COLLECTION = os.getenv("QDRANT_COLLECTION", "agentforge_vectors")
    
    # Database
    DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://user:pass@localhost/agentforge")
    
    # JWT
    JWT_SECRET = os.getenv("JWT_SECRET", "your-secret-key")
    JWT_ALGORITHM = "HS256"


settings = Settings()


# ============================================================================
# Global Service Instances
# ============================================================================

# These will be initialized in lifespan
bedrock_service: BedrockService = None
qdrant_client: QdrantClient = None
rag_service: RAGService = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Startup and shutdown events
    """
    global bedrock_service, qdrant_client, rag_service
    
    print("🚀 Starting AgentForge Chat Service...")
    
    # Initialize Bedrock
    print("  ✓ Initializing AWS Bedrock...")
    bedrock_service = BedrockService(
        region_name=settings.AWS_REGION,
        model_id=settings.BEDROCK_MODEL_ID,
        embedding_model_id=settings.BEDROCK_EMBEDDING_MODEL_ID
    )
    
    # Initialize Qdrant
    print("  ✓ Connecting to Qdrant...")
    qdrant_client = QdrantClient(
        url=settings.QDRANT_URL,
        api_key=settings.QDRANT_API_KEY
    )
    
    # Initialize RAG service
    print("  ✓ Initializing RAG service...")
    rag_service = RAGService(
        qdrant_client=qdrant_client,
        bedrock_service=bedrock_service,
        collection_name=settings.QDRANT_COLLECTION
    )
    
    # Ensure collection exists
    rag_service.ensure_collection()
    
    print("✅ Chat service ready!\n")
    
    yield
    
    # Shutdown
    print("\n👋 Shutting down...")


# ============================================================================
# FastAPI App
# ============================================================================

app = FastAPI(
    title="AgentForge - Chat API",
    description="Chat & RAG service with AWS Bedrock",
    version="1.0.0",
    lifespan=lifespan
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ============================================================================
# Dependencies
# ============================================================================

def get_db() -> Session:
    """
    Get database session
    
    TODO: Implement actual database connection
    """
    # from app.db.session import SessionLocal
    # db = SessionLocal()
    # try:
    #     yield db
    # finally:
    #     db.close()
    
    # For now, return None
    return None


def get_current_user_id():
    """
    Extract user ID from JWT token
    
    TODO: Implement JWT verification
    """
    from uuid import uuid4
    # from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
    # from jose import jwt
    
    # security = HTTPBearer()
    # credentials: HTTPAuthorizationCredentials = Depends(security)
    # payload = jwt.decode(credentials.credentials, settings.JWT_SECRET, algorithms=[settings.JWT_ALGORITHM])
    # return payload.get("sub")
    
    # For development, return a test user
    return uuid4()


def get_chat_service(db: Session = Depends(get_db)) -> ChatService:
    """
    Get chat service instance with all dependencies
    """
    return ChatService(
        db=db,
        bedrock_service=bedrock_service,
        rag_service=rag_service,
        tool_registry=None  # TODO: Implement tool registry
    )


# ============================================================================
# Routes
# ============================================================================

# Include chat router with dependencies
# The router will use the dependencies defined in api/v1/chat.py
app.include_router(
    chat_router.router,
    prefix="/api/v1",
    dependencies=[]  # Add global dependencies here if needed
)


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "AgentForge Chat API",
        "version": "1.0.0",
        "docs": "/docs"
    }


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    # Test Bedrock connection
    bedrock_healthy = bedrock_service is not None
    
    # Test Qdrant connection
    qdrant_healthy = False
    try:
        qdrant_client.get_collections()
        qdrant_healthy = True
    except:
        pass
    
    return {
        "status": "healthy" if (bedrock_healthy and qdrant_healthy) else "degraded",
        "services": {
            "bedrock": "healthy" if bedrock_healthy else "unavailable",
            "qdrant": "healthy" if qdrant_healthy else "unavailable",
            "database": "not_implemented"
        }
    }


# ============================================================================
# Error Handlers
# ============================================================================

@app.exception_handler(HTTPException)
async def http_exception_handler(request, exc):
    """Custom HTTP exception handler"""
    return {
        "error": exc.detail,
        "status_code": exc.status_code
    }


# ============================================================================
# Run Application
# ============================================================================

if __name__ == "__main__":
    import uvicorn
    
    print("""
    ╔══════════════════════════════════════════════╗
    ║         AgentForge - Chat Service             ║
    ╚══════════════════════════════════════════════╝
    
    🚀 Starting server...
    
    API Documentation: http://localhost:8000/docs
    Health Check: http://localhost:8000/health
    
    Endpoints:
    - POST /api/v1/chat/sessions
    - GET  /api/v1/chat/sessions
    - POST /api/v1/chat/sessions/{id}/messages (SSE)
    - POST /api/v1/chat/general (SSE)
    
    Press Ctrl+C to stop
    """)
    
    uvicorn.run(
        "app_integration_example:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )


"""
Usage:

1. Set environment variables:
   export AWS_ACCESS_KEY_ID="..."
   export AWS_SECRET_ACCESS_KEY="..."
   export DATABASE_URL="postgresql://..."
   export QDRANT_URL="http://localhost:6333"

2. Run the application:
   python app_integration_example.py

3. Test with curl:
   # General chat
   curl -N http://localhost:8000/api/v1/chat/general \
     -H "Content-Type: application/json" \
     -d '{"message": "Hello", "language": "en"}'

   # Create session
   curl http://localhost:8000/api/v1/chat/sessions \
     -H "Content-Type: application/json" \
     -d '{"title": "Test Chat"}'

   # Send message (streaming)
   curl -N http://localhost:8000/api/v1/chat/sessions/{session_id}/messages \
     -H "Content-Type: application/json" \
     -d '{"content": "What is 2+2?"}'

4. Or use the interactive docs:
   http://localhost:8000/docs

Note: This example uses mock authentication and database.
For production, implement proper JWT verification and database connections.
"""
