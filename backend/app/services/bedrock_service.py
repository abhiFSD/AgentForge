"""AWS Bedrock service for embeddings and chat"""
import boto3
import json
import logging
from typing import List, Dict, Any, AsyncGenerator, Optional
from functools import lru_cache

from app.core.config import settings

logger = logging.getLogger(__name__)


class BedrockService:
    """AWS Bedrock client for AI operations"""
    
    EMBED_MODEL = "amazon.titan-embed-text-v1"
    
    def __init__(self):
        """Initialize Bedrock client"""
        self.bedrock_runtime = boto3.client(
            service_name='bedrock-runtime',
            region_name=settings.AWS_REGION,
            aws_access_key_id=settings.AWS_ACCESS_KEY_ID,
            aws_secret_access_key=settings.AWS_SECRET_ACCESS_KEY
        )
    
    async def embed_text(self, text: str) -> List[float]:
        """
        Generate embedding for a single text
        
        Args:
            text: Text to embed
            
        Returns:
            Embedding vector (1024 dimensions)
        """
        try:
            body = json.dumps({
                "inputText": text[:8000]  # Titan limit
            })
            
            response = self.bedrock_runtime.invoke_model(
                modelId=self.EMBED_MODEL,
                body=body,
                contentType='application/json',
                accept='application/json'
            )
            
            response_body = json.loads(response['body'].read())
            embedding = response_body.get('embedding')
            
            return embedding
            
        except Exception as e:
            logger.error(f"Embedding error: {e}")
            raise
    
    async def embed_texts(self, texts: List[str]) -> List[List[float]]:
        """
        Generate embeddings for multiple texts
        
        Args:
            texts: List of texts to embed
            
        Returns:
            List of embedding vectors
        """
        embeddings = []
        
        # Process in batches (Titan doesn't support batch, so we loop)
        for text in texts:
            embedding = await self.embed_text(text)
            embeddings.append(embedding)
        
        logger.info(f"Generated {len(embeddings)} embeddings")
        return embeddings
    
    async def converse_stream(
        self,
        messages: List[Dict[str, str]],
        system_prompt: Optional[str] = None,
        tools: Optional[List[Dict[str, Any]]] = None,
        max_tokens: int = 4096,
        temperature: float = 1.0
    ) -> AsyncGenerator[Dict[str, Any], None]:
        """
        Stream chat completions using Bedrock Messages API
        
        Args:
            messages: List of message dicts with 'role' and 'content'
            system_prompt: Optional system prompt
            tools: Optional tool definitions
            max_tokens: Max tokens to generate
            temperature: Sampling temperature (0-1)
            
        Yields:
            Chunks with type: content, tool_call, or done
        """
        try:
            # Build Claude request body
            body = {
                "anthropic_version": "bedrock-2023-05-31",
                "max_tokens": max_tokens,
                "temperature": temperature,
                "messages": messages
            }
            
            # Add system prompt if provided
            if system_prompt:
                body["system"] = system_prompt
            
            # Add tools if provided
            if tools:
                body["tools"] = tools
            
            # Stream response using invoke_model_with_response_stream
            response = self.bedrock_runtime.invoke_model_with_response_stream(
                modelId=settings.BEDROCK_MODEL_ID,
                body=json.dumps(body),
                contentType='application/json',
                accept='application/json'
            )
            
            content_buffer = ""
            input_tokens = 0
            output_tokens = 0
            
            # Parse streaming response
            for event in response.get('body'):
                chunk = json.loads(event['chunk']['bytes'].decode())
                
                # Handle different event types
                if chunk.get('type') == 'message_start':
                    # Message metadata
                    usage = chunk.get('message', {}).get('usage', {})
                    input_tokens = usage.get('input_tokens', 0)
                
                elif chunk.get('type') == 'content_block_start':
                    # Content block started
                    pass
                
                elif chunk.get('type') == 'content_block_delta':
                    # Streaming content
                    delta = chunk.get('delta', {})
                    
                    if delta.get('type') == 'text_delta':
                        text = delta.get('text', '')
                        content_buffer += text
                        yield {
                            "type": "content",
                            "data": text
                        }
                
                elif chunk.get('type') == 'content_block_stop':
                    # Content block ended
                    pass
                
                elif chunk.get('type') == 'message_delta':
                    # Usage stats update
                    usage = chunk.get('usage', {})
                    output_tokens = usage.get('output_tokens', 0)
                
                elif chunk.get('type') == 'message_stop':
                    # Stream ended
                    yield {
                        "type": "done",
                        "data": {
                            "usage": {
                                "input_tokens": input_tokens,
                                "output_tokens": output_tokens
                            }
                        }
                    }
            
        except Exception as e:
            logger.error(f"Bedrock converse_stream error: {e}", exc_info=True)
            yield {
                "type": "error",
                "data": {"message": str(e)}
            }


# ======================
# Singleton instance
# ======================

@lru_cache()
def get_bedrock_client():
    """
    Get singleton Bedrock client instance
    
    Returns:
        Bedrock runtime client
    """
    return boto3.client(
        service_name='bedrock-runtime',
        region_name=settings.AWS_REGION,
        aws_access_key_id=settings.AWS_ACCESS_KEY_ID,
        aws_secret_access_key=settings.AWS_SECRET_ACCESS_KEY
    )
