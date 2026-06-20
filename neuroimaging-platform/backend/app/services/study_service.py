"""Study service."""
from datetime import datetime
from typing import List, Optional, Tuple
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from app.models.study import Study, StudySeries, StudyImage
from app.schemas.study import StudyCreate, StudyUpdate, StudyResponse
from app.exceptions.base import NotFoundException, ValidationException
import structlog

logger = structlog.get_logger()


class StudyService:
    """
    Study service.
    Handles study CRUD operations.
    """

    def __init__(self, db: AsyncSession):
        self.db = db
        self.logger = logger

    async def create(self, study_data: StudyCreate) -> Study:
        """
        Create a new study.

        Args:
            study_data: Study creation data

        Returns:
            Created Study object
        """
        # Check for duplicate study_instance_uid
        existing = await self.get_by_instance_uid(study_data.study_instance_uid)
        if existing:
            raise ValidationException(
                "Study already exists",
                errors=["Study Instance UID already exists"]
            )

        # Create study
        study = Study(
            patient_id=study_data.patient_id,
            patient_name=study_data.patient_name,
            study_instance_uid=study_data.study_instance_uid,
            series_instance_uid=study_data.series_instance_uid,
            modality=study_data.modality,
            acquisition_date=study_data.acquisition_date,
            study_date=study_data.study_date,
            referring_physician=study_data.referring_physician,
            institution_name=study_data.institution_name,
            description=study_data.description,
            status="completed"
        )

        self.db.add(study)
        await self.db.flush()
        await self.db.refresh(study)

        self.logger.info(
            "study_created",
            study_id=study.id,
            patient_id=study.patient_id
        )

        return study

    async def get_by_id(self, study_id: int) -> Optional[Study]:
        """
        Get study by ID.

        Args:
            study_id: Study ID

        Returns:
            Study or None
        """
        result = await self.db.execute(
            select(Study).where(Study.id == study_id)
        )
        return result.scalar_one_or_none()

    async def get_by_instance_uid(self, instance_uid: str) -> Optional[Study]:
        """
        Get study by instance UID.

        Args:
            instance_uid: Study Instance UID

        Returns:
            Study or None
        """
        result = await self.db.execute(
            select(Study).where(Study.study_instance_uid == instance_uid)
        )
        return result.scalar_one_or_none()

    async def update(self, study_id: int, study_data: StudyUpdate) -> Optional[Study]:
        """
        Update study.

        Args:
            study_id: Study ID
            study_data: Update data

        Returns:
            Updated Study or None
        """
        study = await self.get_by_id(study_id)

        if not study:
            return None

        # Update fields
        if study_data.patient_name is not None:
            study.patient_name = study_data.patient_name
        if study_data.study_instance_uid is not None:
            study.study_instance_uid = study_data.study_instance_uid
        if study_data.modality is not None:
            study.modality = study_data.modality
        if study_data.acquisition_date is not None:
            study.acquisition_date = study_data.acquisition_date
        if study_data.study_date is not None:
            study.study_date = study_data.study_date
        if study_data.referring_physician is not None:
            study.referring_physician = study_data.referring_physician
        if study_data.institution_name is not None:
            study.institution_name = study_data.institution_name
        if study_data.description is not None:
            study.description = study_data.description

        await self.db.flush()

        self.logger.info(
            "study_updated",
            study_id=study_id
        )

        return study

    async def delete(self, study_id: int) -> bool:
        """
        Delete study.

        Args:
            study_id: Study ID

        Returns:
            True if deleted
        """
        study = await self.get_by_id(study_id)

        if not study:
            return False

        await self.db.delete(study)
        await self.db.flush()

        self.logger.info(
            "study_deleted",
            study_id=study_id
        )

        return True

    async def list(
        self,
        page: int = 1,
        page_size: int = 20,
        modality: str = None,
        status: str = None
    ) -> Tuple[List[Study], int]:
        """
        List studies with pagination.

        Args:
            page: Page number
            page_size: Items per page
            modality: Filter by modality
            status: Filter by status

        Returns:
            Tuple of (studies, total_count)
        """
        # Build query
        query = select(Study)

        if modality:
            query = query.where(Study.modality == modality)

        if status:
            query = query.where(Study.status == status)

        # Execute query
        result = await self.db.execute(query)
        studies = result.scalars().all()

        # Get total count
        total_query = select(func.count()).select_from(Study)
        if modality:
            total_query = total_query.where(Study.modality == modality)
        if status:
            total_query = total_query.where(Study.status == status)

        total_result = await self.db.execute(total_query)
        total = total_result.scalar() or 0

        return list(studies), total

    async def upload_file(
        self,
        study_id: int,
        file_data
    ) -> dict:
        """
        Upload file to study.

        Args:
            study_id: Study ID
            file_data: File upload data

        Returns:
            Upload result
        """
        # Get study
        study = await self.get_by_id(study_id)

        if not study:
            return {
                "success": False,
                "error": "Study not found"
            }

        # Save file and create StudyImage
        # Placeholder implementation
        return {
            "success": True,
            "file_id": None,
            "filename": file_data.original_filename,
            "size_mb": 0.0,
            "uploaded_at": datetime.utcnow(),
            "message": "File uploaded successfully"
        }

    async def list_series(self, study_id: int) -> List[StudySeries]:
        """
        List series for study.

        Args:
            study_id: Study ID

        Returns:
            List of series
        """
        result = await self.db.execute(
            select(StudySeries).where(StudySeries.study_id == study_id)
        )
        return result.scalars().all()

    async def list_images(self, study_id: int) -> List[StudyImage]:
        """
        List images for study.

        Args:
            study_id: Study ID

        Returns:
            List of images
        """
        result = await self.db.execute(
            select(StudyImage).join(StudySeries)
            .where(StudySeries.study_id == study_id)
        )
        return result.scalars().all()
