"""Security remediation Batch A regression tests (M-SEC-01, M-SEC-04, M-SEC-17).

Covers: signing-key defaults removed + fail-fast outside test environments,
CORS origins are exactly the configured list in development (no implicit
sibling-port trust), and docs gating inputs (prod detection).
"""
import pytest
from pydantic import ValidationError

from app.config import Settings, TEST_ENVIRONMENTS, is_production_environment

STRONG_A = "R7k9Qm2xP4wZ8vN3bL6tY1sH5jD0aF9cE2uK8pM4wZ7r"
STRONG_B = "W3nB8qR5tY7uI0oP2aS6dF9gH4jK8lZ1xC5vB3nM7qW2eR9"


def test_known_dev_secret_defaults_are_rejected_in_development():
    # Pull a historically-shipped placeholder from the known-insecure set dynamically
    # so this test never embeds a live secret value.
    from app.config import _KNOWN_INSECURE_EXACT_SECRETS

    weak = next(iter(_KNOWN_INSECURE_EXACT_SECRETS))
    with pytest.raises(ValidationError):
        Settings(
            _env_file=None,
            ENVIRONMENT="development",
            SECRET_KEY=weak,
            CREDENTIAL_SIGNING_KEY=STRONG_B,
        )


def test_missing_secrets_rejected_in_development():
    with pytest.raises(ValidationError):
        Settings(
            _env_file=None,
            ENVIRONMENT="development",
            SECRET_KEY="",
            CREDENTIAL_SIGNING_KEY="",
        )


def test_test_environment_is_exempt_from_secret_strength():
    assert "test" in TEST_ENVIRONMENTS
    s = Settings(
        _env_file=None,
        ENVIRONMENT="test",
        SECRET_KEY="",
        CREDENTIAL_SIGNING_KEY="",
    )
    assert s.ENVIRONMENT == "test"


def test_shared_secrets_rejected_in_development():
    with pytest.raises(ValidationError):
        Settings(
            _env_file=None,
            ENVIRONMENT="development",
            SECRET_KEY=STRONG_A,
            CREDENTIAL_SIGNING_KEY=STRONG_A,
        )


def test_development_cors_is_exactly_the_configured_list():
    s = Settings(
        _env_file=None,
        ENVIRONMENT="development",
        SECRET_KEY=STRONG_A,
        CREDENTIAL_SIGNING_KEY=STRONG_B,
        ALLOWED_ORIGINS="http://localhost:3000",
    )
    assert s.cors_origins == ["http://localhost:3000"]
    assert "http://localhost:3001" not in s.cors_origins
    assert "http://localhost:3002" not in s.cors_origins


def test_production_detection_for_docs_gate():
    assert is_production_environment("production")
    assert is_production_environment("staging")
    assert not is_production_environment("development")
    assert not is_production_environment("test")


# --- M-SEC-02: seat claim college-bind + idempotency -------------------------

def _seat_db():
    from sqlalchemy import create_engine
    from sqlalchemy.orm import sessionmaker

    from app.database import Base
    from app.models.user import User
    from app.models.college import College

    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    session = sessionmaker(bind=engine)()
    session.add_all([
        College(id=1, name="College A", city="A", college_code="AAAA01"),
        College(id=2, name="College B", city="B", college_code="BBBB01"),
        User(id=701, email="a@a.edu", hashed_password="pw", role="student", full_name="A", college_id=1),
        User(id=702, email="b@b.edu", hashed_password="pw", role="student", full_name="B", college_id=2),
    ])
    session.commit()
    return session


def test_seat_claim_is_college_bound_and_idempotent():
    from app.models.subscription import CollegeLicensePackage
    from app.schemas.subscription import CollegePackageCreate
    from app.services.subscription_service import SubscriptionService

    db = _seat_db()
    try:
        SubscriptionService.create_college_package(
            db=db,
            payload=CollegePackageCreate(
                college_id=1, package_code="AAAA-2026-COHORT", name="College A Cohort",
                max_student_seats=5, max_faculty_seats=1, valid_duration_days=365,
            ),
        )
        # Cross-college claim must be rejected and burn no seat.
        with pytest.raises(ValueError, match="different college"):
            SubscriptionService.claim_college_seat(db=db, user_id=702, package_code="AAAA-2026-COHORT")
        pkg = db.query(CollegeLicensePackage).filter_by(package_code="AAAA-2026-COHORT").one()
        assert pkg.used_student_seats == 0

        # Same-college claim works exactly once even when repeated.
        SubscriptionService.claim_college_seat(db=db, user_id=701, package_code="AAAA-2026-COHORT")
        SubscriptionService.claim_college_seat(db=db, user_id=701, package_code="AAAA-2026-COHORT")
        db.refresh(pkg)
        assert pkg.used_student_seats == 1
    finally:
        db.close()
