"""File service for file upload/download operations."""
import os
from typing import Optional
from sqlalchemy.orm import Session
from app.utils.file_utils import validate_file, save_file, delete_file


class FileService:
    """Service for file operations."""
    
    def __init__(self, storage_path: str = "./uploads", max_size_mb: int = 500):
        self.storage_path = storage_path
        self.max_size_mb = max_size_mb
    
    def validate_file(self, file) -> dict:
        """Validate uploaded file."""
        return validate_file(file, max_size=self.max_size_mb)
    
    def save_file(self, file, filename: str) -> str:
        """Save uploaded file to storage."""
        return save_file(file, filename, storage_path=self.storage_path)
    
    def delete_file(self, filename: str) -> bool:
        """Delete file from storage."""
        return delete_file(filename, storage_path=self.storage_path)
    
    def get_file_path(self, filename: str) -> Optional[str]:
        """Get full path to stored file."""
        return os.path.join(self.storage_path, filename) if filename else None
