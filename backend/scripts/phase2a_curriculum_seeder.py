"""Phase 2A Curriculum Seeder and Migration Engine.

Restructures the 14-day college pilot curriculum across all 5 active domains:
1. Python Developer (Days 1-14, IDs 1-14)
2. Java Developer (Days 1-14, IDs 547-560)
3. Full Stack Web Developer (Days 1-14, IDs 183-196)
4. Data Analyst (Days 1-14, IDs 365-378)
5. Forward Deployed Engineer (Days 1-14, IDs 729-742)

Guarantees & Safeguards:
- WAL-safe online SQLite backup via sqlite3.Connection.backup() with PRAGMA integrity_check.
- Explicit transaction semantics (BEGIN IMMEDIATE).
- 0 new days created (70 existing days updated in place by primary key).
- Archival isolation: Displaced legacy concepts marked as status = 'archived' (never deleted).
- Preserves all 8,842 quick_check_questions (including all 538 in Weeks 1-2).
- Preserves student progress (student_day_progress: 13, student_concept_progress: 5, student_task_attempts: 2).
- FDE Guard: FDE days and concepts remain in status = 'authoring_only'.
- Supports --dry-run with verified rollback.
"""

import argparse
import json
import os
import sqlite3
import sys
from datetime import datetime, timezone
from pathlib import Path

# Add backend/scripts to sys.path
SCRIPT_DIR = Path(__file__).resolve().parent
BACKEND_DIR = SCRIPT_DIR.parent
sys.path.insert(0, str(SCRIPT_DIR))

from curriculum_data_python import PYTHON_DAYS_DATA
from curriculum_data_java import JAVA_DAYS_DATA
from curriculum_data_fullstack import FULLSTACK_DAYS_DATA
from curriculum_data_data_analyst import DATA_ANALYST_DAYS_DATA
from curriculum_data_fde import FDE_DAYS_DATA

BASELINE_EXPECTATIONS = {
    "curriculum_weeks": 286,
    "curriculum_days": 2002,
    "quick_check_questions": 8842,
    "student_day_progress": 13,
    "student_concept_progress": 5,
    "student_task_attempts": 2,
}

DOMAINS_DATA = [
    ("Python Developer", 2, PYTHON_DAYS_DATA, 1, 14, "published"),
    ("Java Developer", 1, JAVA_DAYS_DATA, 547, 560, "published"),
    ("Full Stack Web Developer", 3, FULLSTACK_DAYS_DATA, 183, 196, "published"),
    ("Data Analyst", 4, DATA_ANALYST_DAYS_DATA, 365, 378, "published"),
    ("Forward Deployed Engineer", 5, FDE_DAYS_DATA, 729, 742, "authoring_only"),
]


def create_wal_safe_backup(src_conn: sqlite3.Connection, backup_path: Path) -> dict:
    """Creates a WAL-safe online SQLite backup and verifies database integrity."""
    backup_path.parent.mkdir(parents=True, exist_ok=True)
    if backup_path.exists():
        backup_path.unlink()

    print(f"[BACKUP] Initiating online SQLite backup to: {backup_path}")
    backup_conn = sqlite3.connect(str(backup_path))
    src_conn.backup(backup_conn)
    backup_conn.close()

    # Verify backup integrity
    verify_conn = sqlite3.connect(str(backup_path))
    vcur = verify_conn.cursor()
    integrity_rows = vcur.execute("PRAGMA integrity_check").fetchall()
    verify_conn.close()

    if not integrity_rows or integrity_rows[0][0] != "ok":
        raise RuntimeError(f"Backup integrity check failed: {integrity_rows}")

    file_size = backup_path.stat().st_size
    print(f"[BACKUP] Verification passed (PRAGMA integrity_check: ok, size: {file_size:,} bytes)")
    return {
        "path": str(backup_path),
        "size_bytes": file_size,
        "integrity": "ok",
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }


