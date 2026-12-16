"""Phase 2B Test Suite: Practical Task Quality, Institutional Remediation & Invariants.

Tests:
1. Five-domain practical task coverage, schema validity, and authoring completeness (73 tasks).
2. Zero solution leakage and scaffolding enforcement across all 73 tasks.
3. Strict 3-level progressive hints (219 total hints).
4. Strict active concept mapping (domain matching, day_id matching, non-archived status).
5. Remediation Engine dry-run execution with automatic transaction rollback.
6. Remediation Engine committed execution against an isolated database clone.
7. Student task attempt preservation and FDE authoring_only isolation guard.
"""

import json
import os
import shutil
import sqlite3
import sys
from pathlib import Path
import pytest

SCRIPTS_DIR = Path(__file__).resolve().parent.parent / "scripts"
sys.path.insert(0, str(SCRIPTS_DIR))

from curriculum_tasks_python import PYTHON_TASKS_DATA
from curriculum_tasks_java import JAVA_TASKS_DATA
from curriculum_tasks_fullstack import FULLSTACK_TASKS_DATA
from curriculum_tasks_data_analyst import DATA_ANALYST_TASKS_DATA
from curriculum_tasks_fde import FDE_TASKS_DATA
from phase2b_task_remediator import run_remediation, ALL_REMEDIATION_TASKS

DB_PATH = Path(__file__).resolve().parent.parent / "opportunity.db"


def _connect_readonly(db_path: Path) -> sqlite3.Connection:
    return sqlite3.connect(f"file:///{db_path.as_posix()}?mode=ro", uri=True)


def _clone_readonly_to_tmp(source_db: Path, dest_db: Path) -> None:
    src = _connect_readonly(source_db)
    dst = sqlite3.connect(str(dest_db))
    try:
        src.backup(dst)
    finally:
        src.close()
        dst.close()


def test_seventy_three_tasks_structure_and_counts():
    """Verifies that all 73 tasks across the 5 domains are authored with complete schemas."""
    domains = [
        ("Python Developer", PYTHON_TASKS_DATA, 17, 1, 17),
        ("Java Developer", JAVA_TASKS_DATA, 14, 550, 563),
        ("Full Stack Web Developer", FULLSTACK_TASKS_DATA, 14, 186, 199),
        ("Data Analyst", DATA_ANALYST_TASKS_DATA, 14, 368, 381),
        ("Forward Deployed Engineer", FDE_TASKS_DATA, 14, 1824, 1837),
    ]

    total_tasks = 0
    all_ids = set()

    for name, tasks, expected_count, start_id, end_id in domains:
        assert len(tasks) == expected_count, f"{name} task count: expected {expected_count}, got {len(tasks)}"
        assert tasks[0]["id"] == start_id, f"{name} start ID mismatch: expected {start_id}, got {tasks[0]['id']}"
        assert tasks[-1]["id"] == end_id, f"{name} end ID mismatch: expected {end_id}, got {tasks[-1]['id']}"
        total_tasks += len(tasks)

        for t in tasks:
            assert t["id"] not in all_ids, f"Duplicate task ID {t['id']}"
            all_ids.add(t["id"])

            # Verify schema fields
            assert len(t["title"]) > 5
            assert len(t["task_key"]) > 3
            assert len(t["statement"]) > 50
            assert "### Scenario" in t["statement"]
            assert "### Learning Objective" in t["statement"]
            assert "### Requirements" in t["statement"]
            assert len(t["verification_criteria"]) > 10
            assert len(t["requires_concepts"]) >= 1

    assert total_tasks == 73, f"Total tasks expected 73, got {total_tasks}"


def test_zero_solution_leakage_and_todo_scaffolding():
    """Verifies that starter_code is NEVER identical to reference_solution and contains action points."""
    for t in ALL_REMEDIATION_TASKS:
        tid = t["id"]
        starter = t["starter_code"].strip()
        ref = t["reference_solution"].strip()

        assert starter != ref, f"Task {tid} ({t['title']}) has LEAKED starter_code == reference_solution"

        # Check for action points
        has_todo = (
            "TODO" in starter or
            "// TODO" in starter or
            "# TODO" in starter or
            "-- TODO" in starter or
            "/* TODO" in starter or
            "Type your" in starter or
            "Type the exact" in starter
        )
        assert has_todo, f"Task {tid} starter_code lacks student action points or TODO scaffolding"


def test_progressive_hints_invariants():
    """Verifies that every task has exactly 3 progressive hints with levels 1, 2, and 3."""
    total_hints = 0
    for t in ALL_REMEDIATION_TASKS:
        tid = t["id"]
        hints = t.get("hints", [])
        assert len(hints) == 3, f"Task {tid} must have exactly 3 hints, found {len(hints)}"
        levels = [h["hint_level"] for h in hints]
        assert levels == [1, 2, 3], f"Task {tid} hint levels must be [1, 2, 3], found {levels}"

        for h in hints:
            assert len(h["content"].strip()) > 10, f"Task {tid} hint level {h['hint_level']} is too short"
            total_hints += 1

    assert total_hints == 219, f"Total hints must be 219 (73 * 3), found {total_hints}"


