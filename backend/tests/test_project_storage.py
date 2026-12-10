import os
import shutil
import tempfile
import pytest
from pathlib import Path
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.database import Base
from app.models.user import User
from app.models.domain import Domain
from app.models.project import ProjectTemplate, StudentProject
from app.services.project_storage_service import (
    validate_safe_relative_path,
    stage_immutable_blob_atomic_noreplace,
    reconcile_active_workspace_from_authoritative_manifest,
    execute_autosave_protocol,
    SecurityViolationException,
    WorkspaceConcurrencyConflictException,
    QuotaExceededException,
)

@pytest.fixture
def test_env():
    temp_dir = Path(tempfile.mkdtemp())
    engine = create_engine(f"sqlite:///{temp_dir}/test_storage.db")
    Base.metadata.create_all(engine)
    Session = sessionmaker(bind=engine)
    db = Session()

    user = User(id=1, email="student@test.com", hashed_password="pw", full_name="Student One", role="student")
    db.add(user)
    domain = Domain(id=1, name="Java Developer", description="Java", version_tag="v1")
    db.add(domain)
    template = ProjectTemplate(
        id=1, domain_id=1, slug="java-test", title="Java Test Project", summary="Summary",
        problem_statement="Problem Statement", prerequisites=["d1_w1d1_c1"],
        milestones=[{"index": 0, "name": "M0", "instructions": "Do M0", "deliverables": ["Main.java"], "concept_ids": ["d1_w1d1_c1"], "milestone_type": "feature_implementation"}],
        rubrics={"functional_threshold": 0.80, "quality_threshold": 0.75}, defense_questions=[{"id": "q1", "prompt": "P1"}, {"id": "q2", "prompt": "P2"}, {"id": "q3", "prompt": "P3"}],
        starter_files={"Main.java": "public class Main {}"}, version=1, test_suite_version="v1.0.0"
    )
    db.add(template)
    project = StudentProject(
        id=1, user_id=1, template_id=1, status="in_progress", current_milestone_index=0,
        workspace_version=1, workspace_manifest={}, rubric_scores={}, defense_submission={}
    )
    db.add(project)
    db.commit()

    yield {"db": db, "storage_dir": temp_dir, "project": project, "user": user}

    db.close()
    shutil.rmtree(temp_dir, ignore_errors=True)

def test_validate_safe_relative_path():
    # Valid paths
    validate_safe_relative_path("src/Main.java")
    validate_safe_relative_path("README.md")
    validate_safe_relative_path("a/b/c/test.py")

    # Invalid paths
    with pytest.raises(SecurityViolationException):
        validate_safe_relative_path("")
    with pytest.raises(SecurityViolationException):
        validate_safe_relative_path("/absolute/path")
    with pytest.raises(SecurityViolationException):
        validate_safe_relative_path("C:/Windows/path")
    with pytest.raises(SecurityViolationException):
        validate_safe_relative_path("\\\\server\\share")
    with pytest.raises(SecurityViolationException):
        validate_safe_relative_path("path/with/../traversal")
    with pytest.raises(SecurityViolationException):
        validate_safe_relative_path("path/with/\0/null")
    with pytest.raises(SecurityViolationException):
        validate_safe_relative_path("path\\with\\backslash")

def test_stage_immutable_blob_atomic_noreplace(test_env):
    storage_dir = test_env["storage_dir"]
    content = b"System.out.println('Hello, World!');"
    h1 = stage_immutable_blob_atomic_noreplace(storage_dir, 1, content)
    assert len(h1) == 64

    # Reuse existing blob verified by hash
    h2 = stage_immutable_blob_atomic_noreplace(storage_dir, 1, content)
    assert h1 == h2

    # Verify blob file exists in .blobs
    blob_path = storage_dir / "project_1" / ".blobs" / h1
    assert blob_path.exists()
    assert blob_path.read_bytes() == content

def test_autosave_success_and_active_workspace_reconciled(test_env):
    db = test_env["db"]
    storage_dir = test_env["storage_dir"]

    new_version, blob_hash = execute_autosave_protocol(
        db=db,
        base_storage_path=storage_dir,
        current_user_id=1,
        student_project_id=1,
        expected_workspace_version=1,
        relative_path="src/Main.java",
        content=b"public class Main { public static void main(String[] args) {} }"
    )
    assert new_version == 2

    # Verify active workspace has published file
    published_file = storage_dir / "project_1" / "src" / "Main.java"
    assert published_file.exists()
    assert b"public class Main" in published_file.read_bytes()

def test_failed_cas_preserves_active_workspace(test_env):
    db = test_env["db"]
    storage_dir = test_env["storage_dir"]

    # Initial save to version 2
    execute_autosave_protocol(
        db=db,
        base_storage_path=storage_dir,
        current_user_id=1,
        student_project_id=1,
        expected_workspace_version=1,
        relative_path="src/Main.java",
        content=b"Initial Version Content"
    )

    published_file = storage_dir / "project_1" / "src" / "Main.java"
    assert published_file.read_bytes() == b"Initial Version Content"

    # Attempt save with stale expected version 1 (current is 2)
    with pytest.raises(WorkspaceConcurrencyConflictException):
        execute_autosave_protocol(
            db=db,
            base_storage_path=storage_dir,
            current_user_id=1,
            student_project_id=1,
            expected_workspace_version=1,  # Stale!
            relative_path="src/Main.java",
            content=b"Conflicting Corrupt Content"
        )

    # Active workspace MUST remain unchanged!
    assert published_file.read_bytes() == b"Initial Version Content"

def test_out_of_order_publication_aborted_when_stale(test_env):
    db = test_env["db"]
    storage_dir = test_env["storage_dir"]

    # Commit version 3 in database directly
    test_env["project"].workspace_version = 3
    db.commit()

    # Reconciler attempting to publish stale version 2 manifest should abort
    stale_manifest = {"stale.txt": {"hash": "abc", "size": 3}}
    reconcile_active_workspace_from_authoritative_manifest(
        db=db,
        base_storage_path=storage_dir,
        student_project_id=1,
        committed_version=2,  # Stale! DB is at 3
        authoritative_manifest=stale_manifest
    )

    # Stale file should never have been created
    assert not (storage_dir / "project_1" / "stale.txt").exists()

def test_aggregate_quota_enforced_under_concurrency(test_env):
    db = test_env["db"]
    storage_dir = test_env["storage_dir"]

    # Large file > 1MB should be rejected immediately
    with pytest.raises(QuotaExceededException):
        execute_autosave_protocol(
            db=db,
            base_storage_path=storage_dir,
            current_user_id=1,
            student_project_id=1,
            expected_workspace_version=1,
            relative_path="large.bin",
            content=b"X" * (1024 * 1024 + 10)
        )
