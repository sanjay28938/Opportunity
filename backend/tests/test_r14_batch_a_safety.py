"""R-14 Batch A Regression Tests:
A1 - Draft curriculum leakage enforcement across weeks, days, concepts, direct ID endpoints, roadmap assembly, and understanding APIs.
A2 - Zero-Quick-Check concept completion without fabricating CUI/mastery evidence.
A3 - Spreadsheet/Excel task safety (never routed to Python sandbox or falsely auto-graded).
"""

from unittest.mock import patch
from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.curriculum import (
    CurriculumWeek,
    CurriculumDay,
    Concept,
    QuickCheckQuestion,
    DayTask,
    TaskHint,
    StudentConceptProgress,
    StudentTaskAttempt,
)
from app.models.domain import Domain
from app.models.profile import Profile
from app.models.understanding import (
    ConceptUnderstandingRecord,
    UnderstandingAttemptHistory,
    SpacedReviewItem,
)
from app.models.user import User
from app.services import auth_service
from app.services.auto_grader_service import grade_task_submission
from app.services.curriculum_assembly_service import assemble_curriculum_roadmap
from app.services.curriculum_service import resolve_task_runtime_language


def _create_user_and_headers(
    db: Session,
    *,
    email: str,
    role: str = "student",
    domain_id: int = 2,
) -> tuple[User, dict[str, str]]:
    user = User(
        email=email,
        full_name=f"User {email}",
        hashed_password=auth_service.hash_password("SecurePassword123!"),
        role=role,
        college_id=1,
        is_active=True,
        consent_given=True,
    )
    db.add(user)
    db.flush()

    profile = Profile(
        user_id=user.id,
        college_name="Demo Institute of Technology",
        course="BCA",
        year_of_study=1,
        current_semester=1,
        degree_duration_years=3,
        hours_per_week=20,
        domain_id=domain_id,
        target_role="Developer",
        duration_months=6,
        onboarding_completed=True,
    )
    db.add(profile)
    db.commit()
    db.refresh(user)

    token = auth_service.create_access_token(str(user.id))
    return user, {"Authorization": f"Bearer {token}"}


# ============================================================================
# A1: DRAFT CURRICULUM LEAKAGE PROTECTIONS
# ============================================================================