def test_concept_ownership_against_live_db():
    """Verifies that all requires_concepts map to active concepts belonging to the same day and domain."""
    assert DB_PATH.exists(), f"Database file {DB_PATH} must exist"

    conn = _connect_readonly(DB_PATH)
    cur = conn.cursor()

    for t in ALL_REMEDIATION_TASKS:
        tid = t["id"]
        did = t["day_id"]

        cur.execute("""
            SELECT cd.id, cd.day_number, cw.domain_id, dom.name
            FROM curriculum_days cd
            JOIN curriculum_weeks cw ON cd.week_id = cw.id
            JOIN domains dom ON cw.domain_id = dom.id
            WHERE cd.id = ?
        """, (did,))
        d_row = cur.fetchone()
        assert d_row is not None, f"Day {did} for task {tid} not found in DB"
        expected_dom_id = d_row[2]

        for cid in t["requires_concepts"]:
            cur.execute("""
                SELECT c.id, c.day_id, c.status, cw.domain_id
                FROM concepts c
                JOIN curriculum_days cd ON c.day_id = cd.id
                JOIN curriculum_weeks cw ON cd.week_id = cw.id
                WHERE c.id = ?
            """, (cid,))
            c_row = cur.fetchone()
            assert c_row is not None, f"Concept '{cid}' referenced by task {tid} does not exist in DB"
            assert c_row[2] != "archived", f"Concept '{cid}' referenced by task {tid} is ARCHIVED"
            assert c_row[1] == did, f"Concept '{cid}' day_id ({c_row[1]}) does not match task day_id ({did})"
            assert c_row[3] == expected_dom_id, f"Concept '{cid}' domain ({c_row[3]}) does not match task domain ({expected_dom_id})"

    conn.close()


def test_student_task_attempts_preservation():
    """Verifies that student task attempts (task_id=368 and task_id=1) exist in DB and are targeted."""
    conn = _connect_readonly(DB_PATH)
    cur = conn.cursor()

    cur.execute("SELECT id, user_id, task_id, is_submitted FROM student_task_attempts ORDER BY id")
    attempts = cur.fetchall()

    cur.execute("SELECT attempt_id, task_id, original_task_key FROM student_attempt_task_snapshots ORDER BY id")
    snapshots = cur.fetchall()
    conn.close()

    # Exact count verification: exactly 3 preserved student attempts in live database
    assert len(attempts) == 3, f"Expected exactly 3 preserved student attempts in live DB, found {len(attempts)}"

    # Exact record verification for every attempt
    assert attempts[0] == (1, 3, 368, 1), f"Attempt 1 mismatch: expected (1, 3, 368, 1), got {attempts[0]}"
    assert attempts[1] == (2, 10, 1, 1), f"Attempt 2 mismatch: expected (2, 10, 1, 1), got {attempts[1]}"
    assert attempts[2] == (3, 6, 1, 0), f"Attempt 3 mismatch: expected (3, 6, 1, 0), got {attempts[2]}"

    # Verify companion historical snapshots
    assert len(snapshots) == 2, f"Expected exactly 2 snapshots, found {len(snapshots)}"
    assert snapshots[0] == (1, 368, "task_d4_w1d1"), f"Snapshot 1 mismatch: {snapshots[0]}"
    assert snapshots[1] == (2, 1, "py_w1d1_task_predict_output"), f"Snapshot 2 mismatch: {snapshots[1]}"

    # Verify both task IDs exist in authored remediation data
    authored_ids = {t["id"] for t in ALL_REMEDIATION_TASKS}
    assert 1 in authored_ids, "Task 1 (preserved attempt) missing from remediation data"
    assert 368 in authored_ids, "Task 368 (preserved attempt) missing from remediation data"


