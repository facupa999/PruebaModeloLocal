"""Job repository for processing job data access."""
from typing import List, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.repositories.base import BaseRepository
from app.models.job import ProcessingJob


class JobRepository(BaseRepository[ProcessingJob]):
    """Repository for processing job operations."""

    model = ProcessingJob

    async def get(self, id: int) -> Optional[ProcessingJob]:
        """Get job by ID."""
        stmt = select(self.model).where(self.model.id == id)
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def get_by_study(self, study_id: int) -> List[ProcessingJob]:
        """Get all jobs for a study."""
        stmt = select(self.model).where(self.model.study_id == study_id).order_by(
            self.model.created_at.desc()
        )
        result = await self.db.execute(stmt)
        return result.scalars().all()

    async def get_all(self, status: str = None, limit: int = None, offset: int = None) -> List[ProcessingJob]:
        """Get all jobs with optional filtering."""
        stmt = select(self.model)

        if status:
            stmt = stmt.where(self.model.status == status)

        result = await self.db.execute(stmt)
        jobs = result.scalars().all()

        if limit is not None:
            jobs = jobs[:limit]
        if offset is not None:
            jobs = jobs[offset:]

        return jobs

    async def create(self, study_id: int, user_id: int, **kwargs) -> ProcessingJob:
        """Create a new processing job."""
        job = self.model(
            study_id=study_id,
            user_id=user_id,
            **kwargs
        )
        self.db.add(job)
        await self.db.flush()
        await self.db.refresh(job)
        return job

    async def update(self, id: int, **kwargs) -> Optional[ProcessingJob]:
        """Update job by ID."""
        job = await self.get(id)
        if job:
            for key, value in kwargs.items():
                if hasattr(job, key):
                    setattr(job, key, value)
            await self.db.flush()
            await self.db.refresh(job)
        return job

    async def delete(self, id: int) -> bool:
        """Delete job by ID."""
        job = await self.get(id)
        if job:
            await self.db.delete(job)
            await self.db.flush()
            return True
        return False