def test_a1_publication_policy_enforced_across_weeks_days_concepts_and_direct_endpoints(
    client: TestClient,
    db_session: Session,
):
    """Verifies student endpoints strictly require published week + day (+ published concept)
    while preserving published W1 content, blocking draft/archived records on direct ID endpoints,
    and leaving admin authoring intact.
    """
    _, headers = _create_user_and_headers(db_session, email="a1_student@example.com", domain_id=2)
    _, admin_headers = _create_user_and_headers(db_session, email="a1_admin@example.com", role="head_admin", domain_id=2)

    # Published Week 1 + Published Day 1 (mixed concepts: 1 published, 1 draft, 1 archived)
    w_pub = CurriculumWeek(
        domain_id=2,
        week_number=1,
        title="Published Week 1",
        goal="Foundations",
        status="published",
    )
    # Published Week 2 containing ONLY a draft day (simulates D2/D3 W3-26 pattern)
    w_pub_with_draft_day = CurriculumWeek(
        domain_id=2,
        week_number=2,
        title="Published Week 2 With Draft Day",
        goal="Draft day inside published week",
        status="published",
    )
    # Draft Week 3 containing a published day & published concept (simulates unpublished parent week)
    w_draft = CurriculumWeek(
        domain_id=2,
        week_number=3,
        title="Draft Week 3",
        goal="Unpublished parent week",
        status="draft",
    )
    db_session.add_all([w_pub, w_pub_with_draft_day, w_draft])
    db_session.flush()

    d_pub = CurriculumDay(
        week_id=w_pub.id,
        day_number=1,
        title="Published Day 1",
        goal="Visible published day",
        estimated_minutes=120,
        status="published",
    )
    d_draft_in_pub_week = CurriculumDay(
        week_id=w_pub_with_draft_day.id,
        day_number=1,
        title="Draft Day Inside Published Week",
        goal="Must not leak to students",
        estimated_minutes=120,
        status="draft",
    )
    d_pub_in_draft_week = CurriculumDay(
        week_id=w_draft.id,
        day_number=1,
        title="Published Day Inside Draft Week",
        goal="Must not leak because parent week is draft",
        estimated_minutes=120,
        status="published",
    )
    db_session.add_all([d_pub, d_draft_in_pub_week, d_pub_in_draft_week])
    db_session.flush()

    c_pub = Concept(
        id="a1_pub_c1",
        day_id=d_pub.id,
        order_index=1,
        title="Published Concept",
        estimated_minutes=8,
        status="published",
        content_blocks=[{"type": "points", "items": [{"text": "Public concept"}]}],
    )
    c_draft_in_pub_day = Concept(
        id="a1_draft_c2",
        day_id=d_pub.id,
        order_index=2,
        title="Draft Concept Inside Published Day",
        estimated_minutes=8,
        status="draft",
        content_blocks=[{"type": "points", "items": [{"text": "Draft concept"}]}],
    )
    c_archived_in_pub_day = Concept(
        id="a1_arch_c3",
        day_id=d_pub.id,
        order_index=3,
        title="Archived Concept",
        estimated_minutes=8,
        status="archived",
        content_blocks=[{"type": "points", "items": [{"text": "Archived concept"}]}],
    )
    c_pub_in_draft_day = Concept(
        id="a1_pub_in_draft_day",
        day_id=d_draft_in_pub_week.id,
        order_index=1,
        title="Published Concept Under Draft Day",
        estimated_minutes=8,
        status="published",
        content_blocks=[{"type": "points", "items": [{"text": "Parent day draft"}]}],
    )
    c_pub_in_draft_week = Concept(
        id="a1_pub_in_draft_week",
        day_id=d_pub_in_draft_week.id,
        order_index=1,
        title="Published Concept Under Draft Week",
        estimated_minutes=8,
        status="published",
        content_blocks=[{"type": "points", "items": [{"text": "Parent week draft"}]}],
    )
    db_session.add_all([
        c_pub,
        c_draft_in_pub_day,
        c_archived_in_pub_day,
        c_pub_in_draft_day,
        c_pub_in_draft_week,
    ])
    db_session.flush()

    qc_pub = QuickCheckQuestion(
        concept_id=c_pub.id,
        question="Public QC?",
        options=["Yes", "No"],
        correct_option_index=0,
        explanation="Public",
        order_index=1,
    )
    qc_draft = QuickCheckQuestion(
        concept_id=c_draft_in_pub_day.id,
        question="Draft QC?",
        options=["Yes", "No"],
        correct_option_index=0,
        explanation="Draft",
        order_index=1,
    )
    qc_under_draft_day = QuickCheckQuestion(
        concept_id=c_pub_in_draft_day.id,
        question="QC Under Draft Day?",
        options=["Yes", "No"],
        correct_option_index=0,
        explanation="Draft Day",
        order_index=1,
    )
    db_session.add_all([qc_pub, qc_draft, qc_under_draft_day])

    task_pub = DayTask(
        day_id=d_pub.id,
        task_key="a1_task_pub",
        task_type="write_code",
        title="Public Task",
        statement="Print hi",
        requires_concepts=[c_pub.id],
        verification_criteria="hi",
        starter_code="print('hi')",
        expected_output="hi",
        reference_solution="print('hi')",
        order_index=1,
    )
    task_under_draft_day = DayTask(
        day_id=d_draft_in_pub_week.id,
        task_key="a1_task_draft_day",
        task_type="write_code",
        title="Task Under Draft Day",
        statement="Blocked",
        requires_concepts=[c_pub_in_draft_day.id],
        verification_criteria="hi",
        starter_code="print('hi')",
        expected_output="hi",
        reference_solution="print('hi')",
        order_index=1,
    )
    db_session.add_all([task_pub, task_under_draft_day])
    db_session.flush()
    db_session.add(TaskHint(task_id=task_under_draft_day.id, hint_level=1, content="Secret draft hint"))
    db_session.commit()

    # 1. GET /curriculum/weeks must expose ONLY Published Week 1 (with Published Day 1 & Published Concept 1)
    res_weeks = client.get("/curriculum/weeks?domain_id=2", headers=headers)
    assert res_weeks.status_code == 200
    weeks_json = res_weeks.json()
    assert [w["week_number"] for w in weeks_json] == [1]
    assert [d["day_number"] for d in weeks_json[0]["days"]] == [1]
    assert [c["id"] for c in weeks_json[0]["days"][0]["concepts"]] == [c_pub.id]

    # 2. GET /curriculum/days/1/1 shows published concept only (no draft/archived leak)
    res_day1 = client.get("/curriculum/days/1/1?domain_id=2", headers=headers)
    assert res_day1.status_code == 200
    assert [c["id"] for c in res_day1.json()["concepts"]] == [c_pub.id]

    # 3. Draft day inside published week (W2D1) & published day inside draft week (W3D1) return 404
    assert client.get("/curriculum/days/2/1?domain_id=2", headers=headers).status_code == 404
    assert client.get("/curriculum/days/3/1?domain_id=2", headers=headers).status_code == 404

    # 4. Direct ID endpoints block draft/archived concepts & concepts under draft days/weeks
    for blocked_cid in (c_draft_in_pub_day.id, c_archived_in_pub_day.id, c_pub_in_draft_day.id, c_pub_in_draft_week.id):
        assert client.post(f"/curriculum/concepts/{blocked_cid}/complete", headers=headers).status_code == 404
        assert (
            client.post(
                "/curriculum/understanding/evidence",
                json={"concept_id": blocked_cid, "attempt_type": "transfer", "score": 1.0, "passed": True},
                headers=headers,
            ).status_code
            == 404
        )
        assert client.get(f"/curriculum/understanding/pedagogy/{blocked_cid}", headers=headers).status_code == 404

    # 5. Direct ID quick checks on draft concept or draft day blocked
    for blocked_qc_id in (qc_draft.id, qc_under_draft_day.id):
        assert (
            client.post(
                f"/curriculum/quick-checks/{blocked_qc_id}/answer",
                json={"question_id": blocked_qc_id, "selected_option_index": 0},
                headers=headers,
            ).status_code
            == 404
        )

    # 6. Direct ID task & day reflection endpoints block draft day records
    assert (
        client.post(
            f"/curriculum/tasks/{task_under_draft_day.id}/hints/1",
            json={"target_hint_level": 1, "attempt_text": "x" * 35},
            headers=headers,
        ).status_code
        in (400, 404)
    )
    assert (
        client.post(
            f"/curriculum/tasks/{task_under_draft_day.id}/attempt",
            json={"attempt_text": "print('attempt')"},
            headers=headers,
        ).status_code
        == 404
    )
    assert (
        client.post(
            f"/curriculum/tasks/{task_under_draft_day.id}/run",
            json={"code": "print('hi')", "language": "python"},
            headers=headers,
        ).status_code
        == 404
    )
    assert (
        client.post(
            f"/curriculum/tasks/{task_under_draft_day.id}/grade",
            json={"code": "print('hi')", "language": "python"},
            headers=headers,
        ).status_code
        == 404
    )
    assert (
        client.post(
            f"/curriculum/days/{d_draft_in_pub_week.id}/reflection",
            json={"what_learned": "Draft", "what_confused": "None"},
            headers=headers,
        ).status_code
        == 404
    )

    # 7. Published quick check still grades cleanly
    assert (
        client.post(
            f"/curriculum/quick-checks/{qc_pub.id}/answer",
            json={"question_id": qc_pub.id, "selected_option_index": 0},
            headers=headers,
        ).status_code
        == 200
    )

    # 8. Roadmap assembly excludes draft days and draft concepts when allow_draft=False
    roadmap = assemble_curriculum_roadmap(
        db=db_session,
        domain_id=2,
        domain_name="Python Developer",
        starting_level="beginner",
        duration_months=3,
        allow_draft=False,
    )
    assert "Published Concept" in roadmap.phases[0].steps[0].key_topics
    assert "Draft Concept Inside Published Day" not in roadmap.phases[0].steps[0].key_topics
    assert "Draft Day Inside Published Week" not in roadmap.phases[1].steps[0].title

    # 9. Admin syllabus authoring access remains preserved for head_admin & denied to student
    res_admin = client.get("/admin/syllabus/domains", headers=admin_headers)
    assert res_admin.status_code == 200
    d2_summary = next(d for d in res_admin.json() if d["id"] == 2)
    assert d2_summary["total_weeks"] >= 3
    assert d2_summary["total_days"] >= 3
    assert d2_summary["total_concepts"] >= 5
    assert client.get("/admin/syllabus/domains", headers=headers).status_code == 403


