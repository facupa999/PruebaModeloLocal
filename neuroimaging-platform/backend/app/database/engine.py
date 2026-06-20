"""
Database engine configuration with async support.
"""
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from app.config import settings


# Create async engine
engine = create_async_engine(
    settings.database_async_url,
    echo=settings.app_env == "development",  # Show SQL in development
    pool_size=settings.database_pool_size,
    max_overflow=settings.database_max_overflow,
    pool_timeout=settings.database_pool_timeout,
    pool_pre_ping=True,  # Check connection before using
)

# Create async session factory
async_session_factory = sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False
)


async def get_db() -> AsyncSession:
    """
    Dependency for getting database session.
    Use in FastAPI route dependencies.
    """
    async with async_session_factory() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise


async def get_db_scoped() -> AsyncSession:
    """
    Scoped session for dependency injection.
    Automatically manages transaction lifecycle.
    """
    async with async_session_factory() as session:
        try:
            yield session
        finally:
            await session.close()


async def create_db_and_tables():
    """
    Create all tables defined in models.
    Call this on application startup.
    """
    from app.models import Base  # Import here to avoid circular imports
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


async def drop_db_and_tables():
    """
    Drop all tables.
    Use for database reset.
    """
    from app.models import Base
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
