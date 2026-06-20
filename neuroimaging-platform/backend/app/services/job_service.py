"""Job service for processing job business logic."""
from datetime import datetime
from typing import List, Optional, Tuple
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from app.models.job import ProcessingJob, JobStatus
from app.models.study import Study
from app.repositories.job_repository import JobRepository
from app.repositories.study_repository import StudyRepository
from app.repositories.user_repository import UserRepository
from app.exceptions.base import NotFoundException, ValidationException
import structlog

logger = structlog.get_logger()


class JobService:
    """Service for processing job operations."""

    def __init__(self, db: AsyncSession):
        self.db = db
        self.job_repo = JobRepository(db)
        self.study_repo = StudyRepository(db)
        self.user_repo = UserRepository(db)

    async def create(self, job_data) -> ProcessingJob:
        """
        Create a new processing job.

        Args:
            job_data: Job creation data

        Returns:
            Created job object
        """
        # Validate study exists
        study = await self.study_repo.get_by_id(job_data.study_id)
        if not study:
            raise NotFoundException("Study not found")

        # Create job
        job = ProcessingJob(
            study_id=job_data.study_id,
            user_id=job_data.user_id,
            priority=job_data.priority,
            algorithm_version=job_data.algorithm_version,
            parameters=job_data.parameters
        )

        self.db.add(job)
        await self.db.flush()
        await self.db.refresh(job)

        logger.info(
            "job_created",
            job_id=job.id,
            study_id=job.study_id,
            priority=job.priority
        )

        return job

    async def get_by_id(self, id: int) -> Optional[ProcessingJob]:
        """Get job by ID."""
        job = await self.job_repo.get(id)
        return job

    async def list(
        self,
        page: int = 1,
        page_size: int = 20,
        status: str = None,
        study_id: int = None
    ) -> Tuple[List[ProcessingJob], int]:
        """List jobs with pagination."""
        # Build query
        query = select(ProcessingJob)

        if status:
            query = query.where(ProcessingJob.status == status)

        if study_id:
            query = query.where(ProcessingJob.study_id == study_id)

        # Execute query
        result = await self.db.execute(query)
        jobs = result.scalars().all()

        # Get total count
        if status:
            total_query = select(func.count()).where(ProcessingJob.status == status)
        else:
            total_query = select(func.count())

        if study_id:
            total_query = total_query.where(ProcessingJob.study_id == study_id)

        total_query = total_query.select_from(ProcessingJob)
        total_result = await self.db.execute(total_query)
        total = total_result.scalar() or 0

        return list(jobs), total

    async def update(self, id: int, **kwargs) -> Optional[ProcessingJob]:
        """Update job by ID."""
        job = await self.job_repo.get(id)

        if not job:
            return None

        for key, value in kwargs.items():
            if hasattr(job, key):
                setattr(job, key, value)

        await self.db.flush()
        await self.db.refresh(job)

        logger.info(
            "job_updated",
            job_id=id
        )

        return job

    async def cancel(self, id: int) -> bool:
        """Cancel a processing job."""
        job = await self.job_repo.get(id)

        if not job:
            return False

        # Only allow cancelling pending or processing jobs
        if job.status not in [JobStatus.PENDING, JobStatus.PROCESSING]:
            raise ValidationException(
                "Cannot cancel job",
                errors=["Job status not cancellable"]
            )

        job.status = JobStatus.CANCELLED
        await self.db.flush()
        await self.db.refresh(job)

        logger.info(
            "job_cancelled",
            job_id=id
        )

        return True
