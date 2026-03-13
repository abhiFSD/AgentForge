"""AWS S3 utilities for file upload/download"""
import boto3
from botocore.exceptions import ClientError
from typing import Optional, Dict
import logging
from uuid import UUID
from functools import lru_cache

from app.core.config import settings

logger = logging.getLogger(__name__)


class S3Client:
    """S3 client for file operations"""
    
    def __init__(self):
        """Initialize S3 client"""
        self.s3_client = boto3.client(
            's3',
            aws_access_key_id=settings.AWS_ACCESS_KEY_ID,
            aws_secret_access_key=settings.AWS_SECRET_ACCESS_KEY,
            region_name=settings.AWS_REGION
        )
        self.bucket_name = settings.S3_BUCKET_NAME
    
    def generate_s3_key(self, user_id: UUID, file_id: UUID, filename: str) -> str:
        """
        Generate S3 object key for a file
        Format: users/{user_id}/files/{file_id}-{filename}
        """
        # Sanitize filename
        safe_filename = filename.replace('/', '_').replace('\\', '_')
        return f"users/{user_id}/files/{file_id}-{safe_filename}"
    
    def generate_presigned_post(
        self,
        s3_key: str,
        file_type: str,
        max_file_size: int = 100 * 1024 * 1024,  # 100MB default
        expires_in: int = 3600
    ) -> Dict:
        """
        Generate presigned POST URL for browser upload
        
        Args:
            s3_key: S3 object key
            file_type: MIME type
            max_file_size: Maximum allowed file size in bytes
            expires_in: URL expiration in seconds
            
        Returns:
            Dict with 'url' and 'fields' for browser POST request
        """
        try:
            conditions = [
                {"bucket": self.bucket_name},
                {"key": s3_key},
                ["content-length-range", 0, max_file_size],
                ["starts-with", "$Content-Type", ""]
            ]
            
            response = self.s3_client.generate_presigned_post(
                Bucket=self.bucket_name,
                Key=s3_key,
                Fields={
                    "Content-Type": file_type
                },
                Conditions=conditions,
                ExpiresIn=expires_in
            )
            
            logger.info(f"Generated presigned POST for {s3_key}")
            return response
            
        except ClientError as e:
            logger.error(f"Error generating presigned POST: {e}")
            raise
    
    def generate_presigned_get(
        self,
        s3_key: str,
        filename: Optional[str] = None,
        expires_in: int = 900  # 15 minutes
    ) -> str:
        """
        Generate presigned GET URL for file download
        
        Args:
            s3_key: S3 object key
            filename: Optional filename for Content-Disposition header
            expires_in: URL expiration in seconds
            
        Returns:
            Presigned URL string
        """
        try:
            params = {
                'Bucket': self.bucket_name,
                'Key': s3_key
            }
            
            # Add Content-Disposition for download with specific filename
            if filename:
                params['ResponseContentDisposition'] = f'attachment; filename="{filename}"'
            
            url = self.s3_client.generate_presigned_url(
                'get_object',
                Params=params,
                ExpiresIn=expires_in
            )
            
            logger.info(f"Generated presigned GET for {s3_key}")
            return url
            
        except ClientError as e:
            logger.error(f"Error generating presigned GET: {e}")
            raise
    
    def check_file_exists(self, s3_key: str) -> bool:
        """
        Check if file exists in S3
        
        Args:
            s3_key: S3 object key
            
        Returns:
            True if file exists, False otherwise
        """
        try:
            self.s3_client.head_object(Bucket=self.bucket_name, Key=s3_key)
            return True
        except ClientError as e:
            if e.response['Error']['Code'] == '404':
                return False
            raise
    
    def get_file_size(self, s3_key: str) -> Optional[int]:
        """
        Get file size in bytes
        
        Args:
            s3_key: S3 object key
            
        Returns:
            File size in bytes or None if not found
        """
        try:
            response = self.s3_client.head_object(Bucket=self.bucket_name, Key=s3_key)
            return response['ContentLength']
        except ClientError as e:
            if e.response['Error']['Code'] == '404':
                return None
            raise
    
    def delete_file(self, s3_key: str) -> bool:
        """
        Delete file from S3
        
        Args:
            s3_key: S3 object key
            
        Returns:
            True if deleted successfully
        """
        try:
            self.s3_client.delete_object(Bucket=self.bucket_name, Key=s3_key)
            logger.info(f"Deleted {s3_key} from S3")
            return True
        except ClientError as e:
            logger.error(f"Error deleting {s3_key}: {e}")
            return False
    
    def download_file_to_memory(self, s3_key: str) -> Optional[bytes]:
        """
        Download file content to memory
        
        Args:
            s3_key: S3 object key
            
        Returns:
            File content as bytes or None if error
        """
        try:
            response = self.s3_client.get_object(Bucket=self.bucket_name, Key=s3_key)
            return response['Body'].read()
        except ClientError as e:
            logger.error(f"Error downloading {s3_key}: {e}")
            return None


# Singleton instance
s3_client = S3Client()


@lru_cache()
def get_s3_client() -> S3Client:
    """
    Get singleton S3Client instance
    
    Returns:
        S3Client instance
    """
    return s3_client