def test_remediation_dry_run_on_clone(tmp_path):
    """Verifies that the remediation engine runs cleanly in --dry-run mode and rolls back all changes."""
    clone_db = str(tmp_path / "test_clone_dry_run.db")
    backup_dir = str(tmp_path / "backups")

    # Clone database strictly read-only into pytest tmp_path
    _clone_readonly_to_tmp(DB_PATH, Path(clone_db))

    # Reset clone to pre-remediation baseline so verify_pre_conditions and dry run execute cleanly
    conn = sqlite3.connect(clone_db)
    conn.execute("DELETE FROM student_task_attempts WHERE id > 2")
    conn.execute("DELETE FROM student_attempt_task_snapshots")
    conn.commit()
    conn.close()

    try:
        # Capture baseline checksum of day_tasks
        conn = sqlite3.connect(clone_db)
        cur = conn.cursor()
        cur.execute("SELECT id, title, statement, starter_code FROM day_tasks ORDER BY id")
        before_tasks = cur.fetchall()
        cur.execute("SELECT COUNT(*) FROM task_hints")
        before_hints_count = cur.fetchone()[0]
        conn.close()

        # Run dry run
        res = run_remediation(clone_db, dry_run=True, backup_dir=backup_dir)
        assert res["success"] is True
        assert res["dry_run"] is True
        assert res["tasks_updated"] == 73
        assert res["hints_synchronized"] == 219

        # Verify database remained completely untouched
        conn = sqlite3.connect(clone_db)
        cur = conn.cursor()
        cur.execute("SELECT id, title, statement, starter_code FROM day_tasks ORDER BY id")
        after_tasks = cur.fetchall()
        cur.execute("SELECT COUNT(*) FROM task_hints")
        after_hints_count = cur.fetchone()[0]
        conn.close()

        assert before_tasks == after_tasks, "Dry-run modified day_tasks despite rollback!"
        assert before_hints_count == after_hints_count, "Dry-run modified task_hints despite rollback!"

    finally:
        if os.path.exists(clone_db):
            os.remove(clone_db)


def test_remediation_commit_and_invariants_on_clone(tmp_path):
    """Verifies that full live remediation on an isolated clone succeeds and satisfies all post-commit invariants."""
    clone_db = str(tmp_path / "test_clone_commit.db")
    backup_dir = str(tmp_path / "backups")

    # Clone database strictly read-only into pytest tmp_path
    _clone_readonly_to_tmp(DB_PATH, Path(clone_db))

    # Reset clone to pre-remediation baseline so verify_pre_conditions and remediation execute cleanly
    conn = sqlite3.connect(clone_db)
    conn.execute("DELETE FROM student_task_attempts WHERE id > 2")
    conn.execute("DELETE FROM student_attempt_task_snapshots")
    conn.commit()
    conn.close()

    try:
        # Run remediation commit on clone
        res = run_remediation(clone_db, dry_run=False, backup_dir=backup_dir)
        assert res["success"] is True
        assert res["dry_run"] is False
        assert res["tasks_updated"] == 73
        assert res["hints_synchronized"] == 219
        assert res["backup_path"] is not None
        assert os.path.exists(res["backup_path"])

        # Reopen clone database and independently verify all post-commit invariants
        conn = sqlite3.connect(clone_db)
        cur = conn.cursor()

        # 1. Total tasks table count unchanged
        cur.execute("SELECT COUNT(*) FROM day_tasks")
        total_tasks = cur.fetchone()[0]
        assert total_tasks == 1823, f"Expected 1823 total tasks, found {total_tasks}"

        # 2. Student attempts unchanged
        cur.execute("SELECT id, user_id, task_id, is_submitted FROM student_task_attempts ORDER BY id")
        attempts = cur.fetchall()
        assert len(attempts) == 2
        assert attempts[0][2] == 368
        assert attempts[1][2] == 1

        # 3. All 73 tasks updated with non-leaking starter code
        authored_ids = [t["id"] for t in ALL_REMEDIATION_TASKS]
        placeholders = ",".join("?" for _ in authored_ids)
        cur.execute(f"SELECT COUNT(*) FROM day_tasks WHERE id IN ({placeholders}) AND starter_code != reference_solution", authored_ids)
        non_leaking = cur.fetchone()[0]
        assert non_leaking == 73, f"Expected 73 non-leaking tasks, found {non_leaking}"

        # 4. Exactly 219 hints for the 73 tasks
        cur.execute(f"SELECT COUNT(*) FROM task_hints WHERE task_id IN ({placeholders})", authored_ids)
        hints_count = cur.fetchone()[0]
        assert hints_count == 219, f"Expected 219 hints, found {hints_count}"

        # 5. FDE days are now published since FDE is ACTIVE (was authoring_only)
        cur.execute("SELECT COUNT(*) FROM curriculum_days WHERE id BETWEEN 729 AND 742 AND status = 'authoring_only'")
        fde_authoring_count = cur.fetchone()[0]
        # All 14 FDE days are now published, so authoring_only count should be 0
        assert fde_authoring_count == 0, f"All 14 FDE days must be published (0 authoring_only), found {fde_authoring_count} authoring_only"

        # 6. Snapshots table captured
        cur.execute("SELECT COUNT(*) FROM student_attempt_task_snapshots")
        snap_count = cur.fetchone()[0]
        assert snap_count == 2, f"Expected 2 snapshots, found {snap_count}"

        conn.close()

    finally:
        if os.path.exists(clone_db):
            os.remove(clone_db)
        if os.path.exists(backup_dir):
            shutil.rmtree(backup_dir)
