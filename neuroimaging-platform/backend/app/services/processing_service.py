"""Processing service for image processing business logic."""
from typing import Optional
from sqlalchemy.orm import Session
from app.models.job import ProcessingJob, JobStatus
from app.repositories.job_repository import JobRepository
from app.services.file_service import FileService


class ProcessingService:
    """Service for image processing operations."""
    
    def __init__(self, db: Session, job_repo: JobRepository, file_service: FileService):
        self.db = db
        self.job_repo = job_repo
        self.file_service = file_service
    
    def start_processing(self, job_id: int) -> Optional[ProcessingJob]:
        """Start processing a job."""
        job = self.job_repo.get(job_id)
        if not job:
            return None
        
        job.status = JobStatus.PROCESSING
        job.started_at = None
        self.db.commit()
        self.db.refresh(job)
        return job
    
    def complete_processing(self, job_id: int, result_path: str) -> Optional[ProcessingJob]:
        """Complete processing of a job."""
        job = self.job_repo.get(job_id)
        if not job:
            return None
        
        job.status = JobStatus.COMPLETED
        job.completed_at = None
        job.result_path = result_path
        job.error_message = None
        self.db.commit()
        self.db.refresh(job)
        return job
    
    def fail_processing(self, job_id: int, error_message: str) -> Optional[ProcessingJob]:
        """Fail processing of a job."""
        job = self.job_repo.get(job_id)
        if not job:
            return None
        
        job.status = JobStatus.FAILED
        job.completed_at = None
        job.error_message = error_message
        self.db.commit()
        self.db.refresh(job)
        return job
