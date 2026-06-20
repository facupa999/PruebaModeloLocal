"""
File handling utilities.
"""
import os
import mimetypes
from pathlib import Path
from typing import Optional, List
from datetime import datetime
import structlog
from app.config import settings


logger = structlog.get_logger()


def get_storage_path() -> Path:
    """
    Get the file storage path.
    Creates directory if it doesn't exist.
    
    Returns:
        Path object to storage directory
    """
    storage_path = Path(settings.files_storage_path)
    storage_path.mkdir(parents=True, exist_ok=True)
    return storage_path


def validate_file_extension(file_path: str, allowed_extensions: List[str] = None) -> bool:
    """
    Validate file extension.
    
    Args:
        file_path: Path to file
        allowed_extensions: List of allowed extensions (default from settings)
    
    Returns:
        True if extension is valid
    """
    if allowed_extensions is None:
        allowed_extensions = settings.files_allowed_extensions
    
    ext = Path(file_path).suffix.lower()
    return ext in allowed_extensions


def validate_file_size(file_path: str, max_size_mb: int = None) -> bool:
    """
    Validate file size.
    
    Args:
        file_path: Path to file
        max_size_mb: Maximum size in MB (default from settings)
    
    Returns:
        True if file size is valid
    """
    if max_size_mb is None:
        max_size_mb = settings.files_max_size_mb
    
    file_size = os.path.getsize(file_path)
    max_size_bytes = max_size_mb * 1024 * 1024
    
    return file_size <= max_size_bytes


def get_file_size_mb(file_path: str) -> float:
    """
    Get file size in megabytes.
    
    Args:
        file_path: Path to file
    
    Returns:
        File size in MB
    """
    return os.path.getsize(file_path) / (1024 * 1024)


def get_file_mime_type(file_path: str) -> Optional[str]:
    """
    Get MIME type from file extension.
    
    Args:
        file_path: Path to file
    
    Returns:
        MIME type or None
    """
    mime_type, _ = mimetypes.guess_type(file_path)
    return mime_type


def generate_unique_filename(original_filename: str, extension: str) -> str:
    """
    Generate unique filename to avoid collisions.
    
    Args:
        original_filename: Original filename
        extension: File extension
    
    Returns:
        Unique filename
    """
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    unique_id = f"{timestamp}_{hash(original_filename) % 100000}"
    return f"{unique_id}{extension}"


def save_file(file_content: bytes, original_filename: str) -> str:
    """
    Save file to storage.
    
    Args:
        file_content: File content as bytes
        original_filename: Original filename for reference
    
    Returns:
        Path to saved file
    """
    storage_path = get_storage_path()
    
    # Validate file
    ext = Path(original_filename).suffix.lower()
    
    if not validate_file_extension(original_filename, settings.files_allowed_extensions):
        logger.error(f"Invalid file extension: {ext}")
        raise ValueError(f"Invalid file extension: {ext}")
    
    # Generate unique filename
    unique_filename = generate_unique_filename(original_filename, ext)
    file_path = storage_path / unique_filename
    
    # Save file
    with open(file_path, 'wb') as f:
        f.write(file_content)
    
    logger.info(
        "file_saved",
        path=str(file_path),
        size=get_file_size_mb(file_path),
        original=original_filename
    )
    
    return str(file_path)


def delete_file(file_path: str) -> bool:
    """
    Delete a file from storage.
    
    Args:
        file_path: Path to file
    
    Returns:
        True if deleted successfully
    """
    try:
        Path(file_path).unlink()
        logger.info("file_deleted", path=file_path)
        return True
    except Exception as e:
        logger.error(f"Failed to delete file {file_path}: {e}")
        return False


def list_files(directory: str = None, pattern: str = "*.nii*") -> List[dict]:
    """
    List files in storage directory.
    
    Args:
        directory: Directory path (default: storage root)
        pattern: File pattern to match
    
    Returns:
        List of file information dictionaries
    """
    if directory is None:
        directory = str(get_storage_path())
    
    storage_path = Path(directory)
    files = []
    
    for file_path in storage_path.glob(pattern):
        files.append({
            "name": file_path.name,
            "size": get_file_size_mb(str(file_path)),
            "modified": file_path.stat().st_mtime,
            "path": str(file_path)
        })
    
    return sorted(files, key=lambda x: x["modified"], reverse=True)


def cleanup_old_files(directory: str, older_than_days: int = 30) -> int:
    """
    Delete files older than specified days.
    
    Args:
        directory: Directory to cleanup
        older_than_days: Age in days
    
    Returns:
        Number of files deleted
    """
    import time
    cutoff_time = time.time() - (older_than_days * 86400)
    storage_path = Path(directory)
    deleted_count = 0
    
    for file_path in storage_path.iterdir():
        if file_path.stat().st_mtime < cutoff_time:
            delete_file(str(file_path))
            deleted_count += 1
    
    return deleted_count
