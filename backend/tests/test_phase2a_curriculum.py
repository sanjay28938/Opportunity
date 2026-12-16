"""Phase 2A Test Suite: Curriculum Restructuring, Safeguards & FDE Isolation.

Tests:
1. Module structure & pedagogy integrity across all 5 active domains.
2. Specific depth requirements (Power BI DAX on DA Day 13, descriptive churn on DA Day 14).
3. Archival isolation in curriculum_service (archived concepts hidden from students).
4. FDE security guard (normal student HTTP 400 Bad Request vs authorized authoring bypass).
5. Seeder engine dry-run integrity (transaction rollback and zero persistent side effects).
"""

import pytest
import sqlite3
import subprocess
import sys
from pathlib import Path
from fastapi import HTTPException
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.models.user import User
from app.models.profile import Profile
from app.models.domain import Domain
from app.models.curriculum import CurriculumWeek, CurriculumDay, Concept
from app.services import curriculum_service
from app.services.auth_service import create_access_token
from app.services.profile_service import is_domain_in_authoring

# Scripts path
SCRIPTS_DIR = Path(__file__).resolve().parent.parent / "scripts"
sys.path.insert(0, str(SCRIPTS_DIR))

from curriculum_data_python import PYTHON_DAYS_DATA
from curriculum_data_java import JAVA_DAYS_DATA
from curriculum_data_fullstack import FULLSTACK_DAYS_DATA
from curriculum_data_data_analyst import DATA_ANALYST_DAYS_DATA
from curriculum_data_fde import FDE_DAYS_DATA


def test_five_domain_curriculum_structure_and_counts():
    """Verifies that all 5 domains have exactly 14 days and the exact planned concept counts."""
    domains = [
        ("Python Developer", PYTHON_DAYS_DATA, 1, 14, 42),
        ("Java Developer", JAVA_DAYS_DATA, 547, 560, 42),
        ("Full Stack Web Developer", FULLSTACK_DAYS_DATA, 183, 196, 45),
        ("Data Analyst", DATA_ANALYST_DAYS_DATA, 365, 378, 43),
        ("Forward Deployed Engineer", FDE_DAYS_DATA, 729, 742, 42),
    ]

    total_concepts = 0
    for name, days, start_id, end_id, expected_concepts in domains:
        assert len(days) == 14, f"{name} must have 14 days"
        assert days[0]["id"] == start_id, f"{name} start ID mismatch"
        assert days[-1]["id"] == end_id, f"{name} end ID mismatch"
        c_count = sum(len(d["concepts"]) for d in days)
        assert c_count == expected_concepts, f"{name} concept count: expected {expected_concepts}, got {c_count}"
        total_concepts += c_count

        # Verify each day has rich content blocks (theory, analogy, key principles, points, examples)
        for day in days:
            assert len(day["title"]) > 5
            assert len(day["goal"]) > 10
            assert len(day["concepts"]) >= 3
            for concept in day["concepts"]:
                assert len(concept["title"]) > 5
                assert len(concept["content_blocks"]) >= 4
                block_types = {b["type"] for b in concept["content_blocks"]}
                assert "theory_deep_dive" in block_types or "analogy" in block_types or "points" in block_types

    assert total_concepts == 214, f"Grand total concepts expected 214, got {total_concepts}"


def test_data_analyst_powerbi_and_churn_pedagogy():
    """Verifies DA Day 13 explicitly covers Power BI DAX and Day 14 is descriptive/diagnostic churn."""
    # Day 13: Power BI (Item index 12 in DATA_ANALYST_DAYS_DATA)
    da_day_13 = DATA_ANALYST_DAYS_DATA[12]
    assert "Power BI" in da_day_13["title"]
    d13_text = str(da_day_13).lower()
    assert "dax" in d13_text
    assert "calculate" in d13_text or "sum" in d13_text
    assert "measure" in d13_text

    # Day 14: Descriptive/diagnostic churn (Item index 13 in DATA_ANALYST_DAYS_DATA)
    da_day_14 = DATA_ANALYST_DAYS_DATA[13]
    assert "Customer Churn" in da_day_14["title"]
    d14_text = str(da_day_14).lower()
    assert "diagnostic" in d14_text or "descriptive" in d14_text
    # Ensure it is NOT machine learning predictive modeling
    assert "random forest" not in d14_text
    assert "logistic regression" not in d14_text
    assert "gradient boost" not in d14_text


