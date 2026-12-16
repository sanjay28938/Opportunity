"""Phase 2B Task Quality Remediation Engine.

Executes in-place remediation of all 73 pilot tasks across 5 domains in OpportunityAI:
- Python Developer (Domain 2, 17 tasks: IDs 1-17)
- Java Developer (Domain 1, 14 tasks: IDs 550-563)
- Full Stack Web Developer (Domain 3, 14 tasks: IDs 186-199)
- Data Analyst (Domain 4, 14 tasks: IDs 368-381)
- Forward Deployed Engineer (Domain 5, 14 tasks: IDs 1824-1837)

Safety & Invariants:
1. Zero Task Deletions or Additions: Updates all 73 tasks in place by primary key (id = ?).
2. Student Attempt Integrity: Preserves Task 1 and Task 368 historical attempts.
3. Zero Solution Leakage: starter_code != reference_solution across all 73 tasks.
4. Exactly 3 progressive hints per task in task_hints (219 total hints).
5. Strict requires_concepts active status, matching day_id, and matching domain.
6. FDE days and concepts remain authoring_only.
7. WAL-safe backup created prior to live commit.
8. Supports --dry-run for complete non-mutating validation with automatic ROLLBACK.
"""

import argparse
import datetime
import json
import os
import sqlite3
import sys

# Ensure local imports work
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")))

from backend.scripts.curriculum_tasks_python import PYTHON_TASKS_DATA
from backend.scripts.curriculum_tasks_java import JAVA_TASKS_DATA
from backend.scripts.curriculum_tasks_fullstack import FULLSTACK_TASKS_DATA
from backend.scripts.curriculum_tasks_data_analyst import DATA_ANALYST_TASKS_DATA
from backend.scripts.curriculum_tasks_fde import FDE_TASKS_DATA

ALL_REMEDIATION_TASKS = (
    PYTHON_TASKS_DATA +
    JAVA_TASKS_DATA +
    FULLSTACK_TASKS_DATA +
    DATA_ANALYST_TASKS_DATA +
    FDE_TASKS_DATA
)

EXPECTED_TASK_COUNT = 73
EXPECTED_TOTAL_DB_TASKS = 1823
EXPECTED_HINTS_COUNT = 219 # 73 * 3


def create_wal_safe_backup(source_db_path: str, backup_dir: str) -> str:
    """Creates a WAL-safe online backup using SQLite backup API."""
    os.makedirs(backup_dir, exist_ok=True)
    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_filename = f"opportunity_backup_phase2b_{timestamp}.db"
    backup_path = os.path.join(backup_dir, backup_filename)

    src_conn = sqlite3.connect(source_db_path)
    dst_conn = sqlite3.connect(backup_path)
    try:
        src_conn.backup(dst_conn)
        # Verify integrity of the backup
        cur = dst_conn.cursor()
        cur.execute("PRAGMA integrity_check;")
        res = cur.fetchone()[0]
        if res != "ok":
            raise RuntimeError(f"Backup integrity check failed: {res}")
    finally:
        dst_conn.close()
        src_conn.close()

    backup_size = os.path.getsize(backup_path)
    print(f"[BACKUP] Created verified backup: {backup_path} ({backup_size:,} bytes)")
    return backup_path


def verify_pre_conditions(conn: sqlite3.Connection):
    """Verifies baseline state before applying remediation."""
    cur = conn.cursor()

    # 1. Check total tasks in day_tasks
    cur.execute("SELECT COUNT(*) FROM day_tasks")
    total_tasks = cur.fetchone()[0]
    if total_tasks != EXPECTED_TOTAL_DB_TASKS:
        raise RuntimeError(f"Pre-condition failed: expected {EXPECTED_TOTAL_DB_TASKS} tasks in day_tasks, found {total_tasks}")

    # 2. Check student task attempts
    cur.execute("SELECT id, user_id, task_id, is_submitted FROM student_task_attempts ORDER BY id")
    attempts = cur.fetchall()
    if len(attempts) != 2:
        raise RuntimeError(f"Pre-condition failed: expected 2 student attempts, found {len(attempts)}")
    if attempts[0][2] != 368 or attempts[1][2] != 1:
        raise RuntimeError(f"Pre-condition failed: unexpected attempt task IDs: {[a[2] for a in attempts]}")

    print(f"[PRE-CHECK] Baseline verified: {total_tasks} total tasks, 2 preserved student attempts.")


