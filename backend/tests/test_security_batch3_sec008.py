"""Isolated Security Regression Tests for OpportunityAI Main — Batch 3: SEC-008 Project Runner Integrity."""

import json
import subprocess
import tempfile
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, func, select
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.config import settings
from app.database import Base, get_db
import app.models  # noqa: F401
from app.main import app
from app.models.college import College
from app.models.curriculum import Concept, CurriculumDay, CurriculumWeek
from app.models.domain import Domain
from app.models.project import (
    ProjectCUIEvidenceLedger,
    ProjectMilestoneAttempt,
    ProjectTemplate,
    StudentProject,
)
from app.models.understanding import ConceptUnderstandingRecord, UnderstandingAttemptHistory
from app.models.user import User
from app.services.auth_service import create_access_token, hash_password
from app.services.project_runner_service import (
    RESULT_PREFIX_BASE,
    _PYTHON_HARNESS_SCRIPT,
    execute_milestone_tests_isolated,
)
from app.services.project_storage_service import (
    reconcile_active_workspace_from_authoritative_manifest,
    stage_immutable_blob_atomic_noreplace,
)


def _auth(user: User) -> dict[str, str]:
    return {"Authorization": f"Bearer {create_access_token(subject=str(user.id))}"}


def _extract_nonce(cmd: list[str]) -> str:
    # For python: ["docker", ..., "python", "-B", "/tests/_opp_runner.py", nonce]
    return cmd[-1]


def _extract_mounted_dir(cmd: list[str], container_mount: str) -> Path:
    for idx, tok in enumerate(cmd):
        if tok == "-v" and idx + 1 < len(cmd):
            spec = cmd[idx + 1]
            if f":{container_mount}:" in spec:
                host_path = spec.split(f":{container_mount}:")[0]
                return Path(host_path)
    raise AssertionError(f"Mount '{container_mount}' missing in docker cmd: {cmd}")


