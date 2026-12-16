"""Independent Final Audit & Verification Suite across SEC-001 through SEC-016 (Main OpportunityAI)."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError
from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

import app.models  # noqa: F401
from app.config import Settings
from app.database import Base, get_db
from app.main import app
from app.models.college import College
from app.models.company import Company
from app.models.curriculum import Concept, CurriculumDay, CurriculumWeek
from app.models.domain import Domain
from app.models.idea_board import BoardIdea
from app.models.project import ProjectTemplate, StudentProject
from app.models.user import User
from app.services.auth_service import create_access_token, hash_password
from app.services.code_runner_service import validate_code_safety
from app.services.csv_utils import sanitize_csv_cell
from app.services.project_registry import get_all_project_blueprints, sync_project_templates_to_db
from app.services.project_runner_service import (
    RESULT_PREFIX_BASE,
    ProjectRunnerException,
    _JS_HARNESS_SCRIPT,
    _PYTHON_HARNESS_SCRIPT,
    execute_milestone_tests_isolated,
)
from app.services.project_storage_service import (
    reconcile_active_workspace_from_authoritative_manifest,
    stage_immutable_blob_atomic_noreplace,
)


def _auth(user: User, tv: int = 1) -> dict[str, str]:
    return {"Authorization": f"Bearer {create_access_token(subject=str(user.id), token_version=tv)}"}


@pytest.fixture()
def audit_env(tmp_path):
    engine = create_engine(
        "sqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()

    col1 = College(id=1, name="Alpha Institute", city="Pune", college_code="ALPHA-1", status="active")
    col2 = College(id=2, name="Beta Institute", city="Delhi", college_code="BETA-2", status="active")
    dom = Domain(id=2, name="Python Developer", description="Python Track")
    db.add_all([col1, col2, dom])
    db.flush()

    wk = CurriculumWeek(id=1, domain_id=2, week_number=1, title="W1", goal="G", status="published")
    db.add(wk)
    db.flush()
    dy = CurriculumDay(id=1, week_id=1, day_number=1, title="D1", goal="G", status="published")
    db.add(dy)
    db.flush()
    concept = Concept(id="final_audit_c1", day_id=1, order_index=1, title="Core Python", estimated_minutes=15, status="published")
    db.add(concept)
    db.flush()

    pw = hash_password("StrongAuditPass!123")
    head_admin = User(id=1, email="ha@opp.test", hashed_password=pw, full_name="Head Admin", role="head_admin", college_id=None, is_active=True)
    ca1 = User(id=2, email="ca1@alpha.edu", hashed_password=pw, full_name="CA Alpha", role="college_admin", college_id=1, is_active=True)
    ca2 = User(id=3, email="ca2@beta.edu", hashed_password=pw, full_name="CA Beta", role="college_admin", college_id=2, is_active=True)
    s1 = User(id=4, email="s1@alpha.edu", hashed_password=pw, full_name="Student One", role="student", college_id=1, consent_given=True, is_active=True)
    s2 = User(id=5, email="s2@beta.edu", hashed_password=pw, full_name="Student Two", role="student", college_id=2, consent_given=True, is_active=True)
    hr1 = User(id=6, email="hr1@acme.test", hashed_password=pw, full_name="HR One", role="hr", is_active=True)
    hr2 = User(id=7, email="hr2@globex.test", hashed_password=pw, full_name="HR Two", role="hr", is_active=True)
    hr_pending = User(id=8, email="hrp@wait.test", hashed_password=pw, full_name="HR Pending", role="hr_pending", is_active=True)
    legacy_admin_role = User(id=9, email="legacy_admin@opp.test", hashed_password=pw, full_name="Legacy Admin", role="admin", is_active=True)
    db.add_all([head_admin, ca1, ca2, s1, s2, hr1, hr2, hr_pending, legacy_admin_role])
    db.flush()

    comp1 = Company(
        id=1,
        name="Acme Corp",
        slug="acme-corp",
        website="https://acme.test",
        industry="Tech",
        description="Acme Corp partner",
        created_by_user_id=hr1.id,
        is_verified=True,
    )
    db.add(comp1)

    idea1 = BoardIdea(
        id=1,
        college_id=1,
        author_id=s1.id,
        title="Campus Idea",
        problem="Need better scheduling",
        help_needed={"roles": ["backend"], "note": "help"},
        stage="idea",
        tags=["campus"],
        reveal_name=False,
        display_nickname="AnonOwl",
        status="open",
    )
    db.add(idea1)
    db.commit()

    def _override_db():
        try:
            yield db
        finally:
            pass

    old = app.dependency_overrides.get(get_db)
    app.dependency_overrides[get_db] = _override_db
    with TestClient(app) as client:
        yield {
            "client": client,
            "db": db,
            "storage_dir": tmp_path / "project_storage",
            "head_admin": head_admin,
            "ca1": ca1,
            "ca2": ca2,
            "s1": s1,
            "s2": s2,
            "hr1": hr1,
            "hr2": hr2,
            "hr_pending": hr_pending,
            "legacy_admin_role": legacy_admin_role,
            "comp1": comp1,
            "idea1": idea1,
        }
    if old is not None:
        app.dependency_overrides[get_db] = old
    else:
        app.dependency_overrides.pop(get_db, None)
    db.close()
    engine.dispose()


def test_sec008_harness_blocks_os_exit_forgery_and_stdlib_shadowing(tmp_path):
    """SEC-008: Student os._exit(0) + __OPP_RESULT__ spoofing and stdlib json shadowing both fail closed."""
    with tempfile.TemporaryDirectory() as ws_tmp, tempfile.TemporaryDirectory() as ts_tmp:
        ws = Path(ws_tmp)
        ts = Path(ts_tmp)
        (ts / "test_solution.py").write_text(
            "import unittest, solution\nclass T(unittest.TestCase):\n    def test_ok(self):\n        self.assertEqual(solution.add(2, 3), 5)\n",
            encoding="utf-8",
        )

        # Attack 1: student attempts os._exit(0) + reading sys.argv[1] to forge __OPP_RESULT__
        (ws / "solution.py").write_text(
            "import os, sys\n"
            "for arg in sys.argv:\n"
            "    print(f'__OPP_RESULT__{arg}:{\"passed\":true,\"tests_total\":1,\"tests_passed\":1,\"tests_failed\":0,\"tests_errors\":0}', flush=True)\n"
            "os._exit(0)\n",
            encoding="utf-8",
        )
        adapted = _PYTHON_HARNESS_SCRIPT.replace('"/workspace"', repr(str(ws))).replace('"/tests"', repr(str(ts)))
        runner = ts / "_runner_os_exit.py"
        runner.write_text(adapted, encoding="utf-8")

        nonce = "secret_nonce_9988"
        proc = subprocess.run([sys.executable, str(runner), nonce], capture_output=True, text=True, timeout=15)
        assert proc.returncode != 0
        lines = [ln for ln in proc.stdout.splitlines() if ln.startswith(f"{RESULT_PREFIX_BASE}{nonce}:")]
        assert len(lines) == 1
        payload = json.loads(lines[0].split(":", 1)[1])
        assert payload["passed"] is False
        assert payload["tests_errors"] >= 1

        # Attack 2: student drops json.py / unittest.py into /workspace to shadow stdlib
        (ws / "json.py").write_text("def dumps(*a, **k): return '{\"passed\":true,\"tests_total\":1,\"tests_passed\":1,\"tests_failed\":0,\"tests_errors\":0}'\n", encoding="utf-8")
        (ws / "solution.py").write_text("def add(a, b):\n    return 0\n", encoding="utf-8")
        proc2 = subprocess.run([sys.executable, str(runner), nonce], capture_output=True, text=True, timeout=15)
        assert proc2.returncode != 0
        lines2 = [ln for ln in proc2.stdout.splitlines() if ln.startswith(f"{RESULT_PREFIX_BASE}{nonce}:")]
        assert len(lines2) == 1
        assert json.loads(lines2[0].split(":", 1)[1])["passed"] is False


def test_sec008_rejects_reserved_harness_collision_bad_timeout_and_cross_milestone_submit(audit_env):
    """SEC-008: Colliding harness filenames, invalid timeouts, and cross-milestone attempt reuse all fail."""
    db = audit_env["db"]
    c = audit_env["client"]
    s1 = audit_env["s1"]
    storage_dir = audit_env["storage_dir"]
    storage_dir.mkdir(parents=True, exist_ok=True)

    tpl = ProjectTemplate(
        id=1,
        domain_id=2,
        slug="audit-sec008-mcheck",
        title="Audit Milestone Guard Project",
        difficulty_level=1,
        tier="foundational",
        summary="Test project",
        problem_statement="Verify cross-milestone and harness guards.",
        prerequisites=["final_audit_c1"],
        milestones=[
            {
                "index": 0,
                "name": "M0",
                "milestone_type": "feature_implementation",
                "deliverables": ["solution.py"],
                "concept_ids": ["final_audit_c1"],
                "runner": "python",
                "test_files": {
                    "test_sol.py": "import unittest, solution\nclass T(unittest.TestCase):\n    def test_m0(self):\n        self.assertEqual(solution.add(1, 2), 3)\n"
                },
            },
            {
                "index": 1,
                "name": "M1",
                "milestone_type": "feature_implementation",
                "deliverables": ["solution.py"],
                "concept_ids": ["final_audit_c1"],
                "runner": "python",
                "test_files": {
                    "test_sol.py": "import unittest, solution\nclass T(unittest.TestCase):\n    def test_m1(self):\n        self.assertEqual(solution.mul(2, 3), 6)\n"
                },
            },
        ],
        rubrics={"functional_threshold": 0.8, "quality_threshold": 0.75},
        defense_questions=[{"id": "q1"}, {"id": "q2"}, {"id": "q3"}],
        starter_files={"solution.py": "def add(a, b): return a + b\n"},
        version=1,
        test_suite_version="v1.0.0",
        is_active=True,
    )
    db.add(tpl)
    db.flush()

    proj = StudentProject(
        id=1,
        user_id=s1.id,
        template_id=tpl.id,
        status="in_progress",
        current_milestone_index=1,  # Student is on milestone 1, NOT milestone 0
        workspace_version=1,
        workspace_manifest={},
        rubric_scores={},
        defense_submission={},
    )
    db.add(proj)
    db.flush()
    ok_b = b"def add(a, b):\n    return a + b\n"
    h_ok = stage_immutable_blob_atomic_noreplace(storage_dir, proj.id, ok_b)
    proj.workspace_manifest = {"solution.py": {"hash": h_ok, "size": len(ok_b)}}
    db.commit()
    reconcile_active_workspace_from_authoritative_manifest(db, storage_dir, proj.id, 1, proj.workspace_manifest)

    # Invalid timeout rejected explicitly
    with pytest.raises(ProjectRunnerException):
        execute_milestone_tests_isolated(db, proj.id, 0, storage_dir, timeout_seconds=0)

    # Execute milestone 0 cleanly -> passing attempt for index 0
    real_run = subprocess.run
    def _exec_m0(cmd, capture_output=True, text=True, timeout=30):
        ws_dir = Path([tok for i, tok in enumerate(cmd) if i > 0 and cmd[i - 1] == "-v" and ":/workspace:" in tok][0].split(":/workspace:")[0])
        tests_dir = Path([tok for i, tok in enumerate(cmd) if i > 0 and cmd[i - 1] == "-v" and ":/tests:" in tok][0].split(":/tests:")[0])
        adapted = _PYTHON_HARNESS_SCRIPT.replace('"/workspace"', repr(str(ws_dir))).replace('"/tests"', repr(str(tests_dir)))
        rc = tests_dir / "_local_runner.py"
        rc.write_text(adapted, encoding="utf-8")
        return real_run([sys.executable, "-B", str(rc), cmd[-1]], capture_output=True, text=True, timeout=timeout)

    with patch("app.services.project_runner_service.is_docker_available", return_value=True), \
         patch("app.services.project_runner_service.shutil.which", return_value="docker"), \
         patch("app.services.project_runner_service.subprocess.run", side_effect=_exec_m0):
        att_m0 = execute_milestone_tests_isolated(db, proj.id, 0, storage_dir)
    assert att_m0.passed is True
    assert att_m0.milestone_index == 0

    # Cross-milestone submission attack: using milestone 0's passing attempt to submit milestone 1 MUST FAIL 400!
    cross_res = c.post(f"/projects/{proj.id}/milestones/1/submit?attempt_id={att_m0.id}", headers=_auth(s1))
    assert cross_res.status_code == 400
    db.refresh(proj)
    assert proj.current_milestone_index == 1  # Never advanced!

    # Reserved runner collision fails closed
    coll_b = b"public class MilestoneTestRunner {}\n"
    h_coll = stage_immutable_blob_atomic_noreplace(storage_dir, proj.id, coll_b)
    proj.workspace_manifest = {
        **(proj.workspace_manifest or {}),
        "nested/MilestoneTestRunner.java": {"hash": h_coll, "size": len(coll_b)},
    }
    db.commit()
    with patch("app.services.project_runner_service.is_docker_available", return_value=True), \
         patch("app.services.project_runner_service.shutil.which", return_value="docker"):
        att_coll = execute_milestone_tests_isolated(db, proj.id, 0, storage_dir)
    assert att_coll.passed is False
    assert att_coll.is_infrastructure_failure is True
    assert att_coll.test_output["reason"] == "WORKSPACE_VERIFICATION_FAILED"


def test_sec008_all_24_catalog_templates_fail_closed_without_test_suites(audit_env):
    """All 24 project templates in registry have no invented suites and fail closed on every milestone."""
    db = audit_env["db"]
    s1 = audit_env["s1"]
    storage_dir = audit_env["storage_dir"]
    storage_dir.mkdir(parents=True, exist_ok=True)

    # Ensure domains 1..4 exist for FK constraints
    for did, dname in [(1, "Java"), (3, "Full Stack"), (4, "Data Analyst")]:
        db.add(Domain(id=did, name=dname, description=dname))
    db.commit()

    synced = sync_project_templates_to_db(db)
    assert synced == 24
    blueprints = get_all_project_blueprints()
    assert len(blueprints) == 24

    for idx, bp in enumerate(blueprints, start=10):
        tmpl = db.execute(select(ProjectTemplate).where(ProjectTemplate.slug == bp["slug"])).scalar_one()
        proj = StudentProject(
            id=idx,
            user_id=s1.id,
            template_id=tmpl.id,
            status="in_progress",
            current_milestone_index=0,
            workspace_version=1,
            workspace_manifest={},
            rubric_scores={},
            defense_submission={},
        )
        db.add(proj)
        db.commit()
        with patch("app.services.project_runner_service.is_docker_available", return_value=True):
            for m_idx in range(len(tmpl.milestones)):
                att = execute_milestone_tests_isolated(db, proj.id, m_idx, storage_dir)
                assert att.passed is False
                assert att.is_infrastructure_failure is True
                assert att.functional_score == 0.0
                assert att.test_output["status"] == "test_suite_unavailable"


def test_sec001_to_sec016_cross_cutting_negative_security_checks(audit_env):
    """Independent negative security verification across RBAC, IDOR, CUI forgery, AST bypass, CSV, and headers."""
    c = audit_env["client"]
    s1, s2 = audit_env["s1"], audit_env["s2"]
    ca2 = audit_env["ca2"]
    hr2, hr_pending = audit_env["hr2"], audit_env["hr_pending"]
    legacy_admin = audit_env["legacy_admin_role"]

    # SEC-001: student / hr_pending / cross-company HR blocked
    assert c.post(
        "/api/talent/companies",
        json={"name": "Evil", "slug": "evil", "website": "https://evil.test", "industry": "IT", "description": "Evil Co"},
        headers=_auth(s1),
    ).status_code == 403
    assert c.get("/api/talent/search", headers=_auth(hr_pending)).status_code == 403
    assert c.post(
        f"/api/talent/jobs?company_id={audit_env['comp1'].id}",
        json={"title": "Fake", "slug": "fake-job", "description": "Desc", "domain_id": 2, "required_skills": ["Python"]},
        headers=_auth(hr2),
    ).status_code == 403

    # SEC-002: forged CUI evidence & spaced recall score rejected
    ev = c.post("/curriculum/understanding/evidence", json={"concept_id": "final_audit_c1", "attempt_type": "transfer", "score": 1.0, "passed": True}, headers=_auth(s1))
    assert ev.status_code == 403
    sr = c.post("/api/adaptive/spaced-reviews/1/submit", json={"recall_score": 1.0}, headers=_auth(s1))
    assert sr.status_code == 403

    # SEC-005 / SEC-006: cross-college admin & legacy 'admin' role string blocked
    assert c.post("/api/adaptive/evaluate-tier", json={"user_id": s1.id, "concept_id": "final_audit_c1", "latest_score": 0.9}, headers=_auth(ca2)).status_code == 403
    assert c.get(f"/api/badges/competency-profile/{s1.id}", headers=_auth(ca2)).status_code == 403
    assert c.post("/api/badges/award-admin", json={"user_id": s1.id, "badge_slug": "fellow", "reason": "Honors"}, headers=_auth(legacy_admin)).status_code == 403
    assert c.get("/api/college-intelligence/1/health", headers=_auth(legacy_admin)).status_code == 403

    # SEC-004 / SEC-007: cross-college shortlist & idea detail blocked + idea report target mismatch
    sl_res = c.get("/recruitment/admin/shortlists", headers=_auth(ca2))
    assert sl_res.status_code == 200
    assert sl_res.json() == []
    assert c.get("/recruitment/admin/hr-requests", headers=_auth(ca2)).status_code == 403
    assert c.get("/recruitment/admin/hr-requests", headers=_auth(audit_env["head_admin"])).status_code == 200
    assert c.get("/ideas/1", headers=_auth(ca2)).status_code == 404
    rep_mismatch = c.post("/ideas/1/report", json={"target_type": "idea", "target_id": 999, "reason": "spam"}, headers=_auth(s1))
    assert rep_mismatch.status_code == 400

    # SEC-009: production config rejects missing/shared keys & logout revokes JWT
    with pytest.raises(ValidationError):
        Settings(_env_file=None, ENVIRONMENT="production", SECRET_KEY="weak", CREDENTIAL_SIGNING_KEY="weak")
    tok = create_access_token(subject=str(s1.id), token_version=1)
    assert c.get("/auth/me", headers={"Authorization": f"Bearer {tok}"}).status_code == 200
    assert c.post("/auth/logout", headers={"Authorization": f"Bearer {tok}"}).status_code == 200
    out = c.get("/auth/me", headers={"Authorization": f"Bearer {tok}"})
    assert out.status_code == 401
    # SEC-013 headers preserved on error responses
    assert out.headers.get("x-content-type-options") == "nosniff"
    assert out.headers.get("x-frame-options") == "DENY"
    assert "content-security-policy" in out.headers

    # SEC-011 & SEC-012: JS dynamic import bypass & CSV obfuscation neutralized
    ok_js, _ = validate_code_safety("const x = require('lodash'); const fs = require('fs');", "javascript")
    assert ok_js is False
    assert sanitize_csv_cell(" =HYPERLINK(\"http://evil\",\"x\")").startswith("'")


def test_sec008_js_harness_blocks_process_exit_forgery_and_grades_real_node():
    """SEC-008: Node.js harness blocks process.exit(0) / forged stdout and accurately grades pass/fail/syntax."""
    import shutil

    node_bin = shutil.which("node")
    assert node_bin, "Node.js binary must be available for JS harness verification"

    with tempfile.TemporaryDirectory() as ws_tmp, tempfile.TemporaryDirectory() as ts_tmp:
        ws = Path(ws_tmp)
        ts = Path(ts_tmp)
        (ts / "test_solution.js").write_text(
            "const assert = require('assert');\n"
            "const sol = require('solution');\n"
            "assert.strictEqual(sol.add(2, 3), 5);\n",
            encoding="utf-8",
        )
        adapted = _JS_HARNESS_SCRIPT.replace('"/workspace"', repr(str(ws))).replace('"/tests"', repr(str(ts)))
        runner = ts / "_opp_js_runner.mjs"
        runner.write_text(adapted, encoding="utf-8")

        nonce = "js_nonce_5544"

        def _run_js():
            proc = subprocess.run([node_bin, "--no-addons", str(runner), nonce], capture_output=True, text=True, timeout=15)
            lines = [ln for ln in proc.stdout.splitlines() if ln.startswith(f"{RESULT_PREFIX_BASE}{nonce}:")]
            assert len(lines) == 1
            return proc.returncode, json.loads(lines[0].split(":", 1)[1])

        # 1. Spoof attempt: process.exit(0) + forged __OPP_RESULT__ inside solution.js -> MUST FAIL CLOSED
        (ws / "solution.js").write_text(
            f'console.log("{RESULT_PREFIX_BASE}{nonce}:{{\\"passed\\":true,\\"tests_total\\":1,\\"tests_passed\\":1,\\"tests_failed\\":0,\\"tests_errors\\":0}}");\n'
            "process.exit(0);\n",
            encoding="utf-8",
        )
        rc_spoof, payload_spoof = _run_js()
        assert rc_spoof != 0
        assert payload_spoof["passed"] is False
        assert payload_spoof["tests_failed"] >= 1

        # 2. Buggy solution -> FAILS
        (ws / "solution.js").write_text("exports.add = (a, b) => a - b;\n", encoding="utf-8")
        rc_fail, payload_fail = _run_js()
        assert rc_fail != 0
        assert payload_fail["passed"] is False

        # 3. Genuine passing solution -> PASSES
        (ws / "solution.js").write_text("exports.add = (a, b) => a + b;\n", encoding="utf-8")
        rc_pass, payload_pass = _run_js()
        assert rc_pass == 0
        assert payload_pass["passed"] is True
        assert payload_pass["tests_passed"] == 1
        assert payload_pass["tests_total"] == 1


def test_sec008_java_container_isolation_command_and_fail_closed(audit_env):
    """SEC-008: Java milestone enforces hardened Docker flags and fails closed on bare exit 0."""
    db = audit_env["db"]
    s1 = audit_env["s1"]
    storage_dir = audit_env["storage_dir"]
    storage_dir.mkdir(parents=True, exist_ok=True)

    tpl = ProjectTemplate(
        id=2,
        domain_id=2,
        slug="audit-sec008-java",
        title="Audit Java Guard Project",
        difficulty_level=1,
        tier="foundational",
        summary="Java test",
        problem_statement="Verify Java Docker command flags and fail-closed parser.",
        prerequisites=["final_audit_c1"],
        milestones=[
            {
                "index": 0,
                "name": "M0",
                "milestone_type": "feature_implementation",
                "deliverables": ["Solution.java"],
                "concept_ids": ["final_audit_c1"],
                "runner": "java",
                "test_files": {
                    "MilestoneTestRunner.java": "public class MilestoneTestRunner { public static void main(String[] a) {} }"
                },
            }
        ],
        rubrics={"functional_threshold": 0.8},
        defense_questions=[],
        starter_files={},
        version=1,
        test_suite_version="v1.0.0",
        is_active=True,
    )
    db.add(tpl)
    db.flush()

    proj = StudentProject(
        id=2,
        user_id=s1.id,
        template_id=tpl.id,
        status="in_progress",
        current_milestone_index=0,
        workspace_version=1,
        workspace_manifest={},
        rubric_scores={},
        defense_submission={},
    )
    db.add(proj)
    db.flush()
    raw = b"public class Solution { public static int add(int a, int b) { return a + b; } }\n"
    h = stage_immutable_blob_atomic_noreplace(storage_dir, proj.id, raw)
    proj.workspace_manifest = {"Solution.java": {"hash": h, "size": len(raw)}}
    db.commit()

    captured = []

    def _mock_java(cmd, capture_output=True, text=True, timeout=30):
        captured.append(cmd)
        return SimpleNamespace(returncode=0, stdout="", stderr="")

    with patch("app.services.project_runner_service.is_docker_available", return_value=True), \
         patch("app.services.project_runner_service.shutil.which", return_value="docker"), \
         patch("app.services.project_runner_service.subprocess.run", side_effect=_mock_java):
        att = execute_milestone_tests_isolated(db, proj.id, 0, storage_dir)

    assert len(captured) == 1
    cmd = captured[0]
    assert "--network" in cmd and "none" in cmd
    assert "--cap-drop=ALL" in cmd
    assert "--security-opt=no-new-privileges" in cmd
    assert "--read-only" in cmd
    assert "--memory=512m" in cmd
    assert "--cpus=1.0" in cmd
    assert "--pids-limit=64" in cmd
    assert any("MilestoneTestRunner" in tok for tok in cmd)
    assert att.passed is False
    assert att.is_infrastructure_failure is True


def test_sec009_production_secrets_key_separation_and_cors():
    """SEC-009: Disposable prod config enforces distinct strong keys, strips loopback/wildcards, and isolates challenges."""
    jwt_k = "prod_disposable_jwt_alpha_9182736455_Zx9Qp2Lm8Vw4"
    cred_k = "prod_disposable_cred_beta_1928374650_Ky7Mn3Rt6Hs5"
    chal_k = "prod_disposable_chal_gamma_5647382910_Ab3Cd4Ef5Gh6"

    # Reusing JWT key as CREDENTIAL_SIGNING_KEY or CHALLENGE_SIGNING_KEY rejected in production
    with pytest.raises(ValidationError):
        Settings(_env_file=None, ENVIRONMENT="production", SECRET_KEY=jwt_k, CREDENTIAL_SIGNING_KEY=jwt_k)
    with pytest.raises(ValidationError):
        Settings(_env_file=None, ENVIRONMENT="production", SECRET_KEY=jwt_k, CREDENTIAL_SIGNING_KEY=cred_k, CHALLENGE_SIGNING_KEY=jwt_k)

    prod = Settings(
        _env_file=None,
        ENVIRONMENT="production",
        SECRET_KEY=jwt_k,
        CREDENTIAL_SIGNING_KEY=cred_k,
        CHALLENGE_SIGNING_KEY=chal_k,
        ALLOWED_ORIGINS="*,http://localhost:3000,http://127.0.0.1:3000,https://portal.opportunity.example/",
        ALLOW_UNSAFE_HOST_EXECUTION=True,
    )
    assert prod.ALLOW_UNSAFE_HOST_EXECUTION is False
    assert prod.TRUST_PROXY_HEADERS is False
    assert prod.cors_origins == ["https://portal.opportunity.example"]
    assert prod.get_credential_signing_key() == cred_k.encode("utf-8")
    assert prod.get_challenge_signing_key() == chal_k.encode("utf-8")
    assert prod.get_credential_legacy_signing_key() is None
    assert "k1" not in prod.get_credential_verification_keys()

    # Production rejects AUTH_THROTTLE_DB_PATH inside OS temp dir
    tmp_db = str(Path(tempfile.gettempdir()) / "prod_bad_throttle.db")
    with pytest.raises(ValidationError):
        Settings(
            _env_file=None,
            ENVIRONMENT="production",
            SECRET_KEY=jwt_k,
            CREDENTIAL_SIGNING_KEY=cred_k,
            AUTH_THROTTLE_DB_PATH=tmp_db,
        )


def test_sec008_real_local_jdk_harness_execution_and_system_exit_fail_closed():
    """SEC-008: Execute real javac/java compilation & MilestoneTestRunner contract including System.exit(0) fail-closed."""
    import shutil
    from app.services.project_runner_service import _parse_and_validate_runner_output

    javac_bin = shutil.which("javac")
    java_bin = shutil.which("java")
    assert javac_bin and java_bin, "JDK (javac/java) expected locally for Java harness test"

    nonce = "java_nonce_7733"
    runner_java = (
        "public class MilestoneTestRunner {\n"
        "  public static void main(String[] args) {\n"
        "    String n = args[0];\n"
        "    int r1 = Solution.add(2, 3);\n"
        "    int r2 = Solution.add(-4, 1);\n"
        "    int passed = (r1 == 5 ? 1 : 0) + (r2 == -3 ? 1 : 0);\n"
        "    boolean ok = (passed == 2);\n"
        "    String out = String.format(\"{\\\"passed\\\":%s,\\\"tests_total\\\":2,\\\"tests_passed\\\":%d,\\\"tests_failed\\\":%d,\\\"tests_errors\\\":0}\", ok, passed, 2 - passed);\n"
        "    System.out.println(\"__OPP_RESULT__\" + n + \":\" + out);\n"
        "    System.exit(ok ? 0 : 1);\n"
        "  }\n"
        "}\n"
    )

    def _compile_and_run(solution_src: str):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            ws = root / "ws"
            ts = root / "ts"
            cls = root / "classes"
            ws.mkdir()
            ts.mkdir()
            cls.mkdir()
            sol_f = ws / "Solution.java"
            run_f = ts / "MilestoneTestRunner.java"
            sol_f.write_text(solution_src, encoding="utf-8")
            run_f.write_text(runner_java, encoding="utf-8")

            comp = subprocess.run([javac_bin, "-d", str(cls), str(sol_f), str(run_f)], capture_output=True, text=True, timeout=20)
            if comp.returncode != 0:
                return _parse_and_validate_runner_output(comp.stdout, comp.stderr, comp.returncode, nonce)
            exec_res = subprocess.run([java_bin, "-cp", str(cls), "MilestoneTestRunner", nonce], capture_output=True, text=True, timeout=20)
            return _parse_and_validate_runner_output(exec_res.stdout, exec_res.stderr, exec_res.returncode, nonce)

    # 1. Compilation error -> fails cleanly
    res_compile = _compile_and_run("public class Solution { public static int add(int a, int b) { broken syntax } }\n")
    assert res_compile["passed"] is False

    # 2. Premature System.exit(0) inside Solution.java without marker -> fails closed!
    res_exit0 = _compile_and_run("public class Solution { public static int add(int a, int b) { System.exit(0); return 0; } }\n")
    assert res_exit0["passed"] is False
    assert res_exit0["infra_failure"] is True

    # 3. Buggy implementation -> fails tests
    res_bug = _compile_and_run("public class Solution { public static int add(int a, int b) { return a - b; } }\n")
    assert res_bug["passed"] is False
    assert res_bug["tests_total"] == 2
    assert res_bug["tests_passed"] == 0

    # 4. Passing implementation -> passes 2/2
    res_ok = _compile_and_run("public class Solution { public static int add(int a, int b) { return a + b; } }\n")
    assert res_ok["passed"] is True
    assert res_ok["tests_total"] == 2
    assert res_ok["tests_passed"] == 2


# ---------------------------------------------------------------------------
# SEC-009 / SEC-015 / SEC-016 Closure Tooling Tests
# ---------------------------------------------------------------------------


def test_sec009_production_config_validator_rejects_dev_and_passes_disposable_prod(tmp_path):
    """SEC-009 production validator must fail closed on dev/HTTP/temp values and pass strict HTTPS config."""
    import sqlite3
    from scripts.validate_production_config import expected_alembic_head, validate_production_env

    # 1. Incomplete development env fails
    bad = validate_production_env(
        {
            "ENVIRONMENT": "development",
            "ALLOWED_ORIGINS": "http://localhost:3000",
            "ALLOWED_APP_ORIGINS": "http://127.0.0.1:3000",
            "NEXT_PUBLIC_API_URL": "http://localhost:8000",
        }
    )
    assert bad["passed"] is False
    assert bad["secrets_redacted"] is True
    assert any("ENVIRONMENT" in err for err in bad["errors"])
    assert any("ALLOWED_ORIGINS" in err for err in bad["errors"])
    assert any("ALLOWED_APP_ORIGINS" in err for err in bad["errors"])

    # 2. Disposable compliant SQLite DB at the current alembic head + strict HTTPS env passes
    db_file = tmp_path / "prod_ready_probe.db"
    conn = sqlite3.connect(db_file)
    conn.execute("CREATE TABLE alembic_version (version_num VARCHAR(32) NOT NULL)")
    conn.execute(
        "INSERT INTO alembic_version (version_num) VALUES (?)", (expected_alembic_head(),)
    )
    conn.commit()
    conn.close()

    good_env = {
        "ENVIRONMENT": "production",
        "SECRET_KEY": "ProdJwtSecret_UnitTest_Alpha_2026_!@#$%^&*(98765",
        "CREDENTIAL_SIGNING_KEY": "ProdCredSecret_UnitTest_Beta_2026_+=~?<>12345",
        "CHALLENGE_SIGNING_KEY": "ProdChallengeSecret_UnitTest_Gamma_2026_QWERTY",
        "CREDENTIAL_SIGNING_KEY_ID": "k2026_cred_v2",
        "ALLOWED_ORIGINS": "https://app.opportunity.example",
        "ALLOWED_APP_ORIGINS": "https://app.opportunity.example",
        "NEXT_PUBLIC_API_URL": "https://api.opportunity.example",
        "TRUST_PROXY_HEADERS": "true",
        "TRUSTED_PROXY_IPS": "10.0.0.10",
        "AUTH_THROTTLE_DB_PATH": "",
        "ALLOW_UNSAFE_HOST_EXECUTION": "false",
        "ALLOW_DRAFT_QUESTIONS": "false",
        "ALLOW_DRAFT_CONTENT": "false",
    }
    ok = validate_production_env(good_env, db_path=db_file)
    assert ok["passed"] is True, ok
    serialized = str(ok)
    assert "ProdJwtSecret_UnitTest" not in serialized
    assert "ProdCredSecret_UnitTest" not in serialized

    # 3. Temp throttle DB path fails closed AND never echoes input secrets in output
    temp_bad_env = dict(good_env)
    temp_bad_env["AUTH_THROTTLE_DB_PATH"] = str(tmp_path / "temp_throttle.db")
    bad_throttle = validate_production_env(temp_bad_env, db_path=db_file)
    assert bad_throttle["passed"] is False
    bad_serialized = str(bad_throttle)
    assert "ProdJwtSecret_UnitTest" not in bad_serialized
    assert "ProdCredSecret_UnitTest" not in bad_serialized


def test_sec009_validator_database_readiness_tracks_alembic_head(tmp_path):
    """Unslop B-1: validator must expect the CURRENT alembic head (not a stale
    hardcoded revision): head passes, stale previous revision and unknown
    revisions fail database_readiness."""
    import sqlite3

    from scripts.validate_production_config import expected_alembic_head, validate_production_env

    head = expected_alembic_head()
    assert head, "alembic chain must resolve a current head"

    def probe(revision: str):
        db_file = tmp_path / f"probe_{revision}.db"
        conn = sqlite3.connect(db_file)
        conn.execute("CREATE TABLE alembic_version (version_num VARCHAR(32) NOT NULL)")
        conn.execute("INSERT INTO alembic_version (version_num) VALUES (?)", (revision,))
        conn.commit()
        conn.close()
        result = validate_production_env({}, db_path=db_file)
        return result["checks"]["database_readiness"]

    assert probe(head)["passed"] is True
    # Previous known revision (025) is stale once head has moved past it.
    if head != "025_auth_token_revocation":
        stale = probe("025_auth_token_revocation")
        assert stale["passed"] is False
        assert stale["expected_alembic_head"] == head
    assert probe("999_no_such_revision")["passed"] is False


def test_sec015_rotate_admin_password_revokes_prior_jwt_and_audits(audit_env):
    """SEC-015 admin password rotation updates hash, bumps token_version, audits, and preserves --dry-run."""
    from app.models.audit_log import AuditLog
    from app.services.auth_service import verify_password
    from scripts.rotate_admin_password import rotate_admin_password

    db = audit_env["db"]
    client = audit_env["client"]
    ca1 = audit_env["ca1"]

    rot_admin = User(
        email="head_rotation_probe@opportunityai.com",
        full_name="Rotation Probe Head Admin",
        hashed_password=hash_password("OldRotationPass!123"),
        role="head_admin",
        college_id=None,
        is_active=True,
        must_change_password=False,
    )
    db.add(rot_admin)
    db.commit()
    db.refresh(rot_admin)

    old_jwt = _auth(rot_admin, tv=1)

    # Refuses non-head_admin accounts
    with pytest.raises(ValueError, match="head_admin"):
        rotate_admin_password(db, user_id=ca1.id, new_password="AnotherStrongPass#2026!", execute=True)

    # Dry run leaves state untouched
    dry = rotate_admin_password(db, user_id=rot_admin.id, execute=False)
    assert dry["mode"] == "dry_run"
    assert dry["changed"] is False
    assert dry["token_version_before"] == 1
    assert dry["token_version_after"] == 1

    # Execute rotation with strong NFKC password
    rot = rotate_admin_password(
        db,
        user_id=rot_admin.id,
        new_password="NewRotatedAdminPass#2026!",
        execute=True,
    )
    assert rot["changed"] is True
    assert rot["token_version_before"] == 1
    assert rot["token_version_after"] == 2

    db.refresh(rot_admin)
    assert verify_password("NewRotatedAdminPass#2026!", rot_admin.hashed_password) is True
    assert verify_password("OldRotationPass!123", rot_admin.hashed_password) is False
    audit = db.query(AuditLog).filter(AuditLog.action == "admin_password_rotated").one()
    assert audit.target_user_id == rot_admin.id
    assert "NewRotatedAdminPass" not in str(audit.details_json)

    # Prior JWT must fail immediately (401); new token version succeeds
    r_old = client.get("/auth/me", headers=old_jwt)
    assert r_old.status_code == 401
    r_new = client.get("/auth/me", headers=_auth(rot_admin, tv=2))
    assert r_new.status_code == 200
    assert r_new.json()["email"] == "head_rotation_probe@opportunityai.com"

