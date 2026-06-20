"""
Processing job routes.
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.database.session import get_db_session
from app.schemas.job import (
    JobCreate, JobUpdate, ProcessingJobResponse, ProcessingJobListResponse,
    ProcessingJobDetailResponse, JobStatusResponse, JobProgressUpdate
)
from app.services.job_service import JobService
from app.tasks.processing import (
    process_image,
    normalize_job,
    segment_job,
    filter_job,
    register_job,
    phantom_job,
)
import structlog

router = APIRouter(prefix="/jobs", tags=["Jobs"])

logger = structlog.get_logger()


@router.post("/", response_model=ProcessingJobResponse, status_code=status.HTTP_202_ACCEPTED)
async def create_job(
    job_data: JobCreate,
    db: AsyncSession = Depends(get_db_session)
):
    """
    Create a new processing job.
    
    - **study_id**: Study ID
    - **priority**: Priority (1-10, default: 5)
    - **algorithm_version**: Optional algorithm version
    - **parameters**: Optional processing parameters
    
    Returns:
        Created job object
    
    Response:
        Status: 202 Accepted (async processing)
    """
    try:
        job_service = JobService(db)
        job = await job_service.create(job_data)
        
        return ProcessingJobResponse.model_validate(job)
    except Exception as e:
        logger.error(f"Failed to create job: {e}")
        raise


@router.get("/", response_model=ProcessingJobListResponse)
async def list_jobs(
    page: int = 1,
    page_size: int = 20,
    status: str = None,
    study_id: int = None,
    db: AsyncSession = Depends(get_db_session)
):
    """
    List all processing jobs with pagination.
    
    - **page**: Page number (default: 1)
    - **page_size**: Items per page (default: 20)
    - **status**: Filter by status (pending, processing, completed, failed)
    - **study_id**: Filter by study ID
    
    Returns:
        Paginated list of jobs
    """
    try:
        job_service = JobService(db)
        jobs, total = await job_service.list(
            page=page,
            page_size=page_size,
            status=status,
            study_id=study_id
        )
        return ProcessingJobListResponse(
            jobs=jobs,
            total=total,
            page=page,
            page_size=page_size,
            total_pages=(total + page_size - 1) // page_size
        )
    except Exception as e:
        logger.error(f"Failed to list jobs: {e}")
        raise


@router.get("/{job_id}", response_model=ProcessingJobDetailResponse)
async def get_job(
    job_id: int,
    db: AsyncSession = Depends(get_db_session)
):
    """
    Get job by ID.
    
    - **job_id**: Job ID
    
    Returns:
        Job details
    """
    try:
        job_service = JobService(db)
        job = await job_service.get_by_id(job_id)
        
        if not job:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Job not found",
            )
        
        return ProcessingJobDetailResponse.model_validate(job)
    except Exception as e:
        logger.error(f"Failed to get job: {e}")
        raise


@router.put("/{job_id}", response_model=ProcessingJobResponse)
async def update_job(
    job_id: int,
    job_data: JobUpdate,
    db: AsyncSession = Depends(get_db_session)
):
    """
    Update job.
    
    - **job_id**: Job ID
    - **priority**: Optional new priority
    
    Returns:
        Updated job
    """
    try:
        job_service = JobService(db)
        job = await job_service.update(job_id, job_data)
        
        if not job:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Job not found",
            )
        
        return ProcessingJobResponse.model_validate(job)
    except Exception as e:
        logger.error(f"Failed to update job: {e}")
        raise


@router.delete("/{job_id}", response_model=dict)
async def cancel_job(
    job_id: int,
    db: AsyncSession = Depends(get_db_session)
):
    """
    Cancel processing job.
    
    - **job_id**: Job ID
    
    Returns:
        Cancellation confirmation
    """
    try:
        job_service = JobService(db)
        result = await job_service.cancel(job_id)
        
        if not result:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Job not found",
            )
        
        return {"message": "Job cancelled successfully"}
    except Exception as e:
        logger.error(f"Failed to cancel job: {e}")
        raise


@router.get("/{job_id}/status", response_model=JobStatusResponse)
async def get_job_status(
    job_id: int,
    db: AsyncSession = Depends(get_db_session)
):
    """
    Get job status.

    - **job_id**: Job ID

    Returns:
        Job status information
    """
    try:
        job_service = JobService(db)
        job = await job_service.get_by_id(job_id)

        if not job:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Job not found",
            )

        return JobStatusResponse(
            job_id=job.id,
            status=job.status.value,
            progress=None,  # Would be set by Celery
            started_at=job.started_at,
            completed_at=job.completed_at,
            error_message=job.error_message,
            result_path=job.result_path
        )
    except Exception as e:
        logger.error(f"Failed to get job status: {e}")
        raise


# == Processing endpoints ==


@router.post("/{job_id}/normalize")
async def run_normalize(
    job_id: int,
    method: str = "zscore",
    db: AsyncSession = Depends(get_db_session)
):
    """
    Run normalization processing.

    - **job_id**: Job ID
    - **method**: Normalization method (zscore, minmax, percentile, int16)

    Returns:
        Task ID for tracking progress
    """
    try:
        job_service = JobService(db)
        job = await job_service.get_by_id(job_id)

        if not job:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Job not found",
            )

        task_id = normalize_job.delay(job_id, method=method)

        return {
            "success": True,
            "message": "Normalization task started",
            "task_id": task_id,
            "job_id": job_id,
        }
    except Exception as e:
        logger.error(f"Failed to start normalization: {e}")
        raise


@router.post("/{job_id}/segment")
async def run_segment(
    job_id: int,
    method: str = "threshold",
    threshold: float = 0.5,
    db: AsyncSession = Depends(get_db_session)
):
    """
    Run segmentation processing.

    - **job_id**: Job ID
    - **method**: Segmentation method (threshold, region_growing, random_walk)
    - **threshold**: Threshold for simple thresholding

    Returns:
        Task ID for tracking progress
    """
    try:
        job_service = JobService(db)
        job = await job_service.get_by_id(job_id)

        if not job:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Job not found",
            )

        task_id = segment_job.delay(job_id, method=method, threshold=threshold)

        return {
            "success": True,
            "message": "Segmentation task started",
            "task_id": task_id,
            "job_id": job_id,
        }
    except Exception as e:
        logger.error(f"Failed to start segmentation: {e}")
        raise


@router.post("/{job_id}/filter")
async def run_filter(
    job_id: int,
    method: str = "gaussian",
    sigma: float = 1.0,
    db: AsyncSession = Depends(get_db_session)
):
    """
    Run filtering processing.

    - **job_id**: Job ID
    - **method**: Filter type (gaussian, wiener, anisotropic_diffusion)
    - **sigma**: Sigma for gaussian filtering

    Returns:
        Task ID for tracking progress
    """
    try:
        job_service = JobService(db)
        job = await job_service.get_by_id(job_id)

        if not job:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Job not found",
            )

        task_id = filter_job.delay(job_id, method=method, sigma=sigma)

        return {
            "success": True,
            "message": "Filtering task started",
            "task_id": task_id,
            "job_id": job_id,
        }
    except Exception as e:
        logger.error(f"Failed to start filtering: {e}")
        raise


@router.post("/{job_id}/register")
async def run_register(
    job_id: int,
    method: str = "rigid",
    fixed_image: str = None,
    db: AsyncSession = Depends(get_db_session)
):
    """
    Run registration processing.

    - **job_id**: Job ID
    - **method**: Registration method (rigid, affine, nonrigid)
    - **fixed_image**: Path to fixed/reference image

    Returns:
        Task ID for tracking progress
    """
    try:
        job_service = JobService(db)
        job = await job_service.get_by_id(job_id)

        if not job:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Job not found",
            )

        task_id = register_job.delay(job_id, method=method, fixed_image=fixed_image)

        return {
            "success": True,
            "message": "Registration task started",
            "task_id": task_id,
            "job_id": job_id,
        }
    except Exception as e:
        logger.error(f"Failed to start registration: {e}")
        raise


@router.post("/{job_id}/phantom")
async def run_phantom(
    job_id: int,
    size: int = 10,
    dim: int = 3,
    db: AsyncSession = Depends(get_db_session)
):
    """
    Generate synthetic phantom data.

    - **job_id**: Job ID
    - **size**: Size of phantom
    - **dim**: Dimensionality (3 or 4 for time series)

    Returns:
        Task ID for tracking progress
    """
    try:
        job_service = JobService(db)
        job = await job_service.get_by_id(job_id)

        if not job:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Job not found",
            )

        task_id = phantom_job.delay(job_id, size=size, dim=dim)

        return {
            "success": True,
            "message": "Phantom generation task started",
            "task_id": task_id,
            "job_id": job_id,
        }
    except Exception as e:
        logger.error(f"Failed to start phantom generation: {e}")
        raise