def verify_table_counts(conn: sqlite3.Connection, expected: dict, label: str = "BASELINE"):
    """Asserts that table row counts match expected values."""
    cur = conn.cursor()
    actual = {}
    mismatches = []
    for table, count in expected.items():
        row = cur.execute(f"SELECT count(1) FROM {table}").fetchone()
        actual_count = row[0] if row else 0
        actual[table] = actual_count
        if actual_count != count:
            mismatches.append(f"{table}: expected {count}, got {actual_count}")

    if mismatches:
        raise AssertionError(f"[{label} FAILED] Table count mismatches: {', '.join(mismatches)}")
    print(f"[{label} VERIFIED] All {len(expected)} table counts match: {actual}")
    return actual


def run_migration(db_path: Path, backup_dir: Path, dry_run: bool = False):
    """Executes or dry-runs the Phase 2A curriculum restructuring migration."""
    print("=" * 80)
    print(f"OPPORTUNITYAI — PHASE 2A CURRICULUM SEEDER & MIGRATION ENGINE")
    print(f"Database: {db_path}")
    print(f"Mode: {'DRY-RUN (Changes will be rolled back)' if dry_run else 'LIVE MIGRATION (Changes will be committed)'}")
    print("=" * 80)

    if not db_path.exists():
        raise FileNotFoundError(f"Database file not found: {db_path}")

    conn = sqlite3.connect(str(db_path))
    conn.row_factory = sqlite3.Row

    # Step 1: Verify Baseline Counts
    print("\n--- STEP 1: VERIFYING PRE-MIGRATION BASELINE COUNTS ---")
    initial_counts = verify_table_counts(conn, BASELINE_EXPECTATIONS, label="PRE-MIGRATION BASELINE")

    # Capture exact progress row tuples for end-to-end data integrity verification
    cur_pre = conn.cursor()
    initial_day_progress = cur_pre.execute(
        "SELECT * FROM student_day_progress ORDER BY id"
    ).fetchall()
    initial_concept_progress = cur_pre.execute(
        "SELECT * FROM student_concept_progress ORDER BY id"
    ).fetchall()
    initial_task_attempts = cur_pre.execute(
        "SELECT * FROM student_task_attempts ORDER BY id"
    ).fetchall()

    # Step 2: Create WAL-safe online backup
    print("\n--- STEP 2: CREATING WAL-SAFE ONLINE BACKUP ---")
    timestamp_str = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_file = backup_dir / f"opportunity_backup_phase2a_{timestamp_str}.db"
    backup_info = create_wal_safe_backup(conn, backup_file)

    # Step 3: Begin Immediate Transaction
    print("\n--- STEP 3: EXECUTING TRANSACTION (BEGIN IMMEDIATE) ---")
    conn.execute("BEGIN IMMEDIATE")
    cur = conn.cursor()

    report = {
        "days_updated": 0,
        "days_inserted": 0,
        "concepts_retained_updated": 0,
        "concepts_new_inserted": 0,
        "concepts_archived": 0,
        "domain_summaries": {},
    }

    now_iso = datetime.now(timezone.utc).isoformat()

    try:
        for domain_name, domain_id, days_data, start_day_id, end_day_id, target_status in DOMAINS_DATA:
            print(f"\nProcessing {domain_name} (Domain ID: {domain_id}, Days: {len(days_data)}):")
            d_summary = {
                "days_count": len(days_data),
                "retained_concepts": 0,
                "new_concepts": 0,
                "archived_concepts": 0,
                "active_concepts": 0,
            }

            for day_data in days_data:
                day_id = day_data["id"]
                # 0. Strict Pre-Check: Validate exact target ID ownership
                cur.execute(
                    """
                    SELECT cd.id, cd.week_id, cd.day_number, cw.domain_id, cw.week_number
                    FROM curriculum_days cd
                    JOIN curriculum_weeks cw ON cd.week_id = cw.id
                    WHERE cd.id = ?
                    """,
                    (day_id,),
                )
                target_check = cur.fetchone()
                if not target_check:
                    raise AssertionError(f"Target day ID {day_id} does not exist in curriculum_days!")
                if target_check["domain_id"] != domain_id:
                    raise AssertionError(f"Day ID {day_id} domain mismatch: expected {domain_id}, found {target_check['domain_id']}")
                if target_check["week_id"] != day_data["week_id"]:
                    raise AssertionError(f"Day ID {day_id} week_id mismatch: expected {day_data['week_id']}, found {target_check['week_id']}")
                if target_check["day_number"] != day_data["day_number"]:
                    raise AssertionError(f"Day ID {day_id} day_number mismatch: expected {day_data['day_number']}, found {target_check['day_number']}")

                # 1. Update Day Record by primary key (0 inserts)
                cur.execute(
                    """
                    UPDATE curriculum_days
                    SET title = ?,
                        goal = ?,
                        estimated_minutes = ?,
                        prepare_items = ?,
                        recap_questions = ?,
                        status = ?,
                        updated_at = ?
                    WHERE id = ?
                    """,
                    (
                        day_data["title"],
                        day_data["goal"],
                        day_data["estimated_minutes"],
                        json.dumps(day_data.get("prepare_items", [])),
                        json.dumps(day_data.get("recap_questions", [])),
                        target_status,
                        now_iso,
                        day_id,
                    ),
                )
                if cur.rowcount != 1:
                    raise RuntimeError(f"Failed to update curriculum_days ID {day_id}: rowcount={cur.rowcount}")
                report["days_updated"] += 1

                # 2. Reconcile Concepts for this Day
                # Get existing concepts in DB for this day
                cur.execute("SELECT id, status FROM concepts WHERE day_id = ?", (day_id,))
                day_existing_concepts = {row["id"]: row["status"] for row in cur.fetchall()}

                new_concept_ids = {c["id"] for c in day_data["concepts"]}

                # Archive any existing concepts on this day not in the authored day curriculum
                for ex_cid, ex_status in day_existing_concepts.items():
                    if ex_cid not in new_concept_ids and ex_status != "archived":
                        cur.execute(
                            "UPDATE concepts SET status = 'archived', updated_at = ? WHERE id = ?",
                            (now_iso, ex_cid),
                        )
                        report["concepts_archived"] += 1
                        d_summary["archived_concepts"] += 1

                # Update retained or insert new concepts
                for concept in day_data["concepts"]:
                    cid = concept["id"]
                    c_title = concept["title"]
                    c_order = concept["order_index"]
                    c_est = concept.get("estimated_minutes", 10)
                    c_is_core = 1 if concept.get("is_core", True) else 0
                    c_diff = concept.get("difficulty", "basic")
                    c_tier = concept.get("tier", "essential")
                    c_prereqs = json.dumps(concept.get("prerequisites", []))
                    c_blocks = json.dumps(concept.get("content_blocks", []))

                    cur.execute("SELECT id, day_id FROM concepts WHERE id = ?", (cid,))
                    existing_concept = cur.fetchone()

                    if existing_concept:
                        # Concept Ownership Safeguard: Verify expected day_id
                        current_day_id = existing_concept["day_id"]
                        if current_day_id != day_id:
                            raise AssertionError(
                                f"Concept ownership violation! Concept '{cid}' currently belongs to "
                                f"day_id={current_day_id}, but was targeted for day_id={day_id}. "
                                f"Silent migration of concepts across days is strictly forbidden."
                            )

                        # Retained concept: update in place
                        cur.execute(
                            """
                            UPDATE concepts
                            SET day_id = ?,
                                title = ?,
                                order_index = ?,
                                estimated_minutes = ?,
                                is_core = ?,
                                difficulty = ?,
                                tier = ?,
                                prerequisites = ?,
                                content_blocks = ?,
                                status = ?,
                                updated_at = ?
                            WHERE id = ?
                            """,
                            (
                                day_id,
                                c_title,
                                c_order,
                                c_est,
                                c_is_core,
                                c_diff,
                                c_tier,
                                c_prereqs,
                                c_blocks,
                                target_status,
                                now_iso,
                                cid,
                            ),
                        )
                        report["concepts_retained_updated"] += 1
                        d_summary["retained_concepts"] += 1
                    else:
                        # New concept: insert
                        cur.execute(
                            """
                            INSERT INTO concepts (
                                id, day_id, order_index, title, estimated_minutes,
                                is_core, difficulty, tier, visual_waived, visual_needed,
                                prerequisites, content_blocks, status, version,
                                created_at, updated_at
                            ) VALUES (
                                ?, ?, ?, ?, ?,
                                ?, ?, ?, 0, 1,
                                ?, ?, ?, 1,
                                ?, ?
                            )
                            """,
                            (
                                cid,
                                day_id,
                                c_order,
                                c_title,
                                c_est,
                                c_is_core,
                                c_diff,
                                c_tier,
                                c_prereqs,
                                c_blocks,
                                target_status,
                                now_iso,
                                now_iso,
                            ),
                        )
                        report["concepts_new_inserted"] += 1
                        d_summary["new_concepts"] += 1

                    d_summary["active_concepts"] += 1

            print(f"  -> Days updated: {d_summary['days_count']}")
            print(f"  -> Retained concepts updated: {d_summary['retained_concepts']}")
            print(f"  -> New concepts inserted: {d_summary['new_concepts']}")
            print(f"  -> Legacy concepts archived: {d_summary['archived_concepts']}")
            print(f"  -> Active concepts available to students: {d_summary['active_concepts']}")
            report["domain_summaries"][domain_name] = d_summary

        # Step 4: Post-Migration In-Transaction Invariants Validation
        print("\n--- STEP 4: VERIFYING IN-TRANSACTION INVARIANTS ---")
        # 4.1 Curriculum Days count MUST remain exactly 2,002 (0 new days)
        verify_table_counts(
            conn,
            {
                "curriculum_weeks": 286,
                "curriculum_days": 2002,
                "student_day_progress": 13,
                "student_concept_progress": 5,
                "student_task_attempts": 2,
                "quick_check_questions": 8842,
            },
            label="IN-TRANSACTION INVARIANTS",
        )

        # 4.2 Verify exact active concept counts per domain
        counts_by_domain = {
            "Python Developer": cur.execute("SELECT count(1) FROM concepts WHERE day_id BETWEEN 1 AND 14 AND status != 'archived'").fetchone()[0],
            "Java Developer": cur.execute("SELECT count(1) FROM concepts WHERE day_id BETWEEN 547 AND 560 AND status != 'archived'").fetchone()[0],
            "Full Stack Web Developer": cur.execute("SELECT count(1) FROM concepts WHERE day_id BETWEEN 183 AND 196 AND status != 'archived'").fetchone()[0],
            "Data Analyst": cur.execute("SELECT count(1) FROM concepts WHERE day_id BETWEEN 365 AND 378 AND status != 'archived'").fetchone()[0],
            "Forward Deployed Engineer": cur.execute("SELECT count(1) FROM concepts WHERE day_id BETWEEN 729 AND 742 AND status != 'archived'").fetchone()[0],
        }
        print(f"[ACTIVE CONCEPTS PER DOMAIN] {counts_by_domain}")
        assert counts_by_domain["Python Developer"] == 42, f"Expected 42 Python concepts, got {counts_by_domain['Python Developer']}"
        assert counts_by_domain["Java Developer"] == 42, f"Expected 42 Java concepts, got {counts_by_domain['Java Developer']}"
        assert counts_by_domain["Full Stack Web Developer"] == 45, f"Expected 45 FullStack concepts, got {counts_by_domain['Full Stack Web Developer']}"
        assert counts_by_domain["Data Analyst"] == 43, f"Expected 43 Data Analyst concepts, got {counts_by_domain['Data Analyst']}"
        assert counts_by_domain["Forward Deployed Engineer"] == 42, f"Expected 42 FDE concepts, got {counts_by_domain['Forward Deployed Engineer']}"

        # 4.3 Verify total active concepts across 70 days
        total_active_concepts = sum(counts_by_domain.values())
        print(f"[ACTIVE CONCEPTS TOTAL] Total active concepts across 70 pilot days: {total_active_concepts}")
        assert total_active_concepts == 214, f"Expected 214 active concepts, got {total_active_concepts}"

        # 4.4 Verify all 327 displaced legacy concepts are archived
        archived_count = cur.execute(
            """
            SELECT count(1) FROM concepts WHERE status = 'archived' AND (
                (day_id BETWEEN 1 AND 14) OR (day_id BETWEEN 547 AND 560) OR
                (day_id BETWEEN 183 AND 196) OR (day_id BETWEEN 365 AND 378) OR
                (day_id BETWEEN 729 AND 742)
            )
            """
        ).fetchone()[0]
        print(f"[ARCHIVED CONCEPTS] Total legacy concepts archived across 70 days: {archived_count}")
        assert archived_count == 327, f"Expected 327 archived concepts, got {archived_count}"

        # 4.5 Verify all 101 retained MCQs still reference valid concepts in concepts table
        retained_concept_ids = [
            # Python Active (6)
            "py_w1d1_setup_runtime", "py_w1d1_variables_memory", "py_w1d1_input_type_casting",
            "py_w1d2_arithmetic_precedence", "py_w1d2_string_slicing", "py_w1d3_conditionals_flow",
            # Python Legacy Displaced/Archived on Days 1-3 (18)
            "w1d1_c1", "w1d1_c2", "w1d1_c3", "d2_w1d1_c1", "d2_w1d1_c2", "d2_w1d1_c3",
            "w1d2_c1", "w1d2_c2", "w1d2_c3", "d2_w1d2_c1", "d2_w1d2_c2", "d2_w1d2_c3",
            "w1d3_c1", "w1d3_c2", "w1d3_c3", "d2_w1d3_c1", "d2_w1d3_c2", "d2_w1d3_c3",
            # Java Active (15)
            "d1_w1d1_c1", "d1_w1d1_c2", "d1_w1d1_c3",
            "d1_w1d2_c1", "d1_w1d2_c2", "d1_w1d2_c3",
            "d1_w1d3_c1", "d1_w1d3_c2", "d1_w1d3_c3",
            "d1_w1d4_c1", "d1_w1d4_c2", "d1_w1d4_c3",
            "d1_w1d5_c1", "d1_w1d5_c2", "d1_w1d5_c3",
            # Full Stack Active (12)
            "d3_w1d1_c1", "d3_w1d1_c2", "d3_w1d1_c3", "d3_w1d1_c4",
            "d3_w1d2_c1", "d3_w1d2_c2", "d3_w1d2_c3", "d3_w1d2_c4",
            "d3_w1d3_c1", "d3_w1d3_c2", "d3_w1d3_c3", "d3_w1d3_c4",
            # Data Analyst Active (4)
            "d4_w1d1_c1", "d4_w1d1_c2", "d4_w1d1_c3", "d4_w1d1_c4",
        ]
        placeholders = ",".join("?" for _ in retained_concept_ids)
        valid_mcqs_count = cur.execute(
            f"""
            SELECT count(q.id) FROM quick_check_questions q
            JOIN concepts c ON q.concept_id = c.id
            WHERE q.concept_id IN ({placeholders})
            """,
            retained_concept_ids,
        ).fetchone()[0]
        print(f"[RETAINED MCQS] Total MCQs successfully joined to valid concepts: {valid_mcqs_count}")
        assert valid_mcqs_count == 101, f"Expected 101 MCQs joined to retained concepts, got {valid_mcqs_count}"

        # 4.6 Verify progress and task-attempt row contents remain completely unchanged
        post_day_progress = cur.execute(
            "SELECT * FROM student_day_progress ORDER BY id"
        ).fetchall()
        post_concept_progress = cur.execute(
            "SELECT * FROM student_concept_progress ORDER BY id"
        ).fetchall()
        post_task_attempts = cur.execute(
            "SELECT * FROM student_task_attempts ORDER BY id"
        ).fetchall()
        assert [tuple(r) for r in initial_day_progress] == [tuple(r) for r in post_day_progress], "student_day_progress data modified!"
        assert [tuple(r) for r in initial_concept_progress] == [tuple(r) for r in post_concept_progress], "student_concept_progress data modified!"
        assert [tuple(r) for r in initial_task_attempts] == [tuple(r) for r in post_task_attempts], "student_task_attempts data modified!"
        print("[STUDENT PROGRESS INTEGRITY] Verified student_day_progress, student_concept_progress, and student_task_attempts data rows are 100% identical")

        # 4.7 Verify 70 days status: 56 published, 14 authoring_only
        day_statuses = cur.execute(
            """
            SELECT status, count(id) FROM curriculum_days
            WHERE (id BETWEEN 1 AND 14) OR (id BETWEEN 547 AND 560) OR
                  (id BETWEEN 183 AND 196) OR (id BETWEEN 365 AND 378) OR
                  (id BETWEEN 729 AND 742)
            GROUP BY status
            """
        ).fetchall()
        status_dict = {r[0]: r[1] for r in day_statuses}
        print(f"[DAY STATUSES] {status_dict}")
        assert status_dict == {"published": 56, "authoring_only": 14}, f"Unexpected day statuses: {status_dict}"

        # 4.8 Verify FDE guard status on concepts
        fde_concept_statuses = cur.execute(
            """
            SELECT DISTINCT c.status
            FROM concepts c
            WHERE c.day_id BETWEEN 729 AND 742 AND c.status != 'archived'
            """
        ).fetchall()
        print(f"[FDE GUARD] Distinct concept.status for FDE: {[r[0] for r in fde_concept_statuses]}")
        for (cs,) in fde_concept_statuses:
            assert cs == "authoring_only", f"FDE concept status should be authoring_only, got {cs}"

        # 4.9 Verify Other 4 Domains published status on concepts
        pub_concept_statuses = cur.execute(
            """
            SELECT DISTINCT c.status
            FROM concepts c
            WHERE (
                (c.day_id BETWEEN 1 AND 14) OR
                (c.day_id BETWEEN 547 AND 560) OR
                (c.day_id BETWEEN 183 AND 196) OR
                (c.day_id BETWEEN 365 AND 378)
            ) AND c.status != 'archived'
            """
        ).fetchall()
        print(f"[PUBLISHED GUARD] Distinct concept.status for Domains 1-4: {[r[0] for r in pub_concept_statuses]}")
        for (cs,) in pub_concept_statuses:
            assert cs == "published", f"Concept status should be published, got {cs}"

        # Step 5: Commit or Rollback
        if dry_run:
            print("\n--- STEP 5: DRY-RUN ROLLBACK & VERIFICATION ---")
            conn.rollback()
            print("[ROLLBACK] Transaction successfully rolled back.")
            # Verify restoration
            verify_table_counts(conn, BASELINE_EXPECTATIONS, label="POST-ROLLBACK VERIFICATION")
            print("[DRY-RUN SUCCESS] Full dry-run executed successfully with zero persistent side effects.")
        else:
            print("\n--- STEP 5: COMMITTING TRANSACTION ---")
            conn.commit()
            print("[COMMIT] Transaction successfully committed to disk.")
            verify_table_counts(conn, BASELINE_EXPECTATIONS, label="POST-COMMIT VERIFICATION")
            print("[LIVE MIGRATION SUCCESS] Phase 2A curriculum restructuring successfully completed.")

    except Exception as e:
        conn.rollback()
        print(f"\n[ERROR] Migration failed with exception: {e}")
        print("[ROLLBACK] Transaction automatically rolled back to preserve database integrity.")
        raise
    finally:
        conn.close()

    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Phase 2A Curriculum Seeder")
    parser.add_argument(
        "--db-path",
        type=Path,
        default=BACKEND_DIR / "opportunity.db",
        help="Path to SQLite database",
    )
    parser.add_argument(
        "--backup-dir",
        type=Path,
        default=BACKEND_DIR / "backups",
        help="Directory to save SQLite online backups",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Run in dry-run mode with transaction rollback",
    )
    args = parser.parse_args()

    run_migration(args.db_path, args.backup_dir, dry_run=args.dry_run)
