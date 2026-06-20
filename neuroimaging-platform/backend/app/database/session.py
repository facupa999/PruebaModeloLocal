"""
Database session management and utilities.
"""
from contextlib import asynccontextmanager
from typing import AsyncIterator
from app.database.engine import async_session_factory, engine


@asynccontextmanager
async def get_db_session() -> AsyncIterator:
    """
    Context manager for database sessions.
    Ensures proper session lifecycle management.
    """
    async with async_session_factory() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()


async def get_engine() -> AsyncIterator:
    """
    Get database engine instance.
    Useful for direct engine operations.
    """
    yield engine


async def check_db_connection() -> bool:
    """
    Check database connection health.
    Returns True if connection is healthy.
    """
    try:
        async with engine.begin() as conn:
            await conn.execute("SELECT 1")
        return True
    except Exception as e:
        print(f"Database connection error: {e}")
        return False


async def get_db_pool_status() -> dict:
    """
    Get database pool status information.
    """
    return {
        "pool_size": engine.pool.size() if hasattr(engine.pool, 'size') else None,
        "checked_in": engine.pool.checkedin() if hasattr(engine.pool, 'checkedin') else None,
        "checked_out": engine.pool.checkedout() if hasattr(engine.pool, 'checkedout') else None,
        "overflow": engine.pool.overflow() if hasattr(engine.pool, 'overflow') else None,
    }
