import json
import shutil
import tempfile
import pytest
from pathlib import Path
from datetime import datetime, timezone, timedelta
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.database import Base
from app.models.user import User
from app.models.domain import Domain
from app.models.project import ProjectTemplate, StudentProject, ProjectCredential, ProjectCredentialEvent
from app.services.portfolio_verification_service import (
    parse_and_canonicalize_rfc8785,
    generate_credential_signature,
    verify_credential_signature,
    issue_project_credential,
    append_credential_event,
    verify_project_credential,
)

SECRET_KEY = b"test_secret_key_opportunity_ai_2026_super_secure"

@pytest.fixture
def test_env():
    temp_dir = Path(tempfile.mkdtemp())
    engine = create_engine(f"sqlite:///{temp_dir}/test_portfolio.db")
    Base.metadata.create_all(engine)
    Session = sessionmaker(bind=engine)
    db = Session()

    user = User(id=1, email="student@test.com", hashed_password="pw", full_name="Student One", role="student")
    db.add(user)
    domain = Domain(id=1, name="Python Developer", description="Python", version_tag="v1")
    db.add(domain)
    template = ProjectTemplate(
        id=1, domain_id=1, slug="py-test", title="Python Test", summary="Summary",
        problem_statement="Problem Statement", prerequisites=["py_w1d1_setup_runtime"],
        milestones=[], rubrics={"functional_threshold": 0.80, "quality_threshold": 0.75},
        defense_questions=[], starter_files={}, version=1, test_suite_version="v1.0.0"
    )
    db.add(template)
    project = StudentProject(
        id=1, user_id=1, template_id=1, status="verified", current_milestone_index=3,
        workspace_version=3, workspace_manifest={"app.py": {"hash": "abc", "size": 10}},
        rubric_scores={"functional": 1.0, "rubric": 0.9}, defense_submission={"q1": "Answer 1"}
    )
    db.add(project)
    db.commit()

    yield {"db": db, "project": project, "user": user}

    db.close()
    shutil.rmtree(temp_dir, ignore_errors=True)

def test_rfc8785_official_conformance_vectors():
    # 1. UTF-16 code units key sorting:
    raw = b'{"b": 1, "a": 2, "A": 3, "\\u00e4": 4}'
    canon = parse_and_canonicalize_rfc8785(raw)
    # "A" (0x0041) < "a" (0x0061) < "b" (0x0062) < "ä" (0x00e4)
    expected = b'{"A":3,"a":2,"b":1,"\xc3\xa4":4}'
    assert canon == expected

    # 2. ECMAScript 6 float serialization: 1.0 -> 1, -0.0 -> 0
    raw_floats = b'{"int_float": 1.0, "zero": -0.0}'
    canon_floats = parse_and_canonicalize_rfc8785(raw_floats)
    assert b'"int_float":1' in canon_floats
    assert b'"zero":0' in canon_floats

    # 3. String escaping: forward slash is NEVER escaped
    raw_slash = b'{"url": "https://opportunity.ai/verify"}'
    canon_slash = parse_and_canonicalize_rfc8785(raw_slash)
    assert b"https://opportunity.ai/verify" in canon_slash
    assert b"\\/" not in canon_slash

def test_rfc8785_rejects_nan_and_infinities():
    # NaN
    with pytest.raises(ValueError, match="Forbidden JSON constant"):
        parse_and_canonicalize_rfc8785(b'{"value": NaN}')

    # Infinity
    with pytest.raises(ValueError, match="Forbidden JSON constant"):
        parse_and_canonicalize_rfc8785(b'{"value": Infinity}')

    # -Infinity
    with pytest.raises(ValueError, match="Forbidden JSON constant"):
        parse_and_canonicalize_rfc8785(b'{"value": -Infinity}')

def test_raw_json_duplicate_keys_rejected():
    raw_dup = b'{"key": 1, "key": 2}'
    with pytest.raises(ValueError, match="Duplicate key detected"):
        parse_and_canonicalize_rfc8785(raw_dup)

def test_identical_canonical_bytes_signing_and_verification():
    payload = b'{"id": "urn:uuid:123", "score": 1.0}'
    canon = parse_and_canonicalize_rfc8785(payload)
    sig = generate_credential_signature(canon, SECRET_KEY)

    # Re-canonicalize should produce identical bytes and pass HMAC verification
    canon_re = parse_and_canonicalize_rfc8785(payload)
    assert canon == canon_re
    assert verify_credential_signature(canon_re, SECRET_KEY, sig) is True

    # Tampered payload fails verification
    tampered_canon = parse_and_canonicalize_rfc8785(b'{"id": "urn:uuid:123", "score": 2.0}')
    assert verify_credential_signature(tampered_canon, SECRET_KEY, sig) is False

def test_credential_lifecycle_and_verification(test_env):
    db = test_env["db"]

    # 1. Issue Credential
    cred = issue_project_credential(db, student_project_id=1, secret_key=SECRET_KEY)
    assert cred.credential_id.startswith("urn:uuid:")
    assert len(cred.hmac_signature) == 64

    # 2. Verify Credential Active
    res = verify_project_credential(db, cred.credential_id, SECRET_KEY)
    assert res["exists"] is True
    assert res["historical_authenticity"] is True
    assert res["is_valid"] is True
    assert res["status"] == "ACTIVE"

    # 3. Append Superseded Event
    event2 = append_credential_event(
        db=db,
        credential_id=cred.credential_id,
        event_type="SUPERSEDED",
        idempotency_key="sup_1",
        reason="Upgraded to Tier 4 portfolio credential."
    )
    assert event2.sequence_number == 2

    # 4. Verify Credential now SUPERSEDED
    res_sup = verify_project_credential(db, cred.credential_id, SECRET_KEY)
    assert res_sup["historical_authenticity"] is True  # Historical proof preserved!
    assert res_sup["is_valid"] is False  # Currently superseded
    assert res_sup["status"] == "SUPERSEDED"

def test_account_deletion_preserves_immutable_events(test_env):
    db = test_env["db"]
    cred = issue_project_credential(db, student_project_id=1, secret_key=SECRET_KEY)

    # User requests account deletion -> appends REVOKED_ACCOUNT_DELETED
    append_credential_event(
        db=db,
        credential_id=cred.credential_id,
        event_type="REVOKED_ACCOUNT_DELETED",
        idempotency_key="del_user_1",
        actor_id=None,
        reason="User requested GDPR/DPDP account deletion."
    )

    # Verify event logged and historical authenticity remains true
    res = verify_project_credential(db, cred.credential_id, SECRET_KEY)
    assert res["historical_authenticity"] is True
    assert res["is_valid"] is False
    assert res["status"] == "REVOKED_ACCOUNT_DELETED"

    # Credential row was NOT deleted
    row = db.query(ProjectCredential).filter_by(credential_id=cred.credential_id).first()
    assert row is not None
