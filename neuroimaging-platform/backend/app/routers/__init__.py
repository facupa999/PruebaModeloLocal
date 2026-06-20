"""
Routers package - API endpoints.
"""
from .auth import router as auth_router
from .studies import router as studies_router
from .jobs import router as jobs_router
from .files import router as files_router
from .user import router as user_router
from .roles import router as roles_router

__all__ = [
    'auth_router',
    'studies_router',
    'jobs_router',
    'files_router',
    'user_router',
    'roles_router',
]