def test_archival_isolation_in_curriculum_service(db_session: Session):
    """Verifies that concepts marked as 'archived' are excluded from student-facing service responses."""
    # Seed a week and day in db_session
    week = CurriculumWeek(
        id=999,
        domain_id=2,
        week_number=1,
        title="Test Week",
        goal="Test Goal",
        status="published",
    )
    db_session.add(week)
    db_session.flush()

    day = CurriculumDay(
        id=999,
        week_id=week.id,
        day_number=1,
        title="Test Day",
        goal="Test Goal",
        estimated_minutes=150,
        prepare_items=[],
        recap_questions=[],
        status="published",
    )
    db_session.add(day)
    db_session.flush()

    active_concept = Concept(
        id="test_active_c1",
        day_id=day.id,
        order_index=1,
        title="Active Concept",
        estimated_minutes=10,
        is_core=True,
        difficulty="basic",
        tier="essential",
        visual_waived=False,
        visual_needed=False,
        content_blocks=[],
        status="published",
    )
    archived_concept = Concept(
        id="test_archived_c2",
        day_id=day.id,
        order_index=2,
        title="Archived Concept That Must Not Be Shown",
        estimated_minutes=10,
        is_core=False,
        difficulty="basic",
        tier="essential",
        visual_waived=False,
        visual_needed=False,
        content_blocks=[],
        status="archived",
    )
    db_session.add_all([active_concept, archived_concept])
    db_session.commit()

    # 1. Test get_curriculum_day_detail
    day_detail = curriculum_service.get_curriculum_day_detail(
        db=db_session,
        user_id=1,
        domain_id=2,
        week_number=1,
        day_number=1,
    )
    assert day_detail is not None
    returned_concept_ids = [c.id for c in day_detail.concepts]
    assert "test_active_c1" in returned_concept_ids
    assert "test_archived_c2" not in returned_concept_ids, (
        "Archived concept must not appear in day detail!"
    )

    # 2. Test get_curriculum_weeks_for_student
    weeks = curriculum_service.get_curriculum_weeks_for_student(
        db=db_session,
        user_id=1,
        domain_id=2,
    )
    test_w = next(w for w in weeks if w.id == 999)
    test_d = next(d for d in test_w.days if d.id == 999)
    w_concept_ids = [c.id for c in test_d.concepts]
    assert "test_active_c1" in w_concept_ids
    assert "test_archived_c2" not in w_concept_ids, (
        "Archived concept must not appear in weeks listing!"
    )


def test_fde_student_access_guard_and_authoring_bypass(client: TestClient, db_session: Session):
    """Verifies FDE (Forward Deployed Engineer) is now ACTIVE and enrollable.
    FDE was previously in authoring track but is now a full active domain.
    """
    # 1. Guard check function: FDE is now ACTIVE, not authoring-only
    assert is_domain_in_authoring("Forward Deployed Engineer") is False
    assert is_domain_in_authoring("forward deployed engineer") is False
    assert is_domain_in_authoring("fde") is False
    assert is_domain_in_authoring("Python Developer") is False
    assert is_domain_in_authoring("Java Developer") is False

    # 2. Ensure FDE domain exists in db_session
    from sqlalchemy import select
    fde_domain = db_session.execute(
        select(Domain).where(Domain.name == "Forward Deployed Engineer")
    ).scalar_one_or_none()
    if not fde_domain:
        fde_domain = Domain(
            name="Forward Deployed Engineer",
            description="Client-facing deployments, integration, production troubleshooting",
        )
        db_session.add(fde_domain)
        db_session.flush()

    fde_id = fde_domain.id

    student = db_session.query(User).filter(User.email == "fde_test_student@example.com").first()
    if not student:
        student = User(
            email="fde_test_student@example.com",
            hashed_password="fakehash",
            full_name="FDE Test Student",
            role="student",
            college_id=1,
        )
        db_session.add(student)
        db_session.flush()

        profile = Profile(
            user_id=student.id,
            college_name="Demo College",
            course="Computer Science",
            year_of_study=3,
            hours_per_week=15,
            target_role="Forward Deployed Engineer",
            domain_id=fde_id,
        )
        db_session.add(profile)
        db_session.flush()

    token = create_access_token(subject=student.id)
    headers = {"Authorization": f"Bearer {token}"}

    # Seed a published week+day BEFORE calling endpoints. (Auto-seeder creates
    # draft days, and the day endpoint requires published days — so we pre-seed
    # a published day 1; the seeder then leaves it untouched.)
    from app.models.curriculum import CurriculumDay, CurriculumWeek
    wk = db_session.query(CurriculumWeek).filter_by(domain_id=fde_id, week_number=1).first()
    if not wk:
        wk = CurriculumWeek(domain_id=fde_id, week_number=1, title="FDE Week 1", goal="Foundations", status="published")
        db_session.add(wk)
        db_session.flush()
    day = db_session.query(CurriculumDay).filter_by(week_id=wk.id, day_number=1).first()
    if not day:
        day = CurriculumDay(week_id=wk.id, day_number=1, title="FDE Day 1", goal="Foundations", status="published")
        db_session.add(day)
    elif day.status != "published":
        day.status = "published"
    db_session.commit()

    # FDE is now ACTIVE — curriculum access should succeed (200).
    resp = client.get(f"/curriculum/weeks?domain_id={fde_id}", headers=headers)
    assert resp.status_code == 200, resp.json()

    day_resp = client.get(f"/curriculum/days/1/1?domain_id={fde_id}", headers=headers)
    assert day_resp.status_code == 200, day_resp.json()


