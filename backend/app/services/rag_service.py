"""RAG (Retrieval-Augmented Generation) service with Qdrant"""
import logging
from typing import List, Dict, Optional, Tuple
from uuid import UUID
import uuid
from functools import lru_cache
from sqlalchemy.orm import Session
from qdrant_client import QdrantClient
from qdrant_client.models import (
    Distance, VectorParams, PointStruct,
    Filter, FieldCondition, MatchValue, MatchAny
)

from app.core.config import settings
from app.services.bedrock_service import BedrockService

logger = logging.getLogger(__name__)


# ======================
# Singleton Qdrant client
# ======================

@lru_cache()
def get_qdrant_client() -> QdrantClient:
    """
    Get singleton Qdrant client instance
    
    Returns:
        QdrantClient instance
    """
    return QdrantClient(
        url=settings.QDRANT_URL,
        api_key=settings.QDRANT_API_KEY
    )


class RAGService:
    """Service for vector storage and retrieval"""
    
    COLLECTION_NAME = "agentforge_vectors"
    CHUNK_SIZE = 500  # tokens
    CHUNK_OVERLAP = 50  # tokens
    VECTOR_SIZE = 1024  # AWS Titan Embed dimension
    
    def __init__(self, qdrant_client: Optional[QdrantClient] = None, bedrock_service: Optional[BedrockService] = None):
        """Initialize RAG service"""
        self.qdrant = qdrant_client or get_qdrant_client()
        self.bedrock = bedrock_service or BedrockService()
    
    def ensure_collection(self):
        """Create Qdrant collection if it doesn't exist"""
        try:
            collections = self.qdrant.get_collections().collections
            collection_names = [c.name for c in collections]
            
            if self.COLLECTION_NAME not in collection_names:
                logger.info(f"Creating collection: {self.COLLECTION_NAME}")
                self.qdrant.create_collection(
                    collection_name=self.COLLECTION_NAME,
                    vectors_config=VectorParams(
                        size=self.VECTOR_SIZE,
                        distance=Distance.COSINE
                    )
                )
                logger.info(f"Collection created: {self.COLLECTION_NAME}")
        except Exception as e:
            logger.error(f"Error ensuring collection: {e}")
            raise
    
    def chunk_text(
        self,
        text: str,
        chunk_size: int = CHUNK_SIZE,
        overlap: int = CHUNK_OVERLAP
    ) -> List[Dict[str, any]]:
        """
        Chunk text into smaller segments with overlap
        
        Args:
            text: Full text to chunk
            chunk_size: Target tokens per chunk (approximate)
            overlap: Overlap tokens between chunks
            
        Returns:
            List of chunk dicts with text and metadata
        """
        # Simple chunking by characters (4 chars ≈ 1 token)
        chars_per_chunk = chunk_size * 4
        overlap_chars = overlap * 4
        
        chunks = []
        start = 0
        chunk_index = 0
        
        while start < len(text):
            end = start + chars_per_chunk
            chunk_text = text[start:end]
            
            # Try to break at sentence boundary
            if end < len(text):
                # Look for period, question mark, or exclamation
                last_period = max(
                    chunk_text.rfind('. '),
                    chunk_text.rfind('? '),
                    chunk_text.rfind('! ')
                )
                if last_period > chars_per_chunk // 2:
                    chunk_text = chunk_text[:last_period + 1]
                    end = start + last_period + 1
            
            if chunk_text.strip():
                chunks.append({
                    'text': chunk_text.strip(),
                    'chunk_index': chunk_index,
                    'start_char': start,
                    'end_char': end
                })
                chunk_index += 1
            
            # Move start position with overlap
            start = end - overlap_chars
            if start >= len(text):
                break
        
        logger.info(f"Created {len(chunks)} chunks from {len(text)} characters")
        return chunks
    
    async def vectorize_file(
        self,
        file_id: UUID,
        user_id: UUID,
        folder_id: UUID,
        content: str,
        metadata: Optional[Dict] = None
    ) -> int:
        """
        Vectorize file content and store in Qdrant
        
        Args:
            file_id: File ID
            user_id: User ID
            folder_id: Folder ID
            content: Extracted text content
            metadata: Additional metadata (page_count, etc.)
            
        Returns:
            Number of chunks created
        """
        try:
            # Chunk the content
            chunks = self.chunk_text(content)
            
            if not chunks:
                raise ValueError("No chunks created from content")
            
            # Extract just the text for embedding
            chunk_texts = [c['text'] for c in chunks]
            
            # Generate embeddings
            embeddings = await self.bedrock.embed_texts(chunk_texts)
            
            # Create points for Qdrant
            points = []
            for i, (chunk, embedding) in enumerate(zip(chunks, embeddings)):
                point_id = str(uuid.uuid4())
                
                payload = {
                    'file_id': str(file_id),
                    'user_id': str(user_id),
                    'folder_id': str(folder_id),
                    'chunk_index': chunk['chunk_index'],
                    'content': chunk['text'],
                    'start_char': chunk['start_char'],
                    'end_char': chunk['end_char']
                }
                
                # Add file metadata if provided
                if metadata:
                    if 'page_count' in metadata:
                        payload['page_count'] = metadata['page_count']
                
                points.append(PointStruct(
                    id=point_id,
                    vector=embedding,
                    payload=payload
                ))
            
            # Batch upsert to Qdrant
            self.qdrant.upsert(
                collection_name=self.COLLECTION_NAME,
                points=points
            )
            
            logger.info(f"Stored {len(points)} vectors for file {file_id}")
            return len(points)
            
        except Exception as e:
            logger.error(f"Vectorization error for file {file_id}: {e}")
            raise
    
    async def search_vectors(
        self,
        user_id: UUID,
        query: str,
        folder_ids: Optional[List[UUID]] = None,
        top_k: int = 5,
        score_threshold: float = 0.7
    ) -> List[Dict]:
        """
        Search vectors by query text
        
        Args:
            user_id: User ID
            query: Search query
            folder_ids: Optional list of folder IDs to search in
            top_k: Number of results to return
            score_threshold: Minimum similarity score
            
        Returns:
            List of results with content and metadata
        """
        try:
            # Embed query
            query_embedding = await self.bedrock.embed_text(query)
            
            # Build filter
            must_conditions = [
                FieldCondition(
                    key="user_id",
                    match=MatchValue(value=str(user_id))
                )
            ]
            
            if folder_ids:
                must_conditions.append(
                    FieldCondition(
                        key="folder_id",
                        match=MatchAny(any=[str(fid) for fid in folder_ids])
                    )
                )
            
            search_filter = Filter(must=must_conditions)
            
            # Search
            results = self.qdrant.search(
                collection_name=self.COLLECTION_NAME,
                query_vector=query_embedding,
                query_filter=search_filter,
                limit=top_k,
                score_threshold=score_threshold
            )
            
            # Format results
            formatted_results = []
            for result in results:
                formatted_results.append({
                    'content': result.payload.get('content', ''),
                    'file_id': result.payload.get('file_id'),
                    'folder_id': result.payload.get('folder_id'),
                    'chunk_index': result.payload.get('chunk_index'),
                    'score': result.score,
                    'metadata': {
                        k: v for k, v in result.payload.items()
                        if k not in ['content', 'file_id', 'folder_id', 'chunk_index', 'user_id']
                    }
                })
            
            logger.info(f"Found {len(formatted_results)} results for query")
            return formatted_results
            
        except Exception as e:
            logger.error(f"Search error: {e}")
            return []
    
    def delete_file_vectors(self, file_id: UUID, user_id: UUID) -> bool:
        """
        Delete all vectors for a file
        
        Args:
            file_id: File ID
            user_id: User ID (for security)
            
        Returns:
            True if successful
        """
        try:
            # Delete by filter
            self.qdrant.delete(
                collection_name=self.COLLECTION_NAME,
                points_selector=Filter(
                    must=[
                        FieldCondition(
                            key="file_id",
                            match=MatchValue(value=str(file_id))
                        ),
                        FieldCondition(
                            key="user_id",
                            match=MatchValue(value=str(user_id))
                        )
                    ]
                )
            )
            
            logger.info(f"Deleted vectors for file {file_id}")
            return True
            
        except Exception as e:
            logger.error(f"Error deleting vectors: {e}")
            return False
    
    def delete_folder_vectors(self, folder_id: UUID, user_id: UUID) -> bool:
        """
        Delete all vectors for a folder
        
        Args:
            folder_id: Folder ID
            user_id: User ID
            
        Returns:
            True if successful
        """
        try:
            self.qdrant.delete(
                collection_name=self.COLLECTION_NAME,
                points_selector=Filter(
                    must=[
                        FieldCondition(
                            key="folder_id",
                            match=MatchValue(value=str(folder_id))
                        ),
                        FieldCondition(
                            key="user_id",
                            match=MatchValue(value=str(user_id))
                        )
                    ]
                )
            )
            
            logger.info(f"Deleted vectors for folder {folder_id}")
            return True
            
        except Exception as e:
            logger.error(f"Error deleting folder vectors: {e}")
            return False
