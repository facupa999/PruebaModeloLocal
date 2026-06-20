"""
NeuroImaging Platform - Backend Configuration
"""
from functools import lru_cache
from typing import List
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """
    Application settings using Pydantic v2.
    Loaded from environment variables.
    """
    
    # Application
    app_name: str = "NeuroImaging Platform"
    app_env: str = "development"  # development, staging, production
    app_debug: bool = True
    app_version: str = "1.0.0"
    
    # Server
    server_host: str = "0.0.0.0"
    server_port: int = 8000
    workers: int = 4
    
    # Database
    database_url: str = "postgresql://user:password@postgres:5432/neuroimaging"
    database_async_url: str = "postgresql+asyncpg://user:password@postgres:5432/neuroimaging"
    database_pool_size: int = 10
    database_max_overflow: int = 20
    database_pool_timeout: int = 30
    
    # Redis
    redis_url: str = "redis://redis:6379/0"
    redis_url_sync: str = "redis://redis:6379/0"
    redis_url_async: str = "redis://redis:6379/0"
    redis_db: int = 0
    redis_max_connections: int = 64
    
    # JWT
    secret_key: str = "your-secret-key-here-change-in-production"
    access_token_expire_minutes: int = 15
    refresh_token_expire_days: int = 7
    
    # File Storage
    files_storage_path: str = "./uploads"
    files_max_size_mb: int = 500
    files_allowed_extensions: List[str] = [".nii", ".nii.gz", ".mgz", ".nifti", ".nii.gz", ".nifti.gz"]
    
    # CORS
    allowed_origins: List[str] = [
        "http://localhost:5173",
        "http://localhost:3000",
        "http://localhost:8000"
    ]
    
    # Celery
    celery_broker_url: str = "redis://redis:6379/0"
    celery_result_backend: str = "redis://redis:6379/0"
    celery_task_serializer: str = "json"
    celery_result_serializer: str = "json"
    celery_worker_concurrency: int = 4
    celery_worker_max_tasks: int = 30000
    
    # Logging
    log_level: str = "INFO"
    log_format: str = "%(asctime)s [%(levelname)s] [%(name)s] %(message)s"
    
    # Model Config
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore"
    )
    
    @property
    def celery_worker_command(self) -> str:
        """Get Celery worker command."""
        return f"celery -A app.tasks worker --loglevel={self.log_level} -c {self.celery_worker_concurrency} -Q default"
    
    @property
    def celery_beat_command(self) -> str:
        """Get Celery beat command for scheduled tasks."""
        return f"celery -A app.tasks beat --loglevel={self.log_level}"


# Cache settings for performance
@lru_cache()
def get_settings() -> Settings:
    """Get cached settings instance."""
    return Settings()


# Export settings
settings = get_settings()