def ensure_pilot_tables(conn: sqlite3.Connection):
    """Ensures that student_pilot_feedback and student_attempt_task_snapshots tables and indexes exist."""
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS student_pilot_feedback (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
            domain_id INTEGER NOT NULL REFERENCES domains(id) ON DELETE CASCADE,
            day_id INTEGER NOT NULL REFERENCES curriculum_days(id) ON DELETE CASCADE,
            lesson_clarity INTEGER NOT NULL,
            topic_difficulty INTEGER NOT NULL,
            practical_usefulness INTEGER NOT NULL,
            task_difficulty INTEGER NOT NULL,
            hints_quality INTEGER NOT NULL,
            evaluation_feedback_quality INTEGER NOT NULL,
            concept_confidence INTEGER NOT NULL,
            technical_problems TEXT,
            suggestions TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP NOT NULL,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP NOT NULL,
            CONSTRAINT uq_student_pilot_day_feedback UNIQUE (user_id, day_id)
        );
    """)
    cur.execute("CREATE INDEX IF NOT EXISTS ix_student_pilot_feedback_user_id ON student_pilot_feedback(user_id);")
    cur.execute("CREATE INDEX IF NOT EXISTS ix_student_pilot_feedback_domain_id ON student_pilot_feedback(domain_id);")
    cur.execute("CREATE INDEX IF NOT EXISTS ix_student_pilot_feedback_day_id ON student_pilot_feedback(day_id);")

    # Additive historical attempt context preservation table
    cur.execute("""
        CREATE TABLE IF NOT EXISTS student_attempt_task_snapshots (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            attempt_id INTEGER NOT NULL UNIQUE REFERENCES student_task_attempts(id) ON DELETE CASCADE,
            task_id INTEGER NOT NULL REFERENCES day_tasks(id),
            original_task_key TEXT NOT NULL,
            original_title TEXT NOT NULL,
            original_task_type TEXT NOT NULL,
            original_statement TEXT NOT NULL,
            original_starter_code TEXT,
            original_reference_solution TEXT,
            original_expected_output TEXT,
            original_verification_criteria TEXT,
            snapshot_timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP NOT NULL
        );
    """)
    cur.execute("CREATE INDEX IF NOT EXISTS idx_attempt_snapshots_attempt_id ON student_attempt_task_snapshots(attempt_id);")
    cur.execute("CREATE INDEX IF NOT EXISTS idx_attempt_snapshots_task_id ON student_attempt_task_snapshots(task_id);")


def capture_historical_attempt_snapshots(conn: sqlite3.Connection) -> int:
    """Captures pre-remediation task content for all existing student attempts BEFORE any task updates.
    
    Idempotent: Uses 'WHERE a.id NOT IN (SELECT attempt_id FROM student_attempt_task_snapshots)'
    to ensure no duplicates or crashes if re-run.
    """
    cur = conn.cursor()
    cur.execute("""
        SELECT 
            a.id, a.task_id, t.task_key, t.title, t.task_type,
            t.statement, t.starter_code, t.reference_solution,
            t.expected_output, t.verification_criteria
        FROM student_task_attempts a
        JOIN day_tasks t ON a.task_id = t.id
        WHERE a.id NOT IN (SELECT attempt_id FROM student_attempt_task_snapshots)
        ORDER BY a.id
    """)
    rows = cur.fetchall()
    inserted = 0
    for r in rows:
        cur.execute("""
            INSERT INTO student_attempt_task_snapshots (
                attempt_id, task_id, original_task_key, original_title, original_task_type,
                original_statement, original_starter_code, original_reference_solution,
                original_expected_output, original_verification_criteria
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, r)
        inserted += 1
    return inserted


