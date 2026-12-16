import os
import tempfile
import shutil
from typing import Generator
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

# SECURITY REMEDIATION (M-SEC-01): Settings now fails fast outside test environments when
# signing keys are missing/default/weak. Ephemeral in-memory suites run as ENVIRONMENT=test
# with test-only secrets injected via the environment (never the live .env values).
os.environ.setdefault("ENVIRONMENT", "test")
os.environ.setdefault("SECRET_KEY", "test_only_secret_key_for_pytest_9f27c41aB3d8e6")
os.environ.setdefault("CREDENTIAL_SIGNING_KEY", "test_only_credential_key_for_pytest_7a41d92cE5b0f3")

from app.database import Base, get_db
import app.models  # noqa: F401
from app.models.college import College
from app.models.domain import Domain
from app.main import app

# In-memory SQLite with StaticPool so all threads/sessions share the same in-memory DB during tests
TEST_DATABASE_URL = "sqlite:///:memory:"

test_engine = create_engine(
    TEST_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)

from app.config import settings
settings.ALLOW_UNSAFE_HOST_EXECUTION = True
_TEST_THROTTLE_DIR = tempfile.mkdtemp(prefix="opp_sec_throttle_")
settings.AUTH_THROTTLE_DB_PATH = os.path.join(_TEST_THROTTLE_DIR, "throttle.db")

from app.services.batch_synthesis_service import batch_manager
from app.services.rate_limit_service import reset_login_throttle_state
batch_manager.session_factory = TestingSessionLocal


@pytest.fixture(scope="session", autouse=True)
def setup_test_db():
    """Create all tables in memory once for the test session."""
    Base.metadata.create_all(bind=test_engine)
    with TestingSessionLocal() as session:
        college = College(
            id=1,
            name="Demo Institute of Technology",
            city="Tech City",
            college_code="CAMPUS-2026",
            status="active",
        )
        session.add(college)
        domains = [
            Domain(id=1, name="Java Developer", description="Core Java, OOP, backend systems"),
            Domain(id=2, name="Python Developer", description="Python backend, scripting, APIs"),
            Domain(id=3, name="Full Stack Web Developer", description="Frontend, backend, databases, APIs"),
            Domain(id=4, name="Data Analyst", description="SQL, Python, statistics, dashboards"),
        ]
        session.add_all(domains)
        session.commit()
    yield
    Base.metadata.drop_all(bind=test_engine)
    shutil.rmtree(_TEST_THROTTLE_DIR, ignore_errors=True)


@pytest.fixture()
def db_session() -> Generator[Session, None, None]:
    """Provides a transactional database session rolled back or cleared between tests."""
    connection = test_engine.connect()
    transaction = connection.begin()
    session = TestingSessionLocal(bind=connection)

    yield session

    session.close()
    transaction.rollback()
    connection.close()


@pytest.fixture()
def client(db_session: Session) -> Generator[TestClient, None, None]:
    """TestClient with overridden get_db dependency and isolated clean throttle state."""
    reset_login_throttle_state()

    def override_get_db():
        try:
            yield db_session
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    reset_login_throttle_state()
    app.dependency_overrides.clear()
