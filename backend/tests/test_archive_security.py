import io
import shutil
import tarfile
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
    safe_extract_snapshot_tarball,
    SecurityViolationException,
)

@pytest.fixture
def test_env():
    temp_dir = Path(tempfile.mkdtemp())
    engine = create_engine(f"sqlite:///{temp_dir}/test_archive.db")
    Base.metadata.create_all(engine)
    Session = sessionmaker(bind=engine)
    db = Session()

    user = User(id=1, email="student@test.com", hashed_password="pw", full_name="Student", role="student")
    db.add(user)
    domain = Domain(id=1, name="Java Developer", description="Java", version_tag="v1")
    db.add(domain)
    template = ProjectTemplate(
        id=1, domain_id=1, slug="java-test", title="Java Test Project", summary="Summary",
        problem_statement="Problem Statement", prerequisites=["d1_w1d1_c1"],
        milestones=[], rubrics={"functional_threshold": 0.80, "quality_threshold": 0.75},
        defense_questions=[], starter_files={}, version=1, test_suite_version="v1.0.0"
    )
    db.add(template)
    project = StudentProject(
        id=1, user_id=1, template_id=1, status="in_progress", current_milestone_index=0,
        workspace_version=1, workspace_manifest={}, rubric_scores={}, defense_submission={}
    )
    db.add(project)
    db.commit()

    yield {"db": db, "storage_dir": temp_dir, "project": project}

    db.close()
    shutil.rmtree(temp_dir, ignore_errors=True)

def create_tar_archive(entries: list[tuple[str, bytes, int | None]]) -> Path:
    temp_tar = Path(tempfile.mktemp(suffix=".tar.gz"))
    with tarfile.open(temp_tar, "w:gz") as tar:
        for name, data, type_flag in entries:
            ti = tarfile.TarInfo(name=name)
            if type_flag is not None:
                ti.type = type_flag
            ti.size = len(data)
            tar.addfile(ti, io.BytesIO(data))
    return temp_tar

def test_reject_windows_drive_and_unc_paths(test_env):
    db = test_env["db"]
    storage_dir = test_env["storage_dir"]

    # Windows drive
    tar1 = create_tar_archive([("C:/malicious.txt", b"evil", None)])
    with pytest.raises(SecurityViolationException, match="Windows drive or UNC path rejected"):
        safe_extract_snapshot_tarball(db, storage_dir, 1, tar1, 1)

    # UNC path
    tar2 = create_tar_archive([("\\\\server\\share\\evil.txt", b"evil", None)])
    with pytest.raises(SecurityViolationException, match="Windows drive or UNC path rejected"):
        safe_extract_snapshot_tarball(db, storage_dir, 1, tar2, 1)

def test_reject_nul_bytes_and_traversal(test_env):
    db = test_env["db"]
    storage_dir = test_env["storage_dir"]

    # Traversal in tarball
    tar1 = create_tar_archive([("../../etc/passwd", b"evil", None)])
    with pytest.raises(SecurityViolationException):
        safe_extract_snapshot_tarball(db, storage_dir, 1, tar1, 1)

    # Empty segment in tarball
    tar2 = create_tar_archive([("a//b.txt", b"evil", None)])
    with pytest.raises(SecurityViolationException):
        safe_extract_snapshot_tarball(db, storage_dir, 1, tar2, 1)

    # NUL byte in path validator directly
    from app.services.project_storage_service import validate_safe_relative_path
    with pytest.raises(SecurityViolationException, match="forbidden NUL byte"):
        validate_safe_relative_path("normal\0evil.txt")

def test_reject_symlinks_and_devices(test_env):
    db = test_env["db"]
    storage_dir = test_env["storage_dir"]

    # Symlink type
    tar = create_tar_archive([("symlink_file", b"", tarfile.SYMTYPE)])
    with pytest.raises(SecurityViolationException, match="Forbidden entry type"):
        safe_extract_snapshot_tarball(db, storage_dir, 1, tar, 1)

def test_reject_decompression_bomb_member_size(test_env):
    db = test_env["db"]
    storage_dir = test_env["storage_dir"]

    # Declared size > 5 MB
    tar = create_tar_archive([("huge.bin", b"X" * (5 * 1024 * 1024 + 100), None)])
    with pytest.raises(SecurityViolationException, match="exceeds 5 MB"):
        safe_extract_snapshot_tarball(db, storage_dir, 1, tar, 1)

def test_staged_extraction_success(test_env):
    db = test_env["db"]
    storage_dir = test_env["storage_dir"]

    tar = create_tar_archive([
        ("src/App.java", b"public class App {}", None),
        ("README.md", b"# My Project", None),
    ])

    new_version, manifest = safe_extract_snapshot_tarball(db, storage_dir, 1, tar, 1)
    assert new_version == 2
    assert "src/App.java" in manifest
    assert "README.md" in manifest

    # Verify files published in active workspace
    app_file = storage_dir / "project_1" / "src" / "App.java"
    assert app_file.exists()
    assert app_file.read_bytes() == b"public class App {}"

    readme_file = storage_dir / "project_1" / "README.md"
    assert readme_file.exists()
    assert readme_file.read_bytes() == b"# My Project"
