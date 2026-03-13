"""Celery application entry point"""
from app.workers.file_vectorization import celery_app

# Re-export for easy import
__all__ = ['celery_app']
