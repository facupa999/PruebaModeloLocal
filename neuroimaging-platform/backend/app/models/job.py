"""Job models for processing tasks."""
from datetime import datetime
from enum import Enum
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Text, Enum as SQLEnum
from sqlalchemy.orm import relationship
from app.models.base import Base


class JobStatus(str, Enum):
    """Processing job status."""
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class ProcessingJob(Base):
    """Model for image processing jobs."""
    __tablename__ = "processing_jobs"

    id = Column(Integer, primary_key=True, index=True)
    study_id = Column(Integer, ForeignKey("studies.id"), nullable=False, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True, index=True)
    status = Column(String(50), nullable=False, default=JobStatus.PENDING)
    priority = Column(Integer, default=1)
    algorithm_version = Column(String(50), default="1.0.0")
    parameters = Column(String(1000), nullable=True)  # JSON string or None
    input_file_path = Column(String(1000), nullable=True)
    started_at = Column(DateTime, nullable=True)
    completed_at = Column(DateTime, nullable=True)
    error_message = Column(Text, nullable=True)
    result_path = Column(String(1000), nullable=True)
    created_at = Column(DateTime, server_default=datetime.utcnow)
    updated_at = Column(DateTime, server_default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    study = relationship("Study", back_populates="processing_jobs")
    user = relationship("User", back_populates="jobs", foreign_keys=[user_id])
