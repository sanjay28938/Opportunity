"""Post-Commit Invariants Verification on Live Database (backend/opportunity.db).
"""

import json
import sqlite3
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
BACKEND_DIR = REPO_ROOT / "backend"
sys.path.insert(0, str(BACKEND_DIR))

LIVE_DB = BACKEND_DIR / "opportunity.db"

PILOT_DAY_IDS = (
    list(range(1, 15)) +
    list(range(183, 197)) +
    list(range(365, 379)) +
    list(range(547, 561)) +
    list(range(729, 743))
)

def verify_live():
    print("=" * 80)
    print("POST-COMMIT INVARIANTS VERIFICATION: LIVE DATABASE")
    print(f"Database: {LIVE_DB}")
    print("=" * 80)

    conn = sqlite3.connect(str(LIVE_DB))
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()

    # 1. Base table counts
    table_counts = {
        t: cur.execute(f"SELECT count(1) FROM {t}").fetchone()[0]
        for t in ["curriculum_weeks", "curriculum_days", "quick_check_questions", "student_day_progress", "student_concept_progress", "student_task_attempts"]
    }
    print(f"\n1. TABLE COUNTS: {table_counts}")
    assert table_counts == {
        "curriculum_weeks": 260,
        "curriculum_days": 1820,
        "quick_check_questions": 8842,
        "student_day_progress": 10,
        "student_concept_progress": 0,
        "student_task_attempts": 2,
    }

    # 2. Active concepts per domain
    domain_counts = {
        "Python Developer": cur.execute("SELECT count(1) FROM concepts WHERE day_id BETWEEN 1 AND 14 AND status != 'archived'").fetchone()[0],
        "Java Developer": cur.execute("SELECT count(1) FROM concepts WHERE day_id BETWEEN 547 AND 560 AND status != 'archived'").fetchone()[0],
        "Full Stack Web Developer": cur.execute("SELECT count(1) FROM concepts WHERE day_id BETWEEN 183 AND 196 AND status != 'archived'").fetchone()[0],
        "Data Analyst": cur.execute("SELECT count(1) FROM concepts WHERE day_id BETWEEN 365 AND 378 AND status != 'archived'").fetchone()[0],
        "Forward Deployed Engineer": cur.execute("SELECT count(1) FROM concepts WHERE day_id BETWEEN 729 AND 742 AND status != 'archived'").fetchone()[0],
    }
    print(f"\n2. ACTIVE CONCEPTS PER DOMAIN: {domain_counts}")
    assert domain_counts["Python Developer"] == 42
    assert domain_counts["Java Developer"] == 42
    assert domain_counts["Full Stack Web Developer"] == 45
    assert domain_counts["Data Analyst"] == 43
    assert domain_counts["Forward Deployed Engineer"] == 42

    total_active = sum(domain_counts.values())
    print(f"   TOTAL ACTIVE CONCEPTS: {total_active}")
    assert total_active == 214

    # 3. Displaced legacy concepts archived
    archived_count = cur.execute(
        f"SELECT count(1) FROM concepts WHERE status = 'archived' AND day_id IN ({','.join(map(str, PILOT_DAY_IDS))})"
    ).fetchone()[0]
    total_archived_in_db = cur.execute("SELECT count(1) FROM concepts WHERE status = 'archived'").fetchone()[0]
    print(f"\n3. ARCHIVED LEGACY CONCEPTS: {archived_count} across 70 days (Total in DB: {total_archived_in_db})")
    assert archived_count == 257
    assert total_archived_in_db == 257

    # 4. Day statuses
    day_status_rows = cur.execute(
        f"SELECT status, count(id) FROM curriculum_days WHERE id IN ({','.join(map(str, PILOT_DAY_IDS))}) GROUP BY status"
    ).fetchall()
    day_status_dict = {r[0]: r[1] for r in day_status_rows}
    print(f"\n4. DAY STATUSES: {day_status_dict}")
    assert day_status_dict == {"published": 56, "authoring_only": 14}

    # 5. Retained MCQs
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
    total_questions = cur.execute("SELECT count(1) FROM quick_check_questions").fetchone()[0]
    orphaned_questions = cur.execute(
        """
        SELECT count(q.id) FROM quick_check_questions q
        LEFT JOIN concepts c ON q.concept_id = c.id
        WHERE c.id IS NULL
        """
    ).fetchone()[0]
    print(f"\n5. RETAINED MCQS: {mcq_join_count} valid joins across 55 unique concepts.")
    print(f"   TOTAL MCQS IN DB: {total_questions}, ORPHANED MCQS: {orphaned_questions}")
    assert mcq_join_count == 101
    assert total_questions == 8842
    assert orphaned_questions == 0

    # 6. Student progress and task attempts records
    day_progress = cur.execute("SELECT * FROM student_day_progress ORDER BY id").fetchall()
    concept_progress = cur.execute("SELECT * FROM student_concept_progress ORDER BY id").fetchall()
    task_attempts = cur.execute("SELECT * FROM student_task_attempts ORDER BY id").fetchall()
    print(f"\n6. STUDENT RECORDS: student_day_progress ({len(day_progress)} rows), "
          f"student_concept_progress ({len(concept_progress)} rows), "
          f"student_task_attempts ({len(task_attempts)} rows)")
    assert len(day_progress) == 10
    assert len(concept_progress) == 0
    assert len(task_attempts) == 2

    # 7. FDE Statuses
    fde_day_statuses = [r[0] for r in cur.execute("SELECT DISTINCT status FROM curriculum_days WHERE id BETWEEN 729 AND 742").fetchall()]
    fde_concept_statuses = [r[0] for r in cur.execute("SELECT DISTINCT status FROM concepts WHERE day_id BETWEEN 729 AND 742 AND status != 'archived'").fetchall()]
    print(f"\n7. FDE STATUSES: Days={fde_day_statuses}, Concepts={fde_concept_statuses}")
    assert fde_day_statuses == ["authoring_only"]
    assert fde_concept_statuses == ["authoring_only"]

    conn.close()
    print("\n" + "=" * 80)
    print("ALL POST-COMMIT INVARIANTS VERIFIED ON LIVE DATABASE!")
    print("=" * 80)

if __name__ == "__main__":
    verify_live()