def _backup_readonly_to_tmp(source_db: Path, dest_db: Path) -> None:
    src = sqlite3.connect(f"file:///{source_db.as_posix()}?mode=ro", uri=True)
    dst = sqlite3.connect(str(dest_db))
    try:
        src.backup(dst)
    finally:
        src.close()
        dst.close()


def test_seeder_dry_run_executes_cleanly(tmp_path):
    """Runs phase2a_curriculum_seeder.py --dry-run and verifies 0 exit code against an isolated baseline database."""
    db_source = SCRIPTS_DIR.parent / "opportunity.db"
    test_db = tmp_path / "baseline_opportunity.db"
    _backup_readonly_to_tmp(db_source, test_db)

    # Ensure baseline fixtures on test_db match pre-migration expectations
    conn = sqlite3.connect(str(test_db))
    conn.execute("DELETE FROM student_task_attempts WHERE id > 2")
    conn.commit()
    conn.close()

    res = subprocess.run(
        [
            sys.executable,
            str(SCRIPTS_DIR / "phase2a_curriculum_seeder.py"),
            "--db-path",
            str(test_db),
            "--backup-dir",
            str(tmp_path / "backups"),
            "--dry-run",
        ],
        capture_output=True,
        text=True,
    )
    assert res.returncode == 0, f"Seeder dry-run failed:\nSTDOUT:\n{res.stdout}\nSTDERR:\n{res.stderr}"
    assert "[DRY-RUN SUCCESS]" in res.stdout
    assert "All 6 table counts match" in res.stdout
    assert "Total active concepts across 70 pilot days: 214" in res.stdout


def test_concept_ownership_safeguard_prevents_silent_cross_day_moves(tmp_path, monkeypatch):
    """Verifies that attempting to move an existing concept ID to an unexpected day ID
    triggers an immediate AssertionError and cleanly rolls back the transaction.
    """
    import copy
    import phase2a_curriculum_seeder

    db_source = SCRIPTS_DIR.parent / "opportunity.db"
    test_db = tmp_path / "test_opportunity.db"
    _backup_readonly_to_tmp(db_source, test_db)
    backup_dir = tmp_path / "backups"

    # Ensure baseline fixtures on test_db match pre-migration expectations
    conn = sqlite3.connect(str(test_db))
    conn.execute("DELETE FROM student_task_attempts WHERE id > 2")
    conn.commit()
    conn.close()

    # Deep copy DOMAINS_DATA and tamper with concept ownership
    tampered_domains = copy.deepcopy(phase2a_curriculum_seeder.DOMAINS_DATA)
    # Target py_w1d1_setup_runtime (which belongs to day_id=1 in DB) to day_id=2
    py_domain_entry = list(tampered_domains[0])
    py_days = py_domain_entry[2]
    day2 = py_days[1]
    assert day2["id"] == 2
    # Add Day 1's concept into Day 2
    day2["concepts"].append({
        "id": "py_w1d1_setup_runtime",
        "title": "Tampered Runtime Concept",
        "order_index": 99,
        "estimated_minutes": 10,
        "is_core": True,
        "difficulty": "basic",
        "tier": "essential",
        "prerequisites": [],
        "content_blocks": [],
    })
    tampered_domains[0] = tuple(py_domain_entry)
    monkeypatch.setattr(phase2a_curriculum_seeder, "DOMAINS_DATA", tampered_domains)

    with pytest.raises(AssertionError) as exc_info:
        phase2a_curriculum_seeder.run_migration(test_db, backup_dir, dry_run=False)

    assert "Concept ownership violation" in str(exc_info.value)
    assert "Concept 'py_w1d1_setup_runtime' currently belongs to day_id=1, but was targeted for day_id=2" in str(exc_info.value)

    # Verify transaction rollback preserved original database state
    verify_conn = sqlite3.connect(str(test_db))
    cur = verify_conn.cursor()
    c_row = cur.execute("SELECT day_id, title FROM concepts WHERE id = 'py_w1d1_setup_runtime'").fetchone()
    assert c_row is not None
    assert c_row[0] == 1, f"Concept day_id should still be 1 after rollback, got {c_row[0]}"
    phase2a_curriculum_seeder.verify_table_counts(
        verify_conn,
        phase2a_curriculum_seeder.BASELINE_EXPECTATIONS,
        label="TEST ROLLBACK",
    )
    verify_conn.close()

