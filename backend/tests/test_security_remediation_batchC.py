"""Security remediation Batch C regression tests (Main backend).

Covers M-SEC-16 (HR consent required + persisted with timestamp) and
M-SEC-20 (deprecated /api alias mounts removed; canonical mounts intact).
Route-table (M-SEC-10) and CSP (M-SEC-11) regressions live in the frontend
sec013 node suite.
"""
import pytest
from pydantic import ValidationError

_BASE = dict(
    name="Consent HR", email="consent-hr@example.com", password="SecureHRPass123!",
    company_name="Consent Corp", contact_phone="+91 9876543210",
    company_website="https://corp.example.com", industry="Tech",
)


def test_hr_register_requires_consent():
    from app.schemas.recruitment import HRRegisterRequest

    with pytest.raises(ValidationError):
        HRRegisterRequest(**_BASE)  # consent_given missing
    with pytest.raises(ValidationError):
        HRRegisterRequest(consent_given=False, **{**_BASE, "email": "c2@example.com"})


def test_hr_register_persists_consent_and_timestamp(db_session):
    from app.models.user import User
    from app.schemas.recruitment import HRRegisterRequest
    from app.services import recruitment_service

    req = recruitment_service.register_hr(
        db_session, HRRegisterRequest(consent_given=True, **_BASE)
    )
    user = db_session.get(User, req.user_id)
    assert user.consent_given is True
    assert user.consent_timestamp is not None


def test_blueprint_csv_server_side_size_cap():
    # M-SEC-14 (server half): oversized csv_text rejected at schema layer.
    from app.api.admin_syllabus import BlueprintPreviewRequest

    oversized = "a," * (1024 * 1024 + 1)
    with pytest.raises(ValidationError):
        BlueprintPreviewRequest(csv_text=oversized)
    assert BlueprintPreviewRequest(csv_text="a,b\n1,2").csv_text.startswith("a,b")


def test_deprecated_api_alias_mounts_removed(client, db_session):
    from app.main import app

    paths = set(app.openapi()["paths"].keys())
    assert "/admin/pilot/cohort-overview" in paths
    assert "/recruitment/admin/hr-requests" in paths
    assert "/api/admin/pilot/cohort-overview" not in paths
    assert not any(p.startswith("/api/recruitment") for p in paths)
