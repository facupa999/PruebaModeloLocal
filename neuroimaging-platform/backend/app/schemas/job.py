"""
Processing job schemas (DTOs).
"""
from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, Field, field_validator
from app.config import settings


# =============================================================================
# Request Schemas
# =============================================================================


class JobCreate(BaseModel):
    """Processing job creation request."""
    study_id: int = Field(..., description="Study ID")
    priority: int = Field(default=5, ge=1, le=10, description="Priority (1-10)")
    algorithm_version: Optional[str] = Field(None, max_length=50)
    parameters: Optional[dict] = Field(None, description="Processing parameters")
    
    @field_validator('priority')
    @classmethod
    def validate_priority(cls, v: int) -> int:
        """Validate priority range."""
        if v < 1 or v > 10:
            raise ValueError('Priority must be between 1 and 10')
        return v


class JobUpdate(BaseModel):
    """Job update request (partial update)."""
    priority: Optional[int] = None
    
    @field_validator('priority')
    @classmethod
    def validate_priority(cls, v: Optional[int]) -> Optional[int]:
        """Validate priority if provided."""
        if v is not None:
            if v < 1 or v > 10:
                raise ValueError('Priority must be between 1 and 10')
        return v


# =============================================================================
# Response Schemas
# =============================================================================


class ProcessingJobResponse(BaseModel):
    """Processing job response."""
    id: int
    study_id: int
    user_id: Optional[int] = None
    status: str
    priority: int
    algorithm_version: Optional[str] = None
    parameters: Optional[dict] = None
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    error_message: Optional[str] = None
    result_path: Optional[str] = None
    input_file_path: Optional[str] = None
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class ProcessingJobDetailResponse(ProcessingJobResponse):
    """Job detail response with study info."""
    study: Optional['StudyResponse'] = None
    
    class Config:
        from_attributes = True


class ProcessingJobListResponse(BaseModel):
    """Job list response."""
    jobs: List[ProcessingJobResponse] = []
    total: int
    page: int
    page_size: int
    total_pages: int
    
    class Config:
        from_attributes = True


# =============================================================================
# Status Schemas
# =============================================================================


class JobStatusResponse(BaseModel):
    """Job status response."""
    job_id: int
    status: str
    progress: Optional[int] = None
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    error_message: Optional[str] = None
    result_path: Optional[str] = None


class JobProgressUpdate(BaseModel):
    """Job progress update."""
    job_id: int
    progress: int = Field(ge=0, le=100)
    status: str
    message: Optional[str] = None