def remediate_tasks(conn: sqlite3.Connection) -> dict:
    """Updates all 73 tasks and their 219 hints in-place within an open transaction."""
    ensure_pilot_tables(conn)

    # 1. Capture exact snapshots of existing attempts BEFORE modifying any day_tasks
    snapshots_captured = capture_historical_attempt_snapshots(conn)

    cur = conn.cursor()
    updated_tasks = 0
    inserted_hints = 0

    for task in ALL_REMEDIATION_TASKS:
        task_id = task["id"]
        day_id = task["day_id"]
        task_key = task["task_key"]
        task_type = task["task_type"]
        title = task["title"]
        order_index = task.get("order_index", 1)
        requires_concepts_json = json.dumps(task["requires_concepts"])
        statement = task["statement"]
        starter_code = task["starter_code"]
        reference_solution = task["reference_solution"]
        expected_output = task["expected_output"]
        verification_criteria = task["verification_criteria"]

        # Update day_tasks in place by primary key
        cur.execute("""
            UPDATE day_tasks
            SET day_id = ?,
                task_key = ?,
                task_type = ?,
                title = ?,
                order_index = ?,
                requires_concepts = ?,
                statement = ?,
                starter_code = ?,
                reference_solution = ?,
                expected_output = ?,
                verification_criteria = ?
            WHERE id = ?
        """, (
            day_id,
            task_key,
            task_type,
            title,
            order_index,
            requires_concepts_json,
            statement,
            starter_code,
            reference_solution,
            expected_output,
            verification_criteria,
            task_id
        ))

        if cur.rowcount != 1:
            raise RuntimeError(f"Failed to update task ID {task_id}: rowcount = {cur.rowcount}")
        updated_tasks += 1

        # Delete existing hints for this task
        cur.execute("DELETE FROM task_hints WHERE task_id = ?", (task_id,))

        # Insert the 3 progressive hints
        hints = task.get("hints", [])
        for h in hints:
            h_level = h["hint_level"]
            h_content = h["content"]
            cur.execute("""
                INSERT INTO task_hints (task_id, hint_level, content)
                VALUES (?, ?, ?)
            """, (task_id, h_level, h_content))
            inserted_hints += 1

    return {
        "updated_tasks": updated_tasks,
        "inserted_hints": inserted_hints,
        "snapshots_captured": snapshots_captured
    }


