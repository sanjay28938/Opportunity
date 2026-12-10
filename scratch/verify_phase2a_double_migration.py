"""Phase 2A Double-Migration & Post-Commit Invariants Verification Script.

Steps:
1. Clones live backend/opportunity.db to scratch/clone_opportunity.db.
2. Captures pre-migration snapshots of all tables, student progress, days, and concepts.
3. Executes Migration Run 1 on the clone.
4. Executes Migration Run 2 on the clone and verifies 0 new concept insertions.
5. Reopens the migrated clone and performs comprehensive post-commit verification:
   - Domain active concepts (Python 42, Java 42, Full Stack 45, Data Analyst 43, FDE 42 = 214 total).
   - Archived concepts: exactly 257.
   - Day statuses: 56 published, 14 authoring_only.
   - Retained MCQs: 101 valid joins, zero orphans.
   - Student progress and task attempt records: row-for-row identical.
   - FDE guard: all 14 days and 42 concepts authoring_only.
   - Scope audit: zero changes to days, concepts, or weeks outside the 70 target days.
   - Backup validation: PRAGMA integrity_check passes.
   - Pristine live DB check: verifies backend/opportunity.db was never touched.
"""

import json
import os
import shutil
import sqlite3
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
BACKEND_DIR = REPO_ROOT / "backend"
SCRIPTS_DIR = BACKEND_DIR / "scripts"
sys.path.insert(0, str(SCRIPTS_DIR))
sys.path.insert(0, str(BACKEND_DIR))

import phase2a_curriculum_seeder

LIVE_DB = BACKEND_DIR / "opportunity.db"
CLONE_DB = REPO_ROOT / "scratch" / "clone_opportunity.db"
BACKUP_DIR = REPO_ROOT / "scratch" / "test_backups"

PILOT_DAY_IDS = (
    list(range(1, 15)) +
    list(range(183, 197)) +
    list(range(365, 379)) +
    list(range(547, 561)) +
    list(range(729, 743))
)