def test_a1_all_domains_enrollable(client: TestClient, db_session: Session):
    """After the all-10 activation policy, domains 5 and 6 are student-accessible."""
    if not db_session.get(Domain, 5):
        db_session.add(Domain(id=5, name="Forward Deployed Engineer", description="Client-facing engineering track"))
    if not db_session.get(Domain, 6):
        db_session.add(Domain(id=6, name="Backend Developer", description="Backend engineering track"))
    db_session.commit()

    _, headers = _create_user_and_headers(db_session, email="a1_domain_guard@example.com", domain_id=2)

    # Seed minimal published week/day rows for the newly active domain in the isolated DB.
    from app.models.curriculum import CurriculumDay, CurriculumWeek
    wk = CurriculumWeek(domain_id=5, week_number=1, title="FDE Week 1", goal="Foundations", status="published")
    db_session.add(wk)
    db_session.flush()
    db_session.add(CurriculumDay(week_id=wk.id, day_number=1, title="FDE Day 1", goal="Foundations", status="published"))
    db_session.commit()

    assert client.get("/curriculum/weeks?domain_id=5", headers=headers).status_code == 200
    assert client.get("/curriculum/weeks?domain_id=6", headers=headers).status_code == 200
    assert client.get("/curriculum/days/1/1?domain_id=5", headers=headers).status_code == 200


