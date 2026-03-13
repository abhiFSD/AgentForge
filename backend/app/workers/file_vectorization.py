"""Celery worker for async file vectorization"""
import logging
from uuid import UUID
from celery import Celery
from sqlalchemy.orm import Session

from app.core.config import settings
from app.db.session import SessionLocal
from app.models.file import File, VectorStatus
from app.services.rag_service import RAGService
from app.utils.s3 import s3_client
from app.utils.parsers import parse_file, FileParserError

logger = logging.getLogger(__name__)

# Initialize Celery
celery_app = Celery(
    'agentforge_workers',
    broker=settings.CELERY_BROKER_URL,
    backend=settings.CELERY_RESULT_BACKEND
)

celery_app.conf.update(
    task_serializer='json',
    accept_content=['json'],
    result_serializer='json',
    timezone='UTC',
    enable_utc=True,
    task_track_started=True,
    task_time_limit=600,  # 10 minutes max
    task_soft_time_limit=540,  # 9 minutes soft limit
)


@celery_app.task(name='vectorize_file', bind=True, max_retries=3)
def vectorize_file_task(self, file_id: str, user_id: str):
    """
    Background task to vectorize a file
    
    Args:
        file_id: File ID (string UUID)
        user_id: User ID (string UUID)
    """
    db: Session = SessionLocal()
    
    try:
        file_uuid = UUID(file_id)
        user_uuid = UUID(user_id)
        
        logger.info(f"Starting vectorization for file {file_id}")
        
        # Get file record
        file_record = db.query(File).filter(File.id == file_uuid).first()
        
        if not file_record:
            logger.error(f"File {file_id} not found")
            return {'status': 'error', 'message': 'File not found'}
        
        # Update status
        file_record.vector_status = VectorStatus.PROCESSING
        db.commit()
        
        # Download file from S3
        logger.info(f"Downloading file {file_id} from S3: {file_record.s3_key}")
        file_content = s3_client.download_file_to_memory(file_record.s3_key)
        
        if not file_content:
            raise Exception("Failed to download file from S3")
        
        # Parse file
        logger.info(f"Parsing file {file_id} (type: {file_record.file_type})")
        try:
            text_content, metadata = parse_file(file_content, file_record.file_type)
        except FileParserError as e:
            raise Exception(f"File parsing failed: {str(e)}")
        
        if not text_content or len(text_content.strip()) < 10:
            raise Exception("No meaningful content extracted from file")
        
        logger.info(f"Extracted {len(text_content)} characters from file {file_id}")
        
        # Vectorize and store
        rag_service = RAGService(db)
        
        # Run async function in sync context
        import asyncio
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        
        try:
            chunk_count = loop.run_until_complete(
                rag_service.vectorize_file(
                    file_id=file_uuid,
                    user_id=user_uuid,
                    folder_id=file_record.folder_id,
                    content=text_content,
                    metadata=metadata
                )
            )
        finally:
            loop.close()
        
        # Update status to ready
        file_record.vector_status = VectorStatus.READY
        file_record.vector_error = None
        db.commit()
        
        logger.info(f"Vectorization complete for file {file_id}: {chunk_count} chunks")
        
        return {
            'status': 'success',
            'file_id': file_id,
            'chunk_count': chunk_count
        }
        
    except Exception as e:
        logger.error(f"Vectorization failed for file {file_id}: {e}")
        
        # Update status to error
        try:
            file_record = db.query(File).filter(File.id == UUID(file_id)).first()
            if file_record:
                file_record.vector_status = VectorStatus.ERROR
                file_record.vector_error = str(e)[:500]  # Truncate error message
                db.commit()
        except Exception as db_error:
            logger.error(f"Failed to update error status: {db_error}")
        
        # Retry task
        try:
            raise self.retry(exc=e, countdown=60 * (self.request.retries + 1))
        except self.MaxRetriesExceededError:
            logger.error(f"Max retries exceeded for file {file_id}")
            return {'status': 'error', 'message': str(e)}
    
    finally:
        db.close()


@celery_app.task(name='delete_file_vectors')
def delete_file_vectors_task(file_id: str, user_id: str):
    """
    Background task to delete file vectors
    
    Args:
        file_id: File ID
        user_id: User ID
    """
    db: Session = SessionLocal()
    
    try:
        rag_service = RAGService(db)
        success = rag_service.delete_file_vectors(UUID(file_id), UUID(user_id))
        
        return {'status': 'success' if success else 'error'}
        
    except Exception as e:
        logger.error(f"Error deleting vectors: {e}")
        return {'status': 'error', 'message': str(e)}
    
    finally:
        db.close()