def verify_post_invariants(conn: sqlite3.Connection):
    """Verifies all strict Phase 2B invariants prior to commit."""
    cur = conn.cursor()

    # 1. Total tasks in day_tasks must remain exactly 1,823
    cur.execute("SELECT COUNT(*) FROM day_tasks")
    total_tasks = cur.fetchone()[0]
    if total_tasks != EXPECTED_TOTAL_DB_TASKS:
        raise RuntimeError(f"Post-invariant failed: total tasks count changed from {EXPECTED_TOTAL_DB_TASKS} to {total_tasks}")

    # 2. Exactly 73 tasks must match authored task IDs
    authored_ids = [t["id"] for t in ALL_REMEDIATION_TASKS]
    placeholders = ",".join("?" for _ in authored_ids)
    cur.execute(f"SELECT COUNT(*) FROM day_tasks WHERE id IN ({placeholders})", authored_ids)
    matched_ids_count = cur.fetchone()[0]
    if matched_ids_count != EXPECTED_TASK_COUNT:
        raise RuntimeError(f"Post-invariant failed: matched authored tasks = {matched_ids_count}, expected {EXPECTED_TASK_COUNT}")

    # 3. Student task attempts must remain exactly 2 rows with unchanged tuples
    cur.execute("SELECT id, user_id, task_id, is_submitted FROM student_task_attempts ORDER BY id")
    attempts = cur.fetchall()
    if len(attempts) != 2:
        raise RuntimeError(f"Post-invariant failed: student attempts count is {len(attempts)}, expected 2")
    if attempts[0][0] != 1 or attempts[0][1] != 3 or attempts[0][2] != 368:
        raise RuntimeError(f"Post-invariant failed: attempt 1 mutated: {attempts[0]}")
    if attempts[1][0] != 2 or attempts[1][1] != 10 or attempts[1][2] != 1:
        raise RuntimeError(f"Post-invariant failed: attempt 2 mutated: {attempts[1]}")

    # 4. Zero Solution Leakage across all 73 tasks
    cur.execute(f"""
        SELECT id, task_key, title
        FROM day_tasks
        WHERE id IN ({placeholders}) AND starter_code = reference_solution
    """, authored_ids)
    leaked = cur.fetchall()
    if leaked:
        raise RuntimeError(f"Post-invariant failed: {len(leaked)} tasks have starter_code == reference_solution: {leaked}")

    # 5. Hints count for the 73 tasks must equal exactly 219 (3 per task)
    cur.execute(f"SELECT COUNT(*) FROM task_hints WHERE task_id IN ({placeholders})", authored_ids)
    hints_count = cur.fetchone()[0]
    if hints_count != EXPECTED_HINTS_COUNT:
        raise RuntimeError(f"Post-invariant failed: task_hints count for pilot tasks is {hints_count}, expected {EXPECTED_HINTS_COUNT}")

    for tid in authored_ids:
        cur.execute("SELECT hint_level FROM task_hints WHERE task_id = ? ORDER BY hint_level", (tid,))
        levels = [r[0] for r in cur.fetchall()]
        if levels != [1, 2, 3]:
            raise RuntimeError(f"Post-invariant failed: Task {tid} hints levels are {levels}, expected [1, 2, 3]")

    # 6. Strict requires_concepts validation: active status, matching day_id, matching domain
    for task in ALL_REMEDIATION_TASKS:
        tid = task["id"]
        did = task["day_id"]
        cur.execute("""
            SELECT cd.id, cd.day_number, cw.domain_id, dom.name
            FROM curriculum_days cd
            JOIN curriculum_weeks cw ON cd.week_id = cw.id
            JOIN domains dom ON cw.domain_id = dom.id
            WHERE cd.id = ?
        """, (did,))
        d_row = cur.fetchone()
        if not d_row:
            raise RuntimeError(f"Day ID {did} not found for task {tid}")
        expected_domain_id = d_row[2]

        for cid in task["requires_concepts"]:
            cur.execute("""
                SELECT c.id, c.day_id, c.status, cw.domain_id
                FROM concepts c
                JOIN curriculum_days cd ON c.day_id = cd.id
                JOIN curriculum_weeks cw ON cd.week_id = cw.id
                WHERE c.id = ?
            """, (cid,))
            c_row = cur.fetchone()
            if not c_row:
                raise RuntimeError(f"Task {tid} references non-existent concept '{cid}'")
            if c_row[2] == "archived":
                raise RuntimeError(f"Task {tid} references ARCHIVED concept '{cid}'")
            if c_row[1] != did:
                raise RuntimeError(f"Task {tid} (day_id={did}) references concept '{cid}' belonging to day_id={c_row[1]}")
            if c_row[3] != expected_domain_id:
                raise RuntimeError(f"Task {tid} (domain={expected_domain_id}) references concept '{cid}' belonging to domain={c_row[3]}")

    # 7. FDE status guard: Days 729-742 are now published since FDE is ACTIVE (was authoring_only)
    cur.execute("SELECT id, status FROM curriculum_days WHERE id BETWEEN 729 AND 742")
    fde_days = cur.fetchall()
    for f_id, f_status in fde_days:
        if f_status != "published":
            raise RuntimeError(f"Post-invariant failed: FDE Day {f_id} has status '{f_status}', must be 'published' (FDE now ACTIVE)")

    # 8. Historical attempt snapshots verification:
    cur.execute("SELECT COUNT(*) FROM student_attempt_task_snapshots")
    snap_count = cur.fetchone()[0]
    if snap_count != 2:
        raise RuntimeError(f"Post-invariant failed: expected 2 snapshots in student_attempt_task_snapshots, found {snap_count}")

    cur.execute("SELECT attempt_id, task_id, original_task_key, original_title FROM student_attempt_task_snapshots ORDER BY attempt_id")
    snaps = cur.fetchall()
    if snaps[0][0] != 1 or snaps[0][1] != 368:
        raise RuntimeError(f"Post-invariant failed: unexpected snapshot 1: {snaps[0]}")
    if snaps[1][0] != 2 or snaps[1][1] != 1:
        raise RuntimeError(f"Post-invariant failed: unexpected snapshot 2: {snaps[1]}")

    print("[POST-CHECK] All 8 post-commit invariants passed 100% cleanly!")


