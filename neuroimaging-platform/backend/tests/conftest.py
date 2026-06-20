"""
Pytest configuration for NeuroImaging Platform
"""
import sys
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.database.session import get_db
from app.database.engine import engine
from app.config import settings

# Create test database
TEST_DATABASE_URL = "postgresql+asyncpg://postgres:postgres@localhost:5432/neuroimaging_test"


@pytest.fixture(scope="session")
def event_loop():
    """Create an instance of the event loop for the test session."""
    import asyncio
    policy = asyncio.get_event_loop_policy()
    loop = policy.new_event_loop()
    asyncio.set_event_loop(loop)
    yield loop
    loop.close()


@pytest.fixture
def client():
    """Create a test client for the FastAPI app."""
    def override_get_db():
        yield None  # Use test database
    
    from app.database.session import session_local
    from sqlalchemy.orm import sessionmaker
    
    # Create test session
    TestSessionLocal = sessionmaker(
        autocommit=False,
        autoflush=False,
        bind=engine
    )
    
    def get_test_db():
        db = TestSessionLocal()
        try:
            yield db
        finally:
            db.close()
    
    app.dependency_overrides[get_db] = get_test_db
    
    with TestClient(app) as test_client:
        yield test_client
    
    # Clean up overrides
    app.dependency_overrides.clear()


@pytest.fixture
def auth_headers(client):
    """Get authentication headers for protected endpoints."""
    # This will be populated with actual token in test fixtures
    return {"Authorization": "Bearer test-token"}


@pytest.fixture
def test_user():
    """Create a test user."""
    from app.models.user import User
    from app.models.study import Study
    from app.models.job import ProcessingJob
    from app.models.audit import AuditLog
    
    # Create test user
    user = User(
        username="testuser",
        email="test@example.com",
        hashed_password="hashed_password",
        full_name="Test User",
        role="doctor",
        is_active=True,
        is_superuser=False
    )
    
    # Create test study
    study = Study(
        name="Test Study",
        description="Test study description",
        status="active",
        user_id=user.id
    )
    
    # Create test job
    job = ProcessingJob(
        study_id=study.id,
        algorithm="segmentation",
        status="pending",
        user_id=user.id
    )
    
    # Create test audit log
    audit_log = AuditLog(
        user_id=user.id,
        action="create",
        entity_type="user",
        entity_id=user.id,
        changes="User created"
    )
    
    return user


@pytest.fixture
def test_db(test_user):
    """Create and configure test database."""
    from app.database.session import session_local
    from sqlalchemy.orm import sessionmaker
    
    # Create test session
    TestSessionLocal = sessionmaker(
        autocommit=True,
        autoflush=True,
        bind=engine
    )
    
    db = TestSessionLocal()
    
    # Create all tables
    from app.models import Base
    Base.metadata.create_all(bind=engine)
    
    # Create test entities
    test_user = User(
        username="testuser",
        email="test@example.com",
        hashed_password="hashed_password",
        full_name="Test User",
        role="doctor",
        is_active=True,
        is_superuser=False
    )
    
    study = Study(
        name="Test Study",
        description="Test study description",
        status="active",
        user_id=test_user.id
    )
    
    job = ProcessingJob(
        study_id=study.id,
        algorithm="segmentation",
        status="pending",
        user_id=test_user.id
    )
    
    audit_log = AuditLog(
        user_id=test_user.id,
        action="create",
        entity_type="user",
        entity_id=test_user.id,
        changes="User created"
    )
    
    db.add(test_user)
    db.add(study)
    db.add(job)
    db.add(audit_log)
    db.commit()
    
    yield db
    
    # Cleanup
    db.close()


@pytest.fixture
def admin_user():
    """Create an admin user for testing."""
    from app.models.user import User
    
    return User(
        username="admin",
        email="admin@example.com",
        hashed_password="hashed_password",
        full_name="Admin User",
        role="admin",
        is_active=True,
        is_superuser=True
    )


@pytest.fixture
def technician_user():
    """Create a technician user for testing."""
    from app.models.user import User
    
    return User(
        username="technician",
        email="technician@example.com",
        hashed_password="hashed_password",
        full_name="Technician User",
        role="technician",
        is_active=True,
        is_superuser=False
    )


@pytest.fixture
def doctor_user():
    """Create a doctor user for testing."""
    from app.models.user import User
    
    return User(
        username="doctor",
        email="doctor@example.com",
        hashed_password="hashed_password",
        full_name="Doctor User",
        role="doctor",
        is_active=True,
        is_superuser=False
    )