# ============================================================================
# A2: ZERO-QUICK-CHECK COMPLETION WITHOUT FAKE CUI/MASTERY
# ============================================================================

def test_a2_zero_qc_concept_completes_progress_without_fake_cui_or_spaced_review(
    client: TestClient,
    db_session: Session,
):
    """Completing a 0-QC published concept via /complete updates StudentConceptProgress cleanly
    and creates ZERO ConceptUnderstandingRecord, UnderstandingAttemptHistory, or SpacedReviewItem rows.
    """
    user, headers = _create_user_and_headers(db_session, email="a2_student@example.com", domain_id=1)

    wk = CurriculumWeek(domain_id=1, week_number=2, title="Java W2", goal="OOP", status="published")
    db_session.add(wk)
    db_session.flush()
    dy = CurriculumDay(week_id=wk.id, day_number=1, title="OOP Classes", goal="Classes", estimated_minutes=120, status="published")
    db_session.add(dy)
    db_session.flush()
    c_zero_qc = Concept(
        id="a2_zero_qc_concept",
        day_id=dy.id,
        order_index=1,
        title="Classes & Constructors (No QC)",
        estimated_minutes=10,
        status="published",
        content_blocks=[{"type": "points", "items": [{"text": "Constructors initialize state."}]}],
    )
    db_session.add(c_zero_qc)
    db_session.commit()

    res_day = client.get("/curriculum/days/2/1?domain_id=1", headers=headers)
    assert res_day.status_code == 200
    assert res_day.json()["concepts"][0]["quick_checks"] == []

    res_complete = client.post(f"/curriculum/concepts/{c_zero_qc.id}/complete", headers=headers)
    assert res_complete.status_code == 200
    assert res_complete.json()["status"] == "completed"

    prog = db_session.execute(
        select(StudentConceptProgress).where(
            StudentConceptProgress.user_id == user.id,
            StudentConceptProgress.concept_id == c_zero_qc.id,
        )
    ).scalar_one()
    assert prog.status == "completed"

    # Zero fabricated CUI / assessment evidence
    cui_rec = db_session.execute(
        select(ConceptUnderstandingRecord).where(
            ConceptUnderstandingRecord.user_id == user.id,
            ConceptUnderstandingRecord.concept_id == c_zero_qc.id,
        )
    ).scalar_one_or_none()
    attempts = db_session.execute(
        select(UnderstandingAttemptHistory).where(
            UnderstandingAttemptHistory.user_id == user.id,
            UnderstandingAttemptHistory.concept_id == c_zero_qc.id,
        )
    ).scalars().all()
    reviews = db_session.execute(
        select(SpacedReviewItem).where(
            SpacedReviewItem.user_id == user.id,
            SpacedReviewItem.concept_id == c_zero_qc.id,
        )
    ).scalars().all()

    assert cui_rec is None
    assert attempts == []
    assert reviews == []


# ============================================================================
# A3: SPREADSHEET / EXCEL TASK SAFETY
# ============================================================================