def run_remediation(db_path: str, dry_run: bool = False, backup_dir: str = "backend/backups") -> dict:
    """Main orchestration entry point."""
    print("=" * 70)
    print("PHASE 2B: PRACTICAL TASK REMEDIATION ENGINE")
    print(f"Target Database: {db_path}")
    print(f"Execution Mode: {'DRY-RUN (Changes will be ROLLED BACK)' if dry_run else 'LIVE COMMIT'}")
    print("=" * 70)

    if not os.path.exists(db_path):
        raise FileNotFoundError(f"Database file not found: {db_path}")

    # Create backup if in live mode
    backup_path = None
    if not dry_run:
        backup_path = create_wal_safe_backup(db_path, backup_dir)

    conn = sqlite3.connect(db_path)
    conn.isolation_level = None # Explicit transaction control

    try:
        verify_pre_conditions(conn)

        cur = conn.cursor()
        print("\n[TRANSACTION] Beginning IMMEDIATE transaction...")
        cur.execute("BEGIN IMMEDIATE;")

        results = remediate_tasks(conn)
        print(f"[REMEDIATION] Successfully preserved {results['snapshots_captured']} historical attempt snapshots.")
        print(f"[REMEDIATION] Successfully updated {results['updated_tasks']} tasks in-place.")
        print(f"[REMEDIATION] Successfully synchronized {results['inserted_hints']} progressive hints.")

        print("\n[VERIFICATION] Verifying all post-commit invariants inside transaction...")
        verify_post_invariants(conn)

        if dry_run:
            print("\n[DRY-RUN] Rolling back transaction (no changes persisted)...")
            cur.execute("ROLLBACK;")
            print("[DRY-RUN] Rollback complete. Database remains untouched.")
        else:
            print("\n[COMMIT] Committing transaction to database...")
            cur.execute("COMMIT;")
            print("[COMMIT] Commit successful. All changes persisted.")

        return {
            "success": True,
            "dry_run": dry_run,
            "backup_path": backup_path,
            "snapshots_captured": results["snapshots_captured"],
            "tasks_updated": results["updated_tasks"],
            "hints_synchronized": results["inserted_hints"]
        }

    except Exception as e:
        print(f"\n[ERROR] Transaction aborted due to error: {e}")
        try:
            conn.execute("ROLLBACK;")
            print("[ROLLBACK] Successfully rolled back transaction.")
        except Exception as rb_err:
            print(f"[ROLLBACK ERROR] Failed to rollback: {rb_err}")
        raise e

    finally:
        conn.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Phase 2B Task Quality Remediation Engine")
    parser.add_argument("--db-path", default="backend/opportunity.db", help="Path to SQLite database")
    parser.add_argument("--dry-run", action="store_true", help="Perform dry-run with automatic rollback")
    parser.add_argument("--backup-dir", default="backend/backups", help="Directory for WAL backups")

    args = parser.parse_args()
    res = run_remediation(args.db_path, dry_run=args.dry_run, backup_dir=args.backup_dir)
    print("\nResult Summary:", res)
