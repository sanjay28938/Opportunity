"""SEC-008 Reproducible Real-Container Docker Smoke Verification Script.

Run on a host with Docker installed and running (never uses ALLOW_UNSAFE_HOST_EXECUTION).
Tests real isolated container execution across Python, Node.js, and Java using temporary SQLite
state and temporary workspace storage (zero mutations to opportunity.db or live workspaces).

Usage:
    D:/Opportunity/backend/venv/Scripts/python.exe backend/scripts/verify_sec008_docker_smoke.py
"""

from __future__ import annotations

import json
import sys
import tempfile
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parents[1]
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

import app.models  # noqa: F401
from app.database import Base
from app.models.college import College
from app.models.curriculum import Concept, CurriculumDay, CurriculumWeek
from app.models.domain import Domain
from app.models.project import ProjectTemplate, StudentProject
from app.models.user import User
from app.services.auth_service import hash_password
from app.services.project_runner_service import (
    execute_milestone_tests_isolated,
    is_docker_available,
)
from app.services.project_storage_service import (
    reconcile_active_workspace_from_authoritative_manifest,
    stage_immutable_blob_atomic_noreplace,
)


def _stage(db, storage_dir: Path, pid: int, tid: int, uid: int, files: dict[str, str]) -> StudentProject:
    proj = StudentProject(
        id=pid,
        user_id=uid,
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
    for rel, text_content in files.items():
        raw = text_content.encode("utf-8")
        h = stage_immutable_blob_atomic_noreplace(storage_dir, proj.id, raw)
        manifest[rel] = {"hash": h, "size": len(raw)}
    proj.workspace_manifest = manifest
    db.commit()
    reconcile_active_workspace_from_authoritative_manifest(db, storage_dir, proj.id, 1, manifest)
    return proj


def main() -> int:
    if not is_docker_available():
        print(json.dumps({"status": "environment_unavailable", "reason": "Docker daemon not reachable"}, indent=2))
        return 2

    engine = create_engine("sqlite:///:memory:", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    Base.metadata.create_all(bind=engine)
    SessionLocal = sessionmaker(bind=engine, autocommit=False, autoflush=False)
    db = SessionLocal()

    col = College(id=1, name="Smoke College", city="Pune", college_code="SMK-1", status="active")
    dom = Domain(id=1, name="Smoke Domain", description="Smoke")
    wk = CurriculumWeek(id=1, domain_id=1, week_number=1, title="W1", goal="G", status="published")
    dy = CurriculumDay(id=1, week_id=1, day_number=1, title="D1", goal="G", status="published")
    con = Concept(id="smk_c1", day_id=1, order_index=1, title="C1", estimated_minutes=10, status="published")
    stu = User(id=1, email="smk@test.edu", hashed_password=hash_password("StrongSmoke!123"), full_name="Smoke Student", role="student", college_id=1, consent_given=True, is_active=True)
    db.add_all([col, dom, wk, dy, con, stu])
    db.flush()

    results = {}
    with tempfile.TemporaryDirectory(prefix="opp_docker_smoke_") as tmp:
        storage = Path(tmp)

        # 1. Python runtime smoke (pass, fail, os._exit(0) spoof, network blocked, read-only rootfs, timeout)
        py_tpl = ProjectTemplate(
            id=1, domain_id=1, slug="smoke-py", title="Python Smoke",
            summary="S", problem_statement="P", prerequisites=["smk_c1"],
            milestones=[{
                "index": 0, "name": "M0", "milestone_type": "feature_implementation",
                "deliverables": ["solution.py"], "concept_ids": ["smk_c1"], "runner": "python",
                "test_files": {"test_sol.py": "import unittest, solution\nclass T(unittest.TestCase):\n    def test_add(self):\n        self.assertEqual(solution.add(2, 3), 5)\n"},
            }],
            rubrics={"functional_threshold": 0.8}, defense_questions=[], starter_files={}, version=1, test_suite_version="v1.0.0", is_active=True,
        )
        # 2. Node.js runtime smoke
        js_tpl = ProjectTemplate(
            id=2, domain_id=1, slug="smoke-js", title="Node Smoke",
            summary="S", problem_statement="P", prerequisites=["smk_c1"],
            milestones=[{
                "index": 0, "name": "M0", "milestone_type": "feature_implementation",
                "deliverables": ["solution.js"], "concept_ids": ["smk_c1"], "runner": "javascript",
                "test_files": {"test_sol.js": "const assert = require('assert'); const sol = require('solution'); assert.strictEqual(sol.add(2, 3), 5);\n"},
            }],
            rubrics={"functional_threshold": 0.8}, defense_questions=[], starter_files={}, version=1, test_suite_version="v1.0.0", is_active=True,
        )
        # 3. Java runtime smoke
        java_runner_src = (
            "public class MilestoneTestRunner {\n"
            "  public static void main(String[] args) {\n"
            "    String nonce = args[0];\n"
            "    boolean ok = (Solution.add(2, 3) == 5);\n"
            "    String json = String.format(\"{\\\"passed\\\":%s,\\\"tests_total\\\":1,\\\"tests_passed\\\":%d,\\\"tests_failed\\\":%d,\\\"tests_errors\\\":0}\", ok, ok?1:0, ok?0:1);\n"
            "    System.out.println(\"__OPP_RESULT__\" + nonce + \":\" + json);\n"
            "    System.exit(ok ? 0 : 1);\n"
            "  }\n"
            "}\n"
        )
        java_tpl = ProjectTemplate(
            id=3, domain_id=1, slug="smoke-java", title="Java Smoke",
            summary="S", problem_statement="P", prerequisites=["smk_c1"],
            milestones=[{
                "index": 0, "name": "M0", "milestone_type": "feature_implementation",
                "deliverables": ["Solution.java"], "concept_ids": ["smk_c1"], "runner": "java",
                "test_files": {"MilestoneTestRunner.java": java_runner_src},
            }],
            rubrics={"functional_threshold": 0.8}, defense_questions=[], starter_files={}, version=1, test_suite_version="v1.0.0", is_active=True,
        )
        db.add_all([py_tpl, js_tpl, java_tpl])
        db.commit()

        p_py_ok = _stage(db, storage, 1, 1, stu.id, {"solution.py": "def add(a, b): return a + b\n"})
        p_py_spoof = _stage(db, storage, 2, 1, stu.id, {"solution.py": "import os\nos._exit(0)\n"})
        p_py_net = _stage(db, storage, 3, 1, stu.id, {"solution.py": "import socket\ndef add(a,b):\n    socket.create_connection(('1.1.1.1',80),1)\n    return a+b\n"})
        p_py_ro = _stage(db, storage, 4, 1, stu.id, {"solution.py": "def add(a,b):\n    open('/workspace/pwn','w').write('x')\n    return a+b\n"})
        p_py_to = _stage(db, storage, 5, 1, stu.id, {"solution.py": "import time\ndef add(a,b):\n    time.sleep(10)\n    return a+b\n"})
        p_js_ok = _stage(db, storage, 6, 2, stu.id, {"solution.js": "exports.add = (a, b) => a + b;\n"})
        p_js_exit = _stage(db, storage, 7, 2, stu.id, {"solution.js": "process.exit(0);\n"})
        p_java_ok = _stage(db, storage, 8, 3, stu.id, {"Solution.java": "public class Solution { public static int add(int a, int b) { return a + b; } }\n"})
        p_java_fail = _stage(db, storage, 9, 3, stu.id, {"Solution.java": "public class Solution { public static int add(int a, int b) { return a - b; } }\n"})

        results = {
            "python_pass": execute_milestone_tests_isolated(db, p_py_ok.id, 0, storage).passed is True,
            "python_os_exit_blocked": execute_milestone_tests_isolated(db, p_py_spoof.id, 0, storage).passed is False,
            "python_network_none": execute_milestone_tests_isolated(db, p_py_net.id, 0, storage).passed is False,
            "python_ro_fs": execute_milestone_tests_isolated(db, p_py_ro.id, 0, storage).passed is False,
            "python_timeout": execute_milestone_tests_isolated(db, p_py_to.id, 0, storage, timeout_seconds=2).test_output["status"] == "timeout",
            "node_pass": execute_milestone_tests_isolated(db, p_js_ok.id, 0, storage).passed is True,
            "node_process_exit_blocked": execute_milestone_tests_isolated(db, p_js_exit.id, 0, storage).passed is False,
            "java_pass": execute_milestone_tests_isolated(db, p_java_ok.id, 0, storage).passed is True,
            "java_fail": execute_milestone_tests_isolated(db, p_java_fail.id, 0, storage).passed is False,
        }

    db.close()
    engine.dispose()
    all_ok = all(results.values())
    print(json.dumps({"all_passed": all_ok, "checks": results}, indent=2))
    return 0 if all_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
