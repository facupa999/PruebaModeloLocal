"""
Study routes.
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.database.session import get_db_session
from app.schemas.study import (
    StudyCreate, StudyUpdate, StudyResponse, StudyDetailResponse,
    StudyListResponse, StudyUpload, StudySeriesResponse, StudyImageResponse
)
from app.services.study_service import StudyService
import structlog

router = APIRouter(prefix="/studies", tags=["Studies"])

logger = structlog.get_logger()


@router.post("/", response_model=StudyResponse, status_code=status.HTTP_201_CREATED)
async def create_study(
    study_data: StudyCreate,
    db: AsyncSession = Depends(get_db_session)
):
    """
    Create a new study.
    
    - **patient_id**: Patient ID
    - **patient_name**: Optional patient name
    - **study_instance_uid**: Study Instance UID (DICOM)
    - **series_instance_uid**: Optional Series Instance UID
    - **modality**: Modality (MR, CT, PET, etc.)
    - **acquisition_date**: Optional acquisition date
    - **study_date**: Optional study date
    - **referring_physician**: Optional referring physician
    - **institution_name**: Optional institution name
    - **description**: Optional description
    
    Returns:
        Created study object
    """
    try:
        study_service = StudyService(db)
        study = await study_service.create(study_data)
        return study
    except Exception as e:
        logger.error(f"Failed to create study: {e}")
        raise


@router.get("/", response_model=StudyListResponse)
async def list_studies(
    page: int = 1,
    page_size: int = 20,
    modality: str = None,
    status: str = None,
    db: AsyncSession = Depends(get_db_session)
):
    """
    List all studies with pagination.
    
    - **page**: Page number (default: 1)
    - **page_size**: Items per page (default: 20)
    - **modality**: Filter by modality
    - **status**: Filter by status
    
    Returns:
        Paginated list of studies
    """
    try:
        study_service = StudyService(db)
        studies, total = await study_service.list(
            page=page,
            page_size=page_size,
            modality=modality,
            status=status
        )
        return StudyListResponse(
            studies=studies,
            total=total,
            page=page,
            page_size=page_size,
            total_pages=(total + page_size - 1) // page_size
        )
    except Exception as e:
        logger.error(f"Failed to list studies: {e}")
        raise


@router.get("/{study_id}", response_model=StudyDetailResponse)
async def get_study(
    study_id: int,
    db: AsyncSession = Depends(get_db_session)
):
    """
    Get study by ID.
    
    - **study_id**: Study ID
    
    Returns:
        Study details with series and images
    """
    try:
        study_service = StudyService(db)
        study = await study_service.get_by_id(study_id)
        
        if not study:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Study not found",
            )
        
        return study
    except Exception as e:
        logger.error(f"Failed to get study: {e}")
        raise


@router.put("/{study_id}", response_model=StudyResponse)
async def update_study(
    study_id: int,
    study_data: StudyUpdate,
    db: AsyncSession = Depends(get_db_session)
):
    """
    Update study.
    
    - **study_id**: Study ID
    - **patient_name**: Optional patient name
    - **study_instance_uid**: Optional study UID
    - **modality**: Optional modality
    - **acquisition_date**: Optional acquisition date
    - **study_date**: Optional study date
    - **referring_physician**: Optional referring physician
    - **institution_name**: Optional institution name
    - **description**: Optional description
    
    Returns:
        Updated study
    """
    try:
        study_service = StudyService(db)
        study = await study_service.update(study_id, study_data)
        
        if not study:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Study not found",
            )
        
        return study
    except Exception as e:
        logger.error(f"Failed to update study: {e}")
        raise


@router.delete("/{study_id}", response_model=dict)
async def delete_study(
    study_id: int,
    db: AsyncSession = Depends(get_db_session)
):
    """
    Delete study.
    
    - **study_id**: Study ID
    
    Returns:
        Deletion confirmation
    """
    try:
        study_service = StudyService(db)
        result = await study_service.delete(study_id)
        
        if not result:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Study not found",
            )
        
        return {"message": "Study deleted successfully"}
    except Exception as e:
        logger.error(f"Failed to delete study: {e}")
        raise


@router.post("/{study_id}/upload", response_model=dict)
async def upload_file(
    study_id: int,
    file_data: StudyUpload,
    db: AsyncSession = Depends(get_db_session)
):
    """
    Upload file to study.
    
    - **study_id**: Study ID
    - **file**: File content
    - **original_filename**: Original filename
    
    Returns:
        Upload confirmation
    """
    try:
        study_service = StudyService(db)
        result = await study_service.upload_file(study_id, file_data)
        
        if not result["success"]:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=result.get("error", "Upload failed"),
            )
        
        return result
    except Exception as e:
        logger.error(f"Failed to upload file: {e}")
        raise


@router.get("/{study_id}/series", response_model=list)
async def list_series(
    study_id: int,
    db: AsyncSession = Depends(get_db_session)
):
    """
    List series for study.
    
    - **study_id**: Study ID
    
    Returns:
        List of series
    """
    try:
        study_service = StudyService(db)
        series = await study_service.list_series(study_id)
        return series
    except Exception as e:
        logger.error(f"Failed to list series: {e}")
        raise


@router.get("/{study_id}/images", response_model=list)
async def list_images(
    study_id: int,
    db: AsyncSession = Depends(get_db_session)
):
    """
    List images for study.
    
    - **study_id**: Study ID
    
    Returns:
        List of images
    """
    try:
        study_service = StudyService(db)
        images = await study_service.list_images(study_id)
        return images
    except Exception as e:
        logger.error(f"Failed to list images: {e}")
        raise
