"""Study repository for study data access."""
from typing import List, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from app.repositories.base import BaseRepository
from app.models.study import Study


class StudyRepository(BaseRepository[Study]):
    """Repository for study operations."""

    model = Study

    async def get(self, id: int) -> Optional[Study]:
        """Get study by ID."""
        stmt = select(self.model).where(self.model.id == id)
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def get_by_patient_id(self, patient_id: str) -> List[Study]:
        """Get studies by patient ID."""
        stmt = select(self.model).where(self.model.patient_id == patient_id)
        result = await self.db.execute(stmt)
        return result.scalars().all()

    async def get_all(self, limit: int = None, offset: int = None, **kwargs) -> List[Study]:
        """Get all studies with optional filtering."""
        stmt = select(self.model)

        # Apply filters from kwargs
        for field, value in kwargs.items():
            if hasattr(self.model, field):
                stmt = stmt.where(func.lower(getattr(self.model, field)).like(f"%{value.lower()}%"))

        result = await self.db.execute(stmt)
        studies = result.scalars().all()

        if limit is not None:
            studies = studies[:limit]
        if offset is not None:
            studies = studies[offset:]

        return studies

    async def create(self, **kwargs) -> Study:
        """Create a new study."""
        study = self.model(**kwargs)
        self.db.add(study)
        await self.db.flush()
        await self.db.refresh(study)
        return study

    async def update(self, id: int, **kwargs) -> Optional[Study]:
        """Update study by ID."""
        study = await self.get(id)
        if study:
            for key, value in kwargs.items():
                if hasattr(study, key):
                    setattr(study, key, value)
            await self.db.flush()
            await self.db.refresh(study)
        return study

    async def delete(self, id: int) -> bool:
        """Delete study by ID."""
        study = await self.get(id)
        if study:
            await self.db.delete(study)
            await self.db.flush()
            return True
        return False
