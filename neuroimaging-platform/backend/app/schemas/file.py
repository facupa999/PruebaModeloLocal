"""
File upload schemas.
"""
from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field


class FileUploadRequest(BaseModel):
    """File upload request."""
    file: bytes = Field(..., description="File content")
    original_filename: str = Field(..., description="Original filename")
    study_id: int = Field(..., description="Study ID")


class FileUploadResponse(BaseModel):
    """File upload response."""
    success: bool
    file_id: Optional[int] = None
    filename: Optional[str] = None
    size_mb: Optional[float] = None
    uploaded_at: Optional[datetime] = None
    message: Optional[str] = None
    error: Optional[str] = None


class FileListResponse(BaseModel):
    """File list response."""
    files: list = []
    total: int
    page: int
    page_size: int
    total_pages: int