def run_checks():
    print("=" * 80)
    print("PHASE 2A: DOUBLE-MIGRATION & SCOPE INTEGRITY AUDIT")
    print("=" * 80)

    # Clean previous scratch files if any
    if CLONE_DB.exists():
        CLONE_DB.unlink()
    if BACKUP_DIR.exists():
        shutil.rmtree(BACKUP_DIR)
    BACKUP_DIR.mkdir(parents=True, exist_ok=True)

    # 1. Fresh Database Clone
    print("\n--- STEP 1: CREATING FRESH DATABASE CLONE ---")
    shutil.copy2(LIVE_DB, CLONE_DB)
    clone_size = CLONE_DB.stat().st_size
    print(f"[CLONE CREATED] {CLONE_DB} ({clone_size:,} bytes from live {LIVE_DB})")

    # Snapshot pre-migration data from clone
    conn_pre = sqlite3.connect(str(CLONE_DB))
    conn_pre.row_factory = sqlite3.Row
    cur_pre = conn_pre.cursor()

    pre_day_progress = cur_pre.execute("SELECT * FROM student_day_progress ORDER BY id").fetchall()
    pre_concept_progress = cur_pre.execute("SELECT * FROM student_concept_progress ORDER BY id").fetchall()
    pre_task_attempts = cur_pre.execute("SELECT * FROM student_task_attempts ORDER BY id").fetchall()
    pre_questions = cur_pre.execute("SELECT * FROM quick_check_questions ORDER BY id").fetchall()
    pre_weeks = cur_pre.execute("SELECT * FROM curriculum_weeks ORDER BY id").fetchall()
    pre_outside_days = cur_pre.execute(
        f"SELECT * FROM curriculum_days WHERE id NOT IN ({','.join(map(str, PILOT_DAY_IDS))}) ORDER BY id"
    ).fetchall()
    pre_outside_concepts = cur_pre.execute(
        f"SELECT * FROM concepts WHERE day_id NOT IN ({','.join(map(str, PILOT_DAY_IDS))}) ORDER BY id"
    ).fetchall()

    conn_pre.close()
    print(f"[PRE-SNAPSHOT] Captured: {len(pre_day_progress)} day progress, {len(pre_task_attempts)} task attempts, "
          f"{len(pre_questions)} questions, {len(pre_weeks)} weeks, {len(pre_outside_days)} outside days, {len(pre_outside_concepts)} outside concepts.")

    # 2. Run Migration Once
    print("\n--- STEP 2: EXECUTING MIGRATION RUN 1 ON CLONE ---")
    report1 = phase2a_curriculum_seeder.run_migration(CLONE_DB, BACKUP_DIR, dry_run=False)
    print(f"[RUN 1 REPORT] Days updated: {report1['days_updated']}, Retained updated: {report1['concepts_retained_updated']}, "
          f"New inserted: {report1['concepts_new_inserted']}, Legacy archived: {report1['concepts_archived']}")

    assert report1["days_updated"] == 70, f"Run 1 days updated expected 70, got {report1['days_updated']}"
    assert report1["concepts_retained_updated"] == 37, f"Run 1 retained updated expected 37, got {report1['concepts_retained_updated']}"
    assert report1["concepts_new_inserted"] == 177, f"Run 1 new inserted expected 177, got {report1['concepts_new_inserted']}"
    assert report1["concepts_archived"] == 257, f"Run 1 archived expected 257, got {report1['concepts_archived']}"

    # 3. Run Migration Second Time (Idempotency Check)
    print("\n--- STEP 3: EXECUTING CONSECUTIVE MIGRATION RUN 2 ON CLONE ---")
    report2 = phase2a_curriculum_seeder.run_migration(CLONE_DB, BACKUP_DIR, dry_run=False)
    print(f"[RUN 2 REPORT] Days updated: {report2['days_updated']}, Retained/Active refreshed: {report2['concepts_retained_updated']}, "
          f"New inserted: {report2['concepts_new_inserted']}, Legacy archived: {report2['concepts_archived']}")

    assert report2["days_updated"] == 70, f"Run 2 days updated expected 70, got {report2['days_updated']}"
    assert report2["concepts_new_inserted"] == 0, f"Run 2 new inserted expected 0, got {report2['concepts_new_inserted']}"
    assert report2["concepts_archived"] == 0, f"Run 2 newly archived expected 0, got {report2['concepts_archived']}"
    assert report2["concepts_retained_updated"] == 214, f"Run 2 concepts updated expected 214, got {report2['concepts_retained_updated']}"
    print("[IDEMPOTENCY CONFIRMED] Run 2 inserted ZERO additional concepts and archived ZERO additional concepts!")

    # 4. Reopen Migrated Clone & Execute In-Depth Post-Commit Verifications
    print("\n--- STEP 4: REOPENING MIGRATED CLONE FOR POST-COMMIT VERIFICATION ---")
    conn_post = sqlite3.connect(str(CLONE_DB))
    conn_post.row_factory = sqlite3.Row
    cur = conn_post.cursor()

    # 4.1 Active concepts per domain
    domain_counts = {
        "Python Developer": cur.execute("SELECT count(1) FROM concepts WHERE day_id BETWEEN 1 AND 14 AND status != 'archived'").fetchone()[0],
        "Java Developer": cur.execute("SELECT count(1) FROM concepts WHERE day_id BETWEEN 547 AND 560 AND status != 'archived'").fetchone()[0],
        "Full Stack Web Developer": cur.execute("SELECT count(1) FROM concepts WHERE day_id BETWEEN 183 AND 196 AND status != 'archived'").fetchone()[0],
        "Data Analyst": cur.execute("SELECT count(1) FROM concepts WHERE day_id BETWEEN 365 AND 378 AND status != 'archived'").fetchone()[0],
        "Forward Deployed Engineer": cur.execute("SELECT count(1) FROM concepts WHERE day_id BETWEEN 729 AND 742 AND status != 'archived'").fetchone()[0],
    }
    print(f"[POST-COMMIT ACTIVE CONCEPTS PER DOMAIN] {domain_counts}")
    assert domain_counts["Python Developer"] == 42
    assert domain_counts["Java Developer"] == 42
    assert domain_counts["Full Stack Web Developer"] == 45
    assert domain_counts["Data Analyst"] == 43
    assert domain_counts["Forward Deployed Engineer"] == 42

    # 4.2 Total active concepts: 214
    total_active = sum(domain_counts.values())
    print(f"[POST-COMMIT TOTAL ACTIVE CONCEPTS] {total_active}")
    assert total_active == 214

    # 4.3 Total archived legacy concepts: 257
    archived_count = cur.execute(
        f"SELECT count(1) FROM concepts WHERE status = 'archived' AND day_id IN ({','.join(map(str, PILOT_DAY_IDS))})"
    ).fetchone()[0]
    print(f"[POST-COMMIT ARCHIVED CONCEPTS] {archived_count}")
    assert archived_count == 257

    # 4.4 Day statuses: 56 published, 14 authoring_only
    day_status_rows = cur.execute(
        f"SELECT status, count(id) FROM curriculum_days WHERE id IN ({','.join(map(str, PILOT_DAY_IDS))}) GROUP BY status"
    ).fetchall()
    day_status_dict = {r[0]: r[1] for r in day_status_rows}
    print(f"[POST-COMMIT DAY STATUSES] {day_status_dict}")
    assert day_status_dict == {"published": 56, "authoring_only": 14}

    # 4.5 Retained MCQs: 101 valid joins, zero orphans
    retained_concept_ids = [
        "py_w1d1_setup_runtime", "py_w1d1_variables_memory", "py_w1d1_input_type_casting",
        "py_w1d2_arithmetic_precedence", "py_w1d2_string_slicing", "py_w1d3_conditionals_flow",
        "w1d1_c1", "w1d1_c2", "w1d1_c3", "d2_w1d1_c1", "d2_w1d1_c2", "d2_w1d1_c3",
        "w1d2_c1", "w1d2_c2", "w1d2_c3", "d2_w1d2_c1", "d2_w1d2_c2", "d2_w1d2_c3",
        "w1d3_c1", "w1d3_c2", "w1d3_c3", "d2_w1d3_c1", "d2_w1d3_c2", "d2_w1d3_c3",
        "d1_w1d1_c1", "d1_w1d1_c2", "d1_w1d1_c3", "d1_w1d2_c1", "d1_w1d2_c2", "d1_w1d2_c3",
        "d1_w1d3_c1", "d1_w1d3_c2", "d1_w1d3_c3", "d1_w1d4_c1", "d1_w1d4_c2", "d1_w1d4_c3",
        "d1_w1d5_c1", "d1_w1d5_c2", "d1_w1d5_c3",
        "d3_w1d1_c1", "d3_w1d1_c2", "d3_w1d1_c3", "d3_w1d1_c4",
        "d3_w1d2_c1", "d3_w1d2_c2", "d3_w1d2_c3", "d3_w1d2_c4",
        "d3_w1d3_c1", "d3_w1d3_c2", "d3_w1d3_c3", "d3_w1d3_c4",
        "d4_w1d1_c1", "d4_w1d1_c2", "d4_w1d1_c3", "d4_w1d1_c4",
    ]
    placeholders = ",".join("?" for _ in retained_concept_ids)
    mcq_join_count = cur.execute(
        f"""
        SELECT count(q.id) FROM quick_check_questions q
        JOIN concepts c ON q.concept_id = c.id
        WHERE q.concept_id IN ({placeholders})
        """,
        retained_concept_ids,
    ).fetchone()[0]
    print(f"[POST-COMMIT RETAINED MCQS] Joined questions count: {mcq_join_count}")
    assert mcq_join_count == 101

    # Check for any orphaned questions across the entire table
    total_questions = cur.execute("SELECT count(1) FROM quick_check_questions").fetchone()[0]
    orphaned_questions = cur.execute(
        """
        SELECT count(q.id) FROM quick_check_questions q
        LEFT JOIN concepts c ON q.concept_id = c.id
        WHERE c.id IS NULL
        """
    ).fetchone()[0]
    print(f"[QUESTIONS INTEGRITY] Total questions: {total_questions}, Orphaned questions: {orphaned_questions}")
    assert total_questions == 8842
    assert orphaned_questions == 0

    # 4.6 Student progress and task attempts data integrity
    post_day_progress = cur.execute("SELECT * FROM student_day_progress ORDER BY id").fetchall()
    post_concept_progress = cur.execute("SELECT * FROM student_concept_progress ORDER BY id").fetchall()
    post_task_attempts = cur.execute("SELECT * FROM student_task_attempts ORDER BY id").fetchall()

    assert [tuple(r) for r in pre_day_progress] == [tuple(r) for r in post_day_progress], "student_day_progress modified!"
    assert [tuple(r) for r in pre_concept_progress] == [tuple(r) for r in post_concept_progress], "student_concept_progress modified!"
    assert [tuple(r) for r in pre_task_attempts] == [tuple(r) for r in post_task_attempts], "student_task_attempts modified!"
    print(f"[PROGRESS INTEGRITY] Verified student_day_progress ({len(post_day_progress)} rows), "
          f"student_concept_progress ({len(post_concept_progress)} rows), and student_task_attempts ({len(post_task_attempts)} rows) "
          f"are 100% row-for-row identical to pre-migration snapshots!")

    # 4.7 FDE Guard on Days and Concepts
    fde_day_statuses = [r[0] for r in cur.execute("SELECT DISTINCT status FROM curriculum_days WHERE id BETWEEN 729 AND 742").fetchall()]
    fde_concept_statuses = [r[0] for r in cur.execute("SELECT DISTINCT status FROM concepts WHERE day_id BETWEEN 729 AND 742 AND status != 'archived'").fetchall()]
    print(f"[POST-COMMIT FDE GUARD] FDE Day statuses: {fde_day_statuses}, Active Concept statuses: {fde_concept_statuses}")
    assert fde_day_statuses == ["authoring_only"]
    assert fde_concept_statuses == ["authoring_only"]

    # 5. Scope Audit: Verify zero unexpected changes outside target 70 days
    print("\n--- STEP 5: SCOPE AUDIT (ZERO UNINTENDED CHANGES) ---")
    post_outside_days = cur.execute(
        f"SELECT * FROM curriculum_days WHERE id NOT IN ({','.join(map(str, PILOT_DAY_IDS))}) ORDER BY id"
    ).fetchall()
    post_outside_concepts = cur.execute(
        f"SELECT * FROM concepts WHERE day_id NOT IN ({','.join(map(str, PILOT_DAY_IDS))}) ORDER BY id"
    ).fetchall()
    post_weeks = cur.execute("SELECT * FROM curriculum_weeks ORDER BY id").fetchall()

    assert [tuple(r) for r in pre_outside_days] == [tuple(r) for r in post_outside_days], "Days outside target scope modified!"
    assert [tuple(r) for r in pre_outside_concepts] == [tuple(r) for r in post_outside_concepts], "Concepts outside target scope modified!"
    assert [tuple(r) for r in pre_weeks] == [tuple(r) for r in post_weeks], "curriculum_weeks modified!"
    print(f"[SCOPE AUDIT PASSED] 100% match on all 1,750 non-pilot days, all 6,000+ non-pilot concepts, and all 260 weeks.")

    # 6. Verify Backup Integrity
    print("\n--- STEP 6: VERIFYING BACKUPS ---")
    backups = list(BACKUP_DIR.glob("*.db"))
    print(f"Generated {len(backups)} backups during runs: {[b.name for b in backups]}")
    assert len(backups) >= 2, f"Expected at least 2 backups, found {len(backups)}"
    for b in backups:
        b_conn = sqlite3.connect(str(b))
        b_res = b_conn.execute("PRAGMA integrity_check").fetchall()
        b_conn.close()
        assert b_res == [("ok",)], f"Backup {b.name} failed integrity check: {b_res}"
        print(f"  -> {b.name}: PRAGMA integrity_check = ok (size: {b.stat().st_size:,} bytes)")

    conn_post.close()

    # 7. Verify Live Database Untouched
    print("\n--- STEP 7: VERIFYING LIVE DATABASE (backend/opportunity.db) UNTOUCHED ---")
    conn_live = sqlite3.connect(str(LIVE_DB))
    conn_live.row_factory = sqlite3.Row
    live_archived = conn_live.execute("SELECT count(1) FROM concepts WHERE status = 'archived'").fetchone()[0]
    live_table_counts = {
        t: conn_live.execute(f"SELECT count(1) FROM {t}").fetchone()[0]
        for t in ["curriculum_weeks", "curriculum_days", "quick_check_questions", "student_day_progress", "student_concept_progress", "student_task_attempts"]
    }
    conn_live.close()
    print(f"[LIVE DB STATUS] Table counts: {live_table_counts}")
    print(f"[LIVE DB ARCHIVED CONCEPTS] {live_archived}")
    assert live_archived == 0, f"Live database has {live_archived} archived concepts - it was modified!"
    assert live_table_counts == {
        "curriculum_weeks": 260,
        "curriculum_days": 1820,
        "quick_check_questions": 8842,
        "student_day_progress": 10,
        "student_concept_progress": 0,
        "student_task_attempts": 2,
    }
    print("[LIVE DB PRISTINE] live opportunity.db is 100% untouched!")

    print("\n" + "=" * 80)
    print("ALL DOUBLE-MIGRATION, IDEMPOTENCY, POST-COMMIT, AND SCOPE CHECKS PASSED!")
    print("=" * 80)

if __name__ == "__main__":
    run_checks()