def test_a3_spreadsheet_task_resolution_and_non_execution(client: TestClient, db_session: Session):
    """Verifies spreadsheet_analysis tasks resolve to 'spreadsheet', are never routed to Python
    execution on /run or /grade, do not fabricate passing grades/CUI, and allow guided attempt submit.
    Meanwhile Python/SQL/Java tasks keep exact runtime labels.
    """
    user, headers = _create_user_and_headers(db_session, email="a3_analyst@example.com", domain_id=4)

    assert (
        resolve_task_runtime_language(
            task_key="task_d4_w1d2",
            task_type="spreadsheet_analysis",
            starter_code="# TODO: Type your Excel formulas starting with '=':\n# E2: =",
            domain_id=4,
        )
        == "spreadsheet"
    )
    assert resolve_task_runtime_language("d1_w1d1_t1", "write_code", "public class Main {}", 1) == "java"
    assert resolve_task_runtime_language("py_w1d1_t1", "write_code", "def solve(): return 1", 2) == "python"
    assert resolve_task_runtime_language("task_d4_w1d4", "sql_query", "SELECT * FROM sales;", 4) == "sql"

    wk = CurriculumWeek(domain_id=4, week_number=1, title="Analyst W1", goal="Formulas", status="published")
    db_session.add(wk)
    db_session.flush()
    dy = CurriculumDay(week_id=wk.id, day_number=2, title="Excel Commission", goal="IF/AND/OR", estimated_minutes=120, status="published")
    db_session.add(dy)
    db_session.flush()
    concept = Concept(
        id="a3_excel_concept",
        day_id=dy.id,
        order_index=1,
        title="Tiered Logical Formulas",
        estimated_minutes=10,
        status="published",
        content_blocks=[{"type": "points", "items": [{"text": "Use nested IF formulas."}]}],
    )
    db_session.add(concept)
    db_session.flush()

    spreadsheet_task = DayTask(
        day_id=dy.id,
        task_key="task_d4_w1d2_a3",
        task_type="spreadsheet_analysis",
        title="Spreadsheet Tiered Commission",
        statement="Write Excel formulas starting with '='.",
        requires_concepts=[concept.id],
        verification_criteria="Valid IF/AND/OR Excel formulas.",
        starter_code="# TODO: Type your Excel formulas below starting with '=':\n# E2:",
        expected_output="E2: =IF(B2>100000, 0.12, 0.05)",
        reference_solution="E2: =IF(B2>100000, 0.12, IF(B2>50000, 0.08, 0.05))",
        order_index=1,
    )
    db_session.add(spreadsheet_task)
    db_session.commit()

    # 1. GET day detail exposes language='spreadsheet'
    day_res = client.get("/curriculum/days/1/2?domain_id=4", headers=headers)
    assert day_res.status_code == 200
    assert day_res.json()["tasks"][0]["language"] == "spreadsheet"

    # 2. Direct auto-grader service call refuses fake pass/execution
    direct_grade = grade_task_submission(spreadsheet_task, "=IF(A1>1, 10, 20)", language="python")
    assert direct_grade["status"] == "unsupported"
    assert direct_grade["passed"] is False
    assert direct_grade["score"] == 0.0

    # 3. /run NEVER invokes run_sandboxed_code even if client submits language='python'
    with patch("app.services.curriculum_service.run_sandboxed_code") as mock_runner:
        run_res = client.post(
            f"/curriculum/tasks/{spreadsheet_task.id}/run",
            json={"code": "=IF(B2>100000, 0.12, 0.05)", "language": "python"},
            headers=headers,
        )
        mock_runner.assert_not_called()
    assert run_res.status_code == 200
    assert run_res.json()["status"] == "unsupported"

    # 4. /grade NEVER runs Python and NEVER marks passed=True or emits CUI
    with patch("app.services.auto_grader_service.run_sandboxed_code") as mock_grader_runner:
        grade_res = client.post(
            f"/curriculum/tasks/{spreadsheet_task.id}/grade",
            json={"code": "=IF(B2>100000, 0.12, 0.05)", "language": "python"},
            headers=headers,
        )
        mock_grader_runner.assert_not_called()
    assert grade_res.status_code == 200
    gdata = grade_res.json()
    assert gdata["status"] == "unsupported"
    assert gdata["passed"] is False
    assert gdata["score"] == 0.0

    cui_after_grade = db_session.execute(
        select(ConceptUnderstandingRecord).where(
            ConceptUnderstandingRecord.user_id == user.id,
            ConceptUnderstandingRecord.concept_id == concept.id,
        )
    ).scalar_one_or_none()
    assert cui_after_grade is None

    # 5. Guided manual attempt submission preserves draft and reveals reference formulas cleanly
    attempt_res = client.post(
        f"/curriculum/tasks/{spreadsheet_task.id}/attempt",
        json={"attempt_text": "E2: =IF(B2>100000, 0.12, IF(B2>50000, 0.08, 0.05))"},
        headers=headers,
    )
    assert attempt_res.status_code == 200
    adata = attempt_res.json()
    assert adata["is_submitted"] is True
    assert "=IF(B2>100000" in adata["reference_solution"]
