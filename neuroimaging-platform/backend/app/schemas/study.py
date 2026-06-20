"""
Study schemas (DTOs).
"""
from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, Field, field_validator
from app.config import settings


# =============================================================================
# Request Schemas
# =============================================================================


class StudyCreate(BaseModel):
    """Study creation request."""
    patient_id: str = Field(..., min_length=1, description="Patient ID")
    patient_name: Optional[str] = Field(None, max_length=255, description="Patient name")
    study_instance_uid: str = Field(..., description="Study Instance UID")
    series_instance_uid: Optional[str] = Field(None, description="Series Instance UID")
    modality: str = Field(default="MR", description="Modality (MR, CT, PET)")
    acquisition_date: Optional[datetime] = None
    study_date: Optional[datetime] = None
    referring_physician: Optional[str] = Field(None, max_length=255)
    institution_name: Optional[str] = Field(None, max_length=255)
    description: Optional[str] = Field(None)
    
    @field_validator('modality')
    @classmethod
    def validate_modality(cls, v: str) -> str:
        """Validate modality."""
        valid_modalities = ['MR', 'CT', 'PET', 'US', 'XRAY', 'NM']
        if v.upper() not in valid_modalities:
            raise ValueError(f'Modality must be one of: {", ".join(valid_modalities)}')
        return v.upper()


class StudyUpdate(BaseModel):
    """Study update request (partial update)."""
    patient_name: Optional[str] = None
    study_instance_uid: Optional[str] = None
    modality: Optional[str] = None
    acquisition_date: Optional[datetime] = None
    study_date: Optional[datetime] = None
    referring_physician: Optional[str] = None
    institution_name: Optional[str] = None
    description: Optional[str] = None


class StudyUpload(BaseModel):
    """File upload request."""
    file: bytes = Field(..., description="File content")
    original_filename: str = Field(..., description="Original filename")


# =============================================================================
# Response Schemas
# =============================================================================


class StudyResponse(BaseModel):
    """Study response."""
    id: int
    patient_id: str
    patient_name: Optional[str] = None
    study_instance_uid: str
    series_instance_uid: Optional[str] = None
    modality: str
    acquisition_date: Optional[datetime] = None
    study_date: Optional[datetime] = None
    referring_physician: Optional[str] = None
    institution_name: Optional[str] = None
    description: Optional[str] = None
    status: str
    created_by: Optional[int] = None
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class StudyDetailResponse(StudyResponse):
    """Study detail response with series and images."""
    series: List['StudySeriesResponse'] = []
    images: List['StudyImageResponse'] = []
    jobs: List['ProcessingJobResponse'] = []
    
    class Config:
        from_attributes = True


class StudyListResponse(BaseModel):
    """Study list response."""
    studies: List[StudyResponse] = []
    total: int
    page: int
    page_size: int
    total_pages: int
    
    class Config:
        from_attributes = True


# =============================================================================
# Series Schemas
# =============================================================================


class StudySeriesResponse(BaseModel):
    """Study series response."""
    id: int
    study_id: int
    series_number: int
    modality: str
    protocol_name: Optional[str] = None
    description: Optional[str] = None
    instance_uid: str
    created_at: datetime
    
    class Config:
        from_attributes = True


# =============================================================================
# Image Schemas
# =============================================================================


class StudyImageResponse(BaseModel):
    """Study image response."""
    id: int
    series_id: int
    image_index: int
    sop_instance_uid: str
    media_type: Optional[str] = None
    file_path: Optional[str] = None
    file_size: Optional[int] = None
    created_at: datetime
    
    class Config:
        from_attributes = True


# =============================================================================
# File Schemas
# =============================================================================


class FileUploadResponse(BaseModel):
    """File upload response."""
    file_id: int
    filename: str
    size_mb: float
    uploaded_at: datetime
    status: str


class FileListResponse(BaseModel):
    """File list response."""
    files: List[dict] = []
    total: int
