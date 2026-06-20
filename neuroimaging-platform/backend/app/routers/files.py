"""Files router for file upload/download endpoints."""
import os
from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, Form
from sqlalchemy.orm import Session
from app.database.session import get_db
from app.services.file_service import FileService
from app.services.job_service import JobService
import structlog

router = APIRouter(prefix="/files", tags=["Files"])

logger = structlog.get_logger()


@router.post("/upload", response_model=dict, status_code=status.HTTP_201_CREATED)
async def upload_file(
    file: UploadFile,
    study_id: int = Form(None),
    db: Session = Depends(get_db),
    file_service: FileService = Depends()
):
    """Upload a neuroimaging file."""
    # Validate file
    validation = file_service.validate_file(file)
    if not validation.get("valid"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=validation.get("error", "File validation failed")
        )

    # Save file
    filename = file.filename
    if not filename:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No filename provided"
        )

    file_path = file_service.save_file(file, filename)

    # Calculate file size
    file_size_mb = os.path.getsize(file_path) / (1024 * 1024) if os.path.exists(file_path) else None

    return {
        "success": True,
        "file_id": None,  # Would be set after association
        "filename": filename,
        "path": file_path,
        "size_mb": file_size_mb,
        "uploaded_at": None,
        "message": "File uploaded successfully"
    }


@router.get("/download/{filename}", response_class=StreamingResponse)
async def download_file(
    filename: str,
    db: Session = Depends(get_db),
    file_service: FileService = Depends()
):
    """Download a file."""
    file_path = os.path.join(os.path.dirname(__file__), "../../uploads", filename)

    if not os.path.exists(file_path):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="File not found"
        )

    with open(file_path, "rb") as f:
        return StreamingResponse(f, media_type="application/octet-stream", headers={"Content-Disposition": f"attachment; filename={filename}"})


@router.get("/list")
async def list_files(
    db: Session = Depends(get_db),
    file_service: FileService = Depends()
):
    """List all uploaded files."""
    uploads_dir = os.path.join(os.path.dirname(__file__), "../../uploads")
    files = []

    if os.path.exists(uploads_dir):
        for filename in os.listdir(uploads_dir):
            file_path = os.path.join(uploads_dir, filename)
            if os.path.isfile(file_path):
                files.append({
                    "filename": filename,
                    "path": file_path,
                    "size": os.path.getsize(file_path),
                    "size_mb": os.path.getsize(file_path) / (1024 * 1024)
                })

    return {"files": files, "total": len(files)}


@router.delete("/delete/{filename}", response_model=dict)
async def delete_file(
    filename: str,
    db: Session = Depends(get_db),
    file_service: FileService = Depends()
):
    """Delete a file."""
    file_path = os.path.join(os.path.dirname(__file__), "../../uploads", filename)

    if not os.path.exists(file_path):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="File not found"
        )

    os.remove(file_path)

    return {
        "message": "File deleted successfully",
        "filename": filename
    }