@pytest.fixture()
def sec008_env(tmp_path):
    engine = create_engine(
        "sqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()

    col = College(id=1, name="Alpha Tech", city="Pune", college_code="SEC008-COL", status="active")
    dom = Domain(id=2, name="Python Developer", description="Python Track")
    db.add_all([col, dom])
    db.flush()

    wk = CurriculumWeek(id=1, domain_id=2, week_number=1, title="W1", goal="G", status="published")
    db.add(wk)
    db.flush()
    dy = CurriculumDay(id=1, week_id=1, day_number=1, title="D1", goal="G", status="published")
    db.add(dy)
    db.flush()
    c1 = Concept(id="sec008_c1", day_id=1, order_index=1, title="Pure Python", estimated_minutes=20, status="published")
    db.add(c1)

    pw = hash_password("StrongPass!123")
    student = User(id=1, email="sec008@alpha.edu", hashed_password=pw, full_name="Sec8 Student", role="student", college_id=1, consent_given=True, is_active=True)
    db.add(student)
    db.flush()

    test_suite_code = (
        "import unittest\n"
        "import solution\n"
        "class TestSolution(unittest.TestCase):\n"
        "    def test_add_positive(self):\n"
        "        self.assertEqual(solution.add(2, 3), 5)\n"
        "    def test_add_zero(self):\n"
        "        self.assertEqual(solution.add(0, 0), 0)\n"
        "    def test_add_negative(self):\n"
        "        self.assertEqual(solution.add(-4, 1), -3)\n"
    )

    tpl_with_tests = ProjectTemplate(
        id=1,
        domain_id=2,
        slug="py-sec008-tested",
        title="Tested Python Project",
        difficulty_level=1,
        tier="foundational",
        summary="Build adder",
        problem_statement="Implement add(a, b) cleanly.",
        prerequisites=["sec008_c1"],
        milestones=[
            {
                "index": 0,
                "name": "Feature Adder",
                "milestone_type": "feature_implementation",
                "deliverables": ["solution.py"],
                "concept_ids": ["sec008_c1"],
                "runner": "python",
                "test_files": {"test_solution.py": test_suite_code},
            },
            {
                "index": 1,
                "name": "Fault Repair Adder",
                "milestone_type": "fault_repair",
                "deliverables": ["solution.py"],
                "concept_ids": ["sec008_c1"],
                "runner": "python",
                "test_files": {"test_solution.py": test_suite_code},
            },
        ],
        rubrics={"functional_threshold": 0.80, "quality_threshold": 0.75},
        defense_questions=[{"id": "q1"}, {"id": "q2"}, {"id": "q3"}],
        starter_files={"solution.py": "def add(a, b):\n    return a - b\n"},
        version=1,
        test_suite_version="v1.0.0",
        is_active=True,
    )

    tpl_no_tests = ProjectTemplate(
        id=2,
        domain_id=2,
        slug="py-sec008-untested",
        title="Untested Project Template",
        difficulty_level=1,
        tier="foundational",
        summary="No executable tests defined",
        problem_statement="Should fail closed without dummy pass.",
        prerequisites=["sec008_c1"],
        milestones=[
            {
                "index": 0,
                "name": "M0",
                "milestone_type": "feature_implementation",
                "deliverables": ["solution.py"],
                "concept_ids": ["sec008_c1"],
            }
        ],
        rubrics={"functional_threshold": 0.80, "quality_threshold": 0.75},
        defense_questions=[{"id": "q1"}, {"id": "q2"}, {"id": "q3"}],
        starter_files={"solution.py": "print('hi')\n"},
        version=1,
        test_suite_version="v1.0.0",
        is_active=True,
    )
    db.add_all([tpl_with_tests, tpl_no_tests])
    db.flush()

    storage_dir = tmp_path / "project_storage"
    storage_dir.mkdir(parents=True, exist_ok=True)

    def _stage_project(pid: int, tid: int, files: dict[str, str]) -> StudentProject:
        proj = StudentProject(
            id=pid,
            user_id=student.id,
            template_id=tid,
            status="in_progress",
            current_milestone_index=0,
            workspace_version=1,
            workspace_manifest={},
            rubric_scores={},
            defense_submission={},
        )
        db.add(proj)
        db.flush()
        manifest = {}
        for rp, content in files.items():
            b = content.encode("utf-8")
            h = stage_immutable_blob_atomic_noreplace(storage_dir, proj.id, b)
            manifest[rp] = {"hash": h, "size": len(b)}
        proj.workspace_manifest = manifest
        db.commit()
        reconcile_active_workspace_from_authoritative_manifest(db, storage_dir, proj.id, 1, manifest)
        return proj

    proj_tested = _stage_project(1, 1, {"solution.py": "def add(a, b):\n    return a + b\n"})
    proj_untested = _stage_project(2, 2, {"solution.py": "print('hi')\n"})
    proj_missing_deliv = _stage_project(3, 1, {"other.py": "x = 1\n"})

    def override_get_db():
        try:
            yield db
        finally:
            pass

    old_override = app.dependency_overrides.get(get_db)
    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as client:
        yield {
            "client": client,
            "db": db,
            "student": student,
            "storage_dir": storage_dir,
            "proj_tested": proj_tested,
            "proj_untested": proj_untested,
            "proj_missing_deliv": proj_missing_deliv,
        }

    if old_override is not None:
        app.dependency_overrides[get_db] = old_override
    else:
        app.dependency_overrides.pop(get_db, None)
    db.close()
    engine.dispose()


def _assert_no_completion_or_cui(db, client, student: User, proj_id: int, milestone_index: int, attempt_id: int):
    sub = client.post(
        f"/projects/{proj_id}/milestones/{milestone_index}/submit?attempt_id={attempt_id}",
        headers=_auth(student),
    )
    assert sub.status_code == 200
    assert sub.json()["attempt_passed"] is False
    assert sub.json()["cui_evidence_emitted"] is False

    proj = db.get(StudentProject, proj_id)
    assert proj.current_milestone_index == 0
    assert db.execute(select(func.count(ProjectCUIEvidenceLedger.id))).scalar_one() == 0
    assert db.execute(select(func.count(ConceptUnderstandingRecord.id))).scalar_one() == 0
    assert db.execute(select(func.count(UnderstandingAttemptHistory.id))).scalar_one() == 0


def test_sec008_missing_docker_returns_environment_unavailable_and_blocks_cui(sec008_env):
    """When Docker is unavailable, runner fails closed with environment_unavailable and never awards completion or CUI."""
    db = sec008_env["db"]
    c = sec008_env["client"]
    s = sec008_env["student"]
    proj = sec008_env["proj_tested"]
    storage_dir = sec008_env["storage_dir"]

    # Live .env keeps ALLOW_UNSAFE_HOST_EXECUTION=False, and project runner never falls back even if True in-memory
    from app.config import BACKEND_DIR, Settings
    assert Settings(_env_file=BACKEND_DIR / ".env").ALLOW_UNSAFE_HOST_EXECUTION is False

    with patch("app.services.project_runner_service.is_docker_available", return_value=False):
        att = execute_milestone_tests_isolated(db, proj.id, 0, storage_dir)

    assert att.passed is False
    assert att.is_infrastructure_failure is True
    assert att.functional_score == 0.0
    assert att.rubric_score == 0.0
    assert att.hidden_tests_passed == 0
    assert att.test_output["status"] == "environment_unavailable"
    assert att.test_output["verified"] is False
    _assert_no_completion_or_cui(db, c, s, proj.id, 0, att.id)


def test_sec008_missing_test_suite_fails_closed_even_when_docker_available(sec008_env):
    """Even when Docker is reachable, a milestone without executable tests fails closed (no sys.exit(0) stub)."""
    db = sec008_env["db"]
    c = sec008_env["client"]
    s = sec008_env["student"]
    proj = sec008_env["proj_untested"]
    storage_dir = sec008_env["storage_dir"]

    with patch("app.services.project_runner_service.is_docker_available", return_value=True), \
         patch("app.services.project_runner_service.subprocess.run") as mock_sub:
        att = execute_milestone_tests_isolated(db, proj.id, 0, storage_dir)
        mock_sub.assert_not_called()

    assert att.passed is False
    assert att.is_infrastructure_failure is True
    assert att.functional_score == 0.0
    assert att.test_output["status"] == "test_suite_unavailable"
    assert att.test_output["reason"] == "NO_EXECUTABLE_TEST_SUITE"
    _assert_no_completion_or_cui(db, c, s, proj.id, 0, att.id)


def test_sec008_missing_deliverables_fails_without_container_pass(sec008_env):
    """Missing required workspace deliverables fail immediately without spawning a passing container."""
    db = sec008_env["db"]
    c = sec008_env["client"]
    s = sec008_env["student"]
    proj = sec008_env["proj_missing_deliv"]
    storage_dir = sec008_env["storage_dir"]

    with patch("app.services.project_runner_service.is_docker_available", return_value=True), \
         patch("app.services.project_runner_service.subprocess.run") as mock_sub:
        att = execute_milestone_tests_isolated(db, proj.id, 0, storage_dir)
        mock_sub.assert_not_called()

    assert att.passed is False
    assert att.functional_score == 0.0
    assert att.test_output["status"] == "failed"
    assert att.test_output["reason"] == "MISSING_DELIVERABLES"
    assert "solution.py" in att.test_output["missing_files"]
    _assert_no_completion_or_cui(db, c, s, proj.id, 0, att.id)


def test_sec008_rejects_legacy_sys_exit_zero_stub_and_tampered_stdout(sec008_env):
    """Bare exit_code=0 without verified nonce test output is rejected, and student sys.exit(0) fails harness."""
    db = sec008_env["db"]
    c = sec008_env["client"]
    s = sec008_env["student"]
    proj = sec008_env["proj_tested"]
    storage_dir = sec008_env["storage_dir"]

    captured_cmds = []

    def _fake_stub_exit0(cmd, capture_output=True, text=True, timeout=30):
        captured_cmds.append(cmd)
        # Simulates the former SEC-008 stub output: exit code 0 without real test execution report
        return SimpleNamespace(returncode=0, stdout="Worker execution ready\n", stderr="")

    with patch("app.services.project_runner_service.is_docker_available", return_value=True), \
         patch("app.services.project_runner_service.shutil.which", return_value="docker"), \
         patch("app.services.project_runner_service.subprocess.run", side_effect=_fake_stub_exit0):
        att = execute_milestone_tests_isolated(db, proj.id, 0, storage_dir)

    assert len(captured_cmds) == 1
    cmd = captured_cmds[0]
    # Verify container hardening flags and complete absence of dummy sys.exit(0)
    assert "--network" in cmd and "none" in cmd
    assert "--cap-drop=ALL" in cmd
    assert "--security-opt=no-new-privileges" in cmd
    assert "--read-only" in cmd
    assert "--memory=512m" in cmd
    assert "--cpus=1.0" in cmd
    assert "--pids-limit=64" in cmd
    assert "sys.exit(0)" not in " ".join(cmd)

    # Must fail closed as malformed/unverified
    assert att.passed is False
    assert att.is_infrastructure_failure is True
    assert att.functional_score == 0.0
    assert att.test_output["status"] == "malformed_result"
    _assert_no_completion_or_cui(db, c, s, proj.id, 0, att.id)

    # Verify the actual Python harness script fails when student code calls sys.exit(0)
    with tempfile.TemporaryDirectory() as ws_tmp, tempfile.TemporaryDirectory() as tests_tmp:
        ws = Path(ws_tmp)
        ts = Path(tests_tmp)
        (ws / "solution.py").write_text("import sys\nsys.exit(0)\n", encoding="utf-8")
        (ts / "test_solution.py").write_text(
            "import unittest, solution\nclass T(unittest.TestCase):\n    def test_a(self):\n        self.assertEqual(solution.add(1,1), 2)\n",
            encoding="utf-8",
        )
        adapted_harness = _PYTHON_HARNESS_SCRIPT.replace('"/workspace"', repr(str(ws))).replace('"/tests"', repr(str(ts)))
        harness_file = ts / "_runner_test.py"
        harness_file.write_text(adapted_harness, encoding="utf-8")

        import sys
        proc = subprocess.run([sys.executable, str(harness_file), "testnonce123"], capture_output=True, text=True, timeout=10)
        assert proc.returncode != 0
        line = [l for l in proc.stdout.splitlines() if l.startswith(f"{RESULT_PREFIX_BASE}testnonce123:")][0]
        payload = json.loads(line.split(":", 1)[1])
        assert payload["passed"] is False
        assert payload["tests_errors"] >= 1


def test_sec008_genuine_passing_failing_and_compile_error_execution(sec008_env):
    """Genuinely passing tests award milestone + CUI; failing code and runtime/compile errors strictly fail."""
    db = sec008_env["db"]
    c = sec008_env["client"]
    s = sec008_env["student"]
    proj = sec008_env["proj_tested"]
    storage_dir = sec008_env["storage_dir"]

    real_subprocess_run = subprocess.run

    def _run_adapted_python_harness(cmd, capture_output=True, text=True, timeout=30):
        # Executes the exact staged workspace and read-only test harness in an isolated temp Python process
        # so student code & tests actually execute against each other (proving no stubbing).
        ws_dir = _extract_mounted_dir(cmd, "/workspace")
        tests_dir = _extract_mounted_dir(cmd, "/tests")
        nonce = _extract_nonce(cmd)
        adapted = _PYTHON_HARNESS_SCRIPT.replace('"/workspace"', repr(str(ws_dir))).replace('"/tests"', repr(str(tests_dir)))
        runner_copy = tests_dir / "_adapted_runner.py"
        runner_copy.write_text(adapted, encoding="utf-8")
        import sys
        return real_subprocess_run([sys.executable, "-B", str(runner_copy), nonce], capture_output=True, text=True, timeout=timeout)

    # 1. Failing student code (buggy subtraction instead of addition) -> FAILS
    bad_bytes = b"def add(a, b):\n    return a - b\n"
    bad_hash = stage_immutable_blob_atomic_noreplace(storage_dir, proj.id, bad_bytes)
    proj.workspace_manifest = {"solution.py": {"hash": bad_hash, "size": len(bad_bytes)}}
    db.commit()

    with patch("app.services.project_runner_service.is_docker_available", return_value=True), \
         patch("app.services.project_runner_service.shutil.which", return_value="docker"), \
         patch("app.services.project_runner_service.subprocess.run", side_effect=_run_adapted_python_harness):
        att_fail = execute_milestone_tests_isolated(db, proj.id, 0, storage_dir)

    assert att_fail.passed is False
    assert att_fail.is_infrastructure_failure is False
    assert att_fail.hidden_tests_total == 3
    assert att_fail.hidden_tests_passed == 1  # only (0, 0) passes
    assert att_fail.functional_score < 0.80
    assert att_fail.rubric_score == 0.0
    _assert_no_completion_or_cui(db, c, s, proj.id, 0, att_fail.id)

    # 2. Syntax / compile error in student code -> FAILS with 0 score
    syn_bytes = b"def add(a, b):\n    return (a +\n"
    syn_hash = stage_immutable_blob_atomic_noreplace(storage_dir, proj.id, syn_bytes)
    proj.workspace_manifest = {"solution.py": {"hash": syn_hash, "size": len(syn_bytes)}}
    db.commit()

    with patch("app.services.project_runner_service.is_docker_available", return_value=True), \
         patch("app.services.project_runner_service.shutil.which", return_value="docker"), \
         patch("app.services.project_runner_service.subprocess.run", side_effect=_run_adapted_python_harness):
        att_syn = execute_milestone_tests_isolated(db, proj.id, 0, storage_dir)

    assert att_syn.passed is False
    assert att_syn.functional_score == 0.0
    assert att_syn.rubric_score == 0.0
    _assert_no_completion_or_cui(db, c, s, proj.id, 0, att_syn.id)

    # 3. Genuine passing solution -> PASSES 3/3, advances milestone, emits transfer CUI!
    ok_bytes = b"def add(a, b):\n    return a + b\n"
    ok_hash = stage_immutable_blob_atomic_noreplace(storage_dir, proj.id, ok_bytes)
    proj.workspace_manifest = {"solution.py": {"hash": ok_hash, "size": len(ok_bytes)}}
    db.commit()

    with patch("app.services.project_runner_service.is_docker_available", return_value=True), \
         patch("app.services.project_runner_service.shutil.which", return_value="docker"), \
         patch("app.services.project_runner_service.subprocess.run", side_effect=_run_adapted_python_harness):
        att_pass = execute_milestone_tests_isolated(db, proj.id, 0, storage_dir)

    assert att_pass.passed is True
    assert att_pass.is_infrastructure_failure is False
    assert att_pass.functional_score == 1.0
    assert att_pass.rubric_score == 0.85
    assert att_pass.hidden_tests_passed == 3
    assert att_pass.hidden_tests_total == 3

    sub_ok = c.post(f"/projects/{proj.id}/milestones/0/submit?attempt_id={att_pass.id}", headers=_auth(s))
    assert sub_ok.status_code == 200
    assert sub_ok.json()["attempt_passed"] is True
    assert sub_ok.json()["cui_evidence_emitted"] is True
    assert sub_ok.json()["current_milestone_index"] == 1

    rec = db.execute(select(ConceptUnderstandingRecord).where(ConceptUnderstandingRecord.user_id == s.id)).scalar_one()
    assert rec.transfer_score == 1.0

    # 4. Fault repair milestone verifies pre-patch starter code fails and repaired code passes -> debug CUI!
    with patch("app.services.project_runner_service.is_docker_available", return_value=True), \
         patch("app.services.project_runner_service.shutil.which", return_value="docker"), \
         patch("app.services.project_runner_service.subprocess.run", side_effect=_run_adapted_python_harness):
        att_repair = execute_milestone_tests_isolated(db, proj.id, 1, storage_dir)

    assert att_repair.passed is True
    assert att_repair.defect_reproduced_pre_patch is True
    assert att_repair.defect_repaired_post_patch is True
    sub_rep = c.post(f"/projects/{proj.id}/milestones/1/submit?attempt_id={att_repair.id}", headers=_auth(s))
    assert sub_rep.status_code == 200
    assert sub_rep.json()["cui_evidence_emitted"] is True
    db.refresh(rec)
    assert rec.debug_score == 1.0


def test_sec008_timeout_cleanup_and_malformed_result_variants(sec008_env):
    """Timeouts kill/remove the container and malformed/tampered JSON outputs fail closed."""
    db = sec008_env["db"]
    c = sec008_env["client"]
    s = sec008_env["student"]
    proj = sec008_env["proj_tested"]
    storage_dir = sec008_env["storage_dir"]

    # 1. Timeout triggers docker kill & docker rm -f, returns infra failure
    calls = []

    def _timeout_side_effect(cmd, *args, **kwargs):
        calls.append(cmd)
        if cmd[1] == "run":
            raise subprocess.TimeoutExpired(cmd=cmd, timeout=30)
        return SimpleNamespace(returncode=0, stdout="", stderr="")

    with patch("app.services.project_runner_service.is_docker_available", return_value=True), \
         patch("app.services.project_runner_service.shutil.which", return_value="docker"), \
         patch("app.services.project_runner_service.subprocess.run", side_effect=_timeout_side_effect):
        att_to = execute_milestone_tests_isolated(db, proj.id, 0, storage_dir)

    assert att_to.passed is False
    assert att_to.is_infrastructure_failure is True
    assert att_to.functional_score == 0.0
    assert att_to.test_output["status"] == "timeout"
    assert any(cmd[1] == "kill" for cmd in calls)
    assert any(cmd[1] == "rm" for cmd in calls)
    _assert_no_completion_or_cui(db, c, s, proj.id, 0, att_to.id)

    # 2. Malformed outputs (corrupt JSON, wrong nonce, inconsistent pass=True with tests_failed=1, exit 125 Docker failure)
    malformed_cases = [
        lambda cmd: SimpleNamespace(returncode=0, stdout="", stderr=""),
        lambda cmd: SimpleNamespace(returncode=0, stdout=f"{RESULT_PREFIX_BASE}{_extract_nonce(cmd)}:not-json\n", stderr=""),
        lambda cmd: SimpleNamespace(returncode=0, stdout=f"{RESULT_PREFIX_BASE}wrongnonce:" + json.dumps({"passed": True, "tests_total": 3, "tests_passed": 3, "tests_failed": 0, "tests_errors": 0}) + "\n", stderr=""),
        lambda cmd: SimpleNamespace(returncode=0, stdout=f"{RESULT_PREFIX_BASE}{_extract_nonce(cmd)}:" + json.dumps({"passed": True, "tests_total": 3, "tests_passed": 2, "tests_failed": 1, "tests_errors": 0}) + "\n", stderr=""),
        lambda cmd: SimpleNamespace(returncode=125, stdout="", stderr="docker: Error response from daemon: pull access denied"),
    ]

    for case_fn in malformed_cases:
        with patch("app.services.project_runner_service.is_docker_available", return_value=True), \
             patch("app.services.project_runner_service.shutil.which", return_value="docker"), \
             patch("app.services.project_runner_service.subprocess.run", side_effect=lambda cmd, *a, **kw: case_fn(cmd)):
            att_bad = execute_milestone_tests_isolated(db, proj.id, 0, storage_dir)
            assert att_bad.passed is False
            assert att_bad.is_infrastructure_failure is True
            assert att_bad.functional_score == 0.0
            assert att_bad.rubric_score == 0.0
            _assert_no_completion_or_cui(db, c, s, proj.id, 0, att_bad.id)
