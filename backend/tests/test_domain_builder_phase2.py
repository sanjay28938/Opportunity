"""Unit and integration tests for Domain Builder Phase 2: Batch Generation & Quality Validation.

Tests:
1. Short lesson 10-part synthesis + collapsed Go Deeper section.
2. Tier variations (essential vs standard vs deep).
3. Visual diagram toggle (visual_needed=True vs False).
4. Automatic post-generation checks (required fields, zero URLs, reading time 8-12m, visual uniqueness, code execution flag).
5. Background batch generation job lifecycle (start, progress, completion, DB persistence of DayTask hints and QuickChecks).
6. Job controls: pause, resume, cancel.
7. Multi-week confirmation guardrail (>1 week requires confirmed_multi_week=True).
8. Individual concept regeneration and quality check report.
9. Head Admin RBAC permissions and audit log emissions.
"""

import time
import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session
from sqlalchemy import select

from app.models.user import User
from app.models.domain import Domain, Skill
from app.models.curriculum import (
    CurriculumWeek,
    CurriculumDay,
    Concept,
    QuickCheckQuestion,
    DayTask,
    TaskHint,
)
from app.models.audit_log import AuditLog
from app.services.auth_service import hash_password, create_access_token
from app.services.batch_synthesis_service import (
    synthesize_concept_content,
    validate_concept_quality,
    estimate_generation_scope,
    validate_existing_concept,
    regenerate_single_concept,
    batch_manager,
    scan_for_urls,
    count_words,
)
from tests.conftest import TestingSessionLocal


@pytest.fixture(autouse=True)
def configure_batch_manager_db():
    from app.database import get_db
    from app.main import app

    def override_get_db():
        with TestingSessionLocal() as session:
            yield session

    app.dependency_overrides[get_db] = override_get_db
    batch_manager.session_factory = TestingSessionLocal
    yield
    # Safely signal and terminate any lingering batch threads before next test
    for job_id, event in list(batch_manager.cancel_events.items()):
        event.set()
    for job_id, event in list(batch_manager.pause_events.items()):
        event.set()
    for job_id, thread in list(batch_manager.threads.items()):
        if thread.is_alive():
            thread.join(timeout=3.0)
    batch_manager.domain_active_jobs.clear()
    batch_manager.session_factory = TestingSessionLocal
    app.dependency_overrides.pop(get_db, None)


@pytest.fixture
def head_admin_user() -> User:
    with TestingSessionLocal() as session:
        user = session.execute(select(User).where(User.email == "headadmin.phase2@test.com")).scalar()
        if not user:
            user = User(
                email="headadmin.phase2@test.com",
                full_name="Head Admin Phase 2 Test",
                hashed_password=hash_password("AdminPass123!"),
                role="head_admin",
                consent_given=True,
                must_change_password=False,
            )
            session.add(user)
            session.commit()
            session.refresh(user)
        return user


@pytest.fixture
def student_user() -> User:
    with TestingSessionLocal() as session:
        user = session.execute(select(User).where(User.email == "student.phase2@test.com")).scalar()
        if not user:
            user = User(
                email="student.phase2@test.com",
                full_name="Student Phase 2 Test",
                hashed_password=hash_password("StudentPass123!"),
                role="student",
                consent_given=True,
                must_change_password=False,
            )
            session.add(user)
            session.commit()
            session.refresh(user)
        return user


@pytest.fixture
def domain_with_stubs():
    """Creates a domain with 2 weeks, each having days and stubs needing content."""
    # Pre-clean test records
    with TestingSessionLocal() as session:
        session.query(TaskHint).delete(synchronize_session=False)
        session.query(DayTask).delete(synchronize_session=False)
        session.query(QuickCheckQuestion).delete(synchronize_session=False)
        session.query(Concept).delete(synchronize_session=False)
        session.query(CurriculumDay).delete(synchronize_session=False)
        session.query(CurriculumWeek).delete(synchronize_session=False)
        session.query(Skill).delete(synchronize_session=False)
        session.query(Domain).filter(Domain.id > 4).delete(synchronize_session=False)
        session.commit()

        domain = Domain(
            name="Distributed Systems Architecture",
            description="Comprehensive backend distributed systems curriculum",
        )
        session.add(domain)
        session.flush()

        for skill in ["Go", "Raft", "gRPC"]:
            session.add(Skill(domain_id=domain.id, name=skill, is_core=True))

        # Week 1
        w1 = CurriculumWeek(
            domain_id=domain.id,
            week_number=1,
            title="Consensus Fundamentals",
            goal="Master consensus algorithms.",
            status="published",
        )
        session.add(w1)
        session.flush()

        d1 = CurriculumDay(
            week_id=w1.id,
            day_number=1,
            title="Leader Election",
            goal="Understand leader election mechanics.",
            day_type="learn",
            estimated_minutes=120,
            status="published",
        )
        session.add(d1)
        session.flush()

        c1 = Concept(
            id="c_phase2_leader_election",
            day_id=d1.id,
            title="Raft Leader Election and Heartbeats",
            order_index=1,
            status="needs_content",
            tier="essential",
            visual_needed=True,
        )
        c2 = Concept(
            id="c_phase2_log_replication",
            day_id=d1.id,
            title="Log Replication and Commit Index",
            order_index=2,
            status="needs_content",
            tier="standard",
            visual_needed=False,
        )
        session.add_all([c1, c2])

        # Week 2
        w2 = CurriculumWeek(
            domain_id=domain.id,
            week_number=2,
            title="State Machine Replication",
            goal="Apply consensus to state machines.",
            status="published",
        )
        session.add(w2)
        session.flush()

        d2 = CurriculumDay(
            week_id=w2.id,
            day_number=1,
            title="Snapshotting & Compaction",
            goal="Log compaction and cluster snapshots.",
            day_type="learn",
            estimated_minutes=120,
            status="published",
        )
        session.add(d2)
        session.flush()

        c3 = Concept(
            id="c_phase2_snapshotting",
            day_id=d2.id,
            title="Distributed Log Compaction and Snapshotting",
            order_index=1,
            status="needs_content",
            tier="deep",
            visual_needed=True,
        )
        session.add(c3)

        session.commit()
        domain_id = domain.id

    with TestingSessionLocal() as session:
        yield session.get(Domain, domain_id)

    # Cancel & join any running worker thread before wiping DB
    job_id = batch_manager.domain_active_jobs.pop(domain_id, None)
    if job_id:
        if job_id in batch_manager.cancel_events:
            batch_manager.cancel_events[job_id].set()
        if job_id in batch_manager.pause_events:
            batch_manager.pause_events[job_id].set()
        t = batch_manager.threads.get(job_id)
        if t and t.is_alive():
            t.join(timeout=3.0)

    with TestingSessionLocal() as session:
        session.query(TaskHint).delete(synchronize_session=False)
        session.query(DayTask).delete(synchronize_session=False)
        session.query(QuickCheckQuestion).delete(synchronize_session=False)
        session.query(Concept).delete(synchronize_session=False)
        session.query(CurriculumDay).delete(synchronize_session=False)
        session.query(CurriculumWeek).delete(synchronize_session=False)
        session.query(Skill).delete(synchronize_session=False)
        session.query(Domain).filter(Domain.id > 4).delete(synchronize_session=False)
        session.commit()


# -------------------------------------------------------------------------
# 1. Content Synthesis Structure & Go Deeper Verification
# -------------------------------------------------------------------------

def test_synthesize_concept_content_10_parts():
    """Validates that synthesized content conforms to the 10-minute short lesson format

    with collapsed Go Deeper material, exactly 2 practice drills with 3 hints each,
    and 3 quick check questions.
    """
    blocks, qcs, drills, report = synthesize_concept_content(
        concept_title="Database Indexing and B+ Trees",
        domain_name="Distributed Systems",
        tier="essential",
        visual_needed=True,
    )

    # 1. Quality report passed
    assert report["passed"] is True
    assert len(report["errors"]) == 0
    assert 6.0 <= report["reading_time_minutes"] <= 16.0
    assert report["checks"]["required_fields"] is True
    assert report["checks"]["no_urls"] is True
    assert report["checks"]["reading_time"] is True
    assert report["checks"]["visual_unique"] is True
    assert report["checks"]["code_blocks_flagged"] is True

    # 2. Block types verification
    block_types = [b.get("type") for b in blocks]
    assert "theory_deep_dive" in block_types
    assert "points" in block_types
    assert "example" in block_types
    assert "worked_problem" in block_types
    assert "takeaway" in block_types
    assert "common_mistakes" in block_types
    assert "practice_problems" in block_types
    assert "visual" in block_types

    # 3. Exactly 2-3 code examples with expected output
    examples = [b for b in blocks if b.get("type") == "example"]
    assert 2 <= len(examples) <= 3
    for ex in examples:
        assert "code" in ex
        assert "expected_output" in ex
        assert ex.get("needs_execution_check") is True

    # 4. Deep Dive (Go Deeper) content verification
    deep_dive = next(b for b in blocks if b.get("type") == "theory_deep_dive")
    assert "paragraphs" in deep_dive
    assert len(deep_dive["paragraphs"]) >= 2
    assert "analogy" in deep_dive
    assert "mechanics" in deep_dive
    assert "tradeoffs_matrix" in deep_dive
    assert "failure_modes" in deep_dive
    assert "interview_qa" in deep_dive
    assert len(deep_dive["interview_qa"]) >= 2

    # 5. Exactly 2 practice tasks, each with 3 hints
    assert len(drills) == 2
    for drill in drills:
        assert "task_type" in drill
        assert "title" in drill
        assert "statement" in drill
        assert "starter_code" in drill
        assert "expected_output" in drill
        assert "verification_criteria" in drill
        assert "reference_solution" in drill
        hints = drill.get("hints", [])
        assert len(hints) == 3
        levels = [h["hint_level"] for h in hints]
        assert levels == [1, 2, 3]

    # 6. Exactly 3 quick check questions
    assert len(qcs) == 3
    for qc in qcs:
        assert "question" in qc
        assert len(qc["options"]) == 4
        assert 0 <= qc["correct_option_index"] < 4
        assert len(qc["explanation"]) > 10


# -------------------------------------------------------------------------
# 2. Tier Variations Verification
# -------------------------------------------------------------------------

def test_tier_variations():
    """Verifies that essential, standard, and deep tiers produce tailored depth."""
    blocks_essential, _, _, _ = synthesize_concept_content(
        concept_title="Mutex Locks",
        domain_name="Systems Engineering",
        tier="essential",
        visual_needed=True,
    )
    blocks_deep, _, _, _ = synthesize_concept_content(
        concept_title="Mutex Locks",
        domain_name="Systems Engineering",
        tier="deep",
        visual_needed=True,
    )

    dd_essential = next(b for b in blocks_essential if b.get("type") == "theory_deep_dive")
    dd_deep = next(b for b in blocks_deep if b.get("type") == "theory_deep_dive")

    # Deep tier contains formal foundations and distributed edge mechanics
    assert "formal_foundations" in dd_deep or "invariants" in str(dd_deep).lower()
    assert count_words(str(dd_deep)) >= count_words(str(dd_essential))


# -------------------------------------------------------------------------
# 3. Visual Diagram Toggle
# -------------------------------------------------------------------------

def test_visual_needed_toggle():
    """Verifies visual block is generated when visual_needed is True, and omitted when False."""
    blocks_with_vis, _, _, report_with = synthesize_concept_content(
        concept_title="Binary Search Trees",
        domain_name="Computer Science",
        tier="essential",
        visual_needed=True,
    )
    vis_blocks = [b for b in blocks_with_vis if b.get("type") == "visual"]
    assert len(vis_blocks) == 1
    assert "diagram" in vis_blocks[0] or vis_blocks[0].get("diagram_type") == "mermaid"
    assert report_with["visual_hash"] is not None

    blocks_no_vis, _, _, report_no = synthesize_concept_content(
        concept_title="Binary Search Trees",
        domain_name="Computer Science",
        tier="essential",
        visual_needed=False,
    )
    vis_blocks_no = [b for b in blocks_no_vis if b.get("type") == "visual"]
    assert len(vis_blocks_no) == 0
    assert report_no["visual_hash"] is None
    assert report_no["checks"]["visual_unique"] is True


# -------------------------------------------------------------------------
# 4. Quality Validation Checks (Failure Modes)
# -------------------------------------------------------------------------

def test_quality_validation_checks():
    """Verifies the 5 automated post-generation checks and error reporting."""
    # 1. URL detection
    assert len(scan_for_urls("Visit https://google.com for more info")) == 1
    assert len(scan_for_urls({"nested": ["See www.example.org"]})) == 1
    assert len(scan_for_urls("No external links here, self-contained lesson.")) == 0

    # 2. Check failure on URL presence
    bad_blocks = [
        {"type": "definition", "text": "A closure is a function. See https://developer.mozilla.org"},
        {"type": "subpoints", "points": ["Point 1"]},
        {"type": "example", "code": "print('hello')", "expected_output": "hello", "needs_execution_check": True},
        {"type": "example", "code": "print('world')", "expected_output": "world", "needs_execution_check": True},
        {"type": "worked_problem", "statement": "Fix the bug", "solution": "Done"},
        {"type": "takeaway", "points": ["Takeaway 1"]},
        {"type": "common_mistakes", "mistakes": [{"mistake": "None", "fix": "None"}]},
        {"type": "theory_deep_dive", "paragraphs": ["P1", "P2"]},
    ]
    report = validate_concept_quality(
        concept_title="Closures",
        content_blocks=bad_blocks,
        visual_needed=False,
    )
    assert report["passed"] is False
    assert report["checks"]["no_urls"] is False
    assert any("External URLs detected" in err for err in report["errors"])

    # 3. Check failure on missing required fields
    incomplete_blocks = [
        {"type": "definition", "text": "Just a definition without examples or exercises."}
    ]
    report_incomplete = validate_concept_quality(
        concept_title="Incomplete Concept",
        content_blocks=incomplete_blocks,
        visual_needed=False,
    )
    assert report_incomplete["passed"] is False
    assert report_incomplete["checks"]["required_fields"] is False
    assert any("Missing" in err or "Expected" in err for err in report_incomplete["errors"])

    # 4. Visual duplicate detection across domain
    import hashlib
    dup_diagram = "graph TD; A-->B;"
    dup_hash = hashlib.sha256(dup_diagram.encode("utf-8")).hexdigest()
    seen_hashes = {dup_hash}
    blocks_dup = [
        {"type": "definition", "text": "Valid definition text " * 50},
        {"type": "subpoints", "points": ["Point 1", "Point 2"]},
        {"type": "example", "code": "x = 1", "expected_output": "1", "needs_execution_check": True},
        {"type": "example", "code": "x = 2", "expected_output": "2", "needs_execution_check": True},
        {"type": "visual", "diagram": dup_diagram, "diagram_type": "mermaid"},
        {"type": "worked_problem", "statement": "A" * 100, "solution": "B" * 100},
        {"type": "takeaway", "points": ["T1", "T2"]},
        {"type": "common_mistakes", "mistakes": [{"mistake": "M", "fix": "F"}]},
        {"type": "theory_deep_dive", "paragraphs": ["P1 " * 100, "P2 " * 100]},
    ]
    report_dup = validate_concept_quality(
        concept_title="Duplicate Diagram Test",
        content_blocks=blocks_dup,
        visual_needed=True,
        existing_visual_hashes=seen_hashes,
    )
    assert report_dup["passed"] is False
    assert report_dup["checks"]["visual_unique"] is False
    assert any("Visual diagram duplicate detected" in err for err in report_dup["errors"])


def test_quality_validation_modular_blocks():
    """Verifies that non-code / conceptual topics with only notes & subpoints pass quality validation."""
    conceptual_blocks = [
        {
            "type": "theory_deep_dive",
            "paragraphs": [
                "Learning objectives define the core cognitive outcomes and skills expected upon completing this module.",
                "Engineers must understand client interaction boundaries, deployment expectations, and team workflows.",
            ],
            "mechanics": [
                "Identify client stakeholders and capture technical constraints.",
                "Map architectural requirements to delivery roadmaps.",
            ],
        },
        {
            "type": "takeaway",
            "items": ["Clear learning outcomes reduce ambiguity and establish measurable milestones."],
        },
    ]

    report = validate_concept_quality(
        concept_title="Learning objectives",
        content_blocks=conceptual_blocks,
        visual_needed=False,
    )

    assert report["passed"] is True, f"Validation failed: {report['errors']}"
    assert report["checks"]["required_fields"] is True
    assert report["checks"]["no_urls"] is True
    assert report["checks"]["visual_appropriate"] is True
    assert len(report["errors"]) == 0


def test_quality_validation_multiple_blocks_of_same_type():
    """Verifies that concepts with multiple blocks of the same type (e.g. multiple code blocks, multiple notes blocks, multiple diagrams) pass validation."""
    multi_blocks = [
        {
            "type": "theory_deep_dive",
            "title": "Introduction to Async Processing",
            "paragraphs": ["Async processing offloads long-running IO tasks from the main thread."],
        },
        {
            "type": "example",
            "title": "Basic Promise Pattern",
            "code": "const fetchUserData = async (id) => await api.get(`/users/${id}`);",
            "output": "{ id: 1, name: 'Alice' }",
            "needs_execution_check": True,
        },
        {
            "type": "theory_deep_dive",
            "title": "Concurrency Pitfalls",
            "paragraphs": ["Race conditions occur when shared mutable state is accessed without synchronisation."],
            "mechanics": ["Isolate mutable state per worker", "Use mutexes or atomic counters"],
        },
        {
            "type": "example",
            "title": "Concurrency Safe Mutex",
            "code": "const mutex = new Mutex(); await mutex.runExclusive(async () => counter++);",
            "output": "counter: 1",
            "needs_execution_check": True,
        },
        {
            "type": "example",
            "title": "Retry with Exponential Backoff",
            "code": "const res = await retryWithBackoff(() => fetchService(), 3);",
            "output": "success",
            "needs_execution_check": True,
        },
        {
            "type": "visual",
            "caption": "Promise Event Loop Flow",
            "diagram": "graph TD\n  CallStack --> WebAPI\n  WebAPI --> CallbackQueue",
        },
        {
            "type": "visual",
            "caption": "Mutex Lock Progression",
            "diagram": "graph LR\n  Worker1 --> Lock[Mutex]\n  Worker2 -. Wait .-> Lock",
        },
        {
            "type": "takeaway",
            "title": "Key Rule 1",
            "items": ["Never share uncoordinated mutable state across async threads."],
        },
        {
            "type": "takeaway",
            "title": "Key Rule 2",
            "items": ["Always attach error handlers or try/catch around async promises."],
        },
    ]

    report = validate_concept_quality(
        concept_title="Async IO and Concurrency",
        content_blocks=multi_blocks,
        visual_needed=True,
    )

    assert report["passed"] is True, f"Validation failed: {report['errors']}"
    assert report["checks"]["required_fields"] is True
    assert report["checks"]["no_urls"] is True
    assert report["checks"]["visual_appropriate"] is True
    assert report["checks"]["code_blocks_flagged"] is True
    assert len(report["errors"]) == 0


# -------------------------------------------------------------------------
# 5. Background Batch Manager Lifecycle & DB Persistence
# -------------------------------------------------------------------------

def test_batch_manager_start_and_status(
    domain_with_stubs: Domain,
    head_admin_user: User,
):
    """Tests starting a batch job for a single week, waiting for mock completion,

    and verifying DB updates (concept content, QuickCheckQuestion, DayTask, TaskHint).
    """
    with TestingSessionLocal() as session:
        w1 = session.execute(
            select(CurriculumWeek).where(CurriculumWeek.domain_id == domain_with_stubs.id, CurriculumWeek.week_number == 1)
        ).scalar_one()
        w1_id = w1.id

    # 1. Start generation for Week 1 (2 concepts)
    job = batch_manager.start_batch_job(
        domain_id=domain_with_stubs.id,
        scope="week",
        week_id=w1_id,
        confirmed_multi_week=False,
        actor_user=head_admin_user,
    )

    assert job["domain_id"] == domain_with_stubs.id
    assert job["scope"] == "week"
    assert job["total_items"] == 2
    assert job["status"] in {"running", "completed"}

    # 2. Wait up to 5 seconds for background thread in mock mode
    max_wait = 5.0
    start_t = time.time()
    while time.time() - start_t < max_wait:
        status_data = batch_manager.get_job_status(domain_with_stubs.id)
        if status_data and status_data["status"] == "completed":
            break
        time.sleep(0.1)

    final_status = batch_manager.get_job_status(domain_with_stubs.id)
    assert final_status is not None
    assert final_status["status"] == "completed"
    assert final_status["completed_items"] == 2
    assert final_status["failed_items"] == 0
    assert final_status["progress_pct"] == 100.0

    # 3. Verify DB persistence
    with TestingSessionLocal() as session:
        c1 = session.get(Concept, "c_phase2_leader_election")
        assert c1.status == "drafted"
        assert c1.content_blocks is not None
        assert len(c1.content_blocks) > 0

        # Quick checks persisted in DB
        qcs = session.execute(
            select(QuickCheckQuestion).where(QuickCheckQuestion.concept_id == c1.id)
        ).scalars().all()
        assert len(qcs) == 3

        # Day tasks & hints persisted in DB
        tasks = session.execute(
            select(DayTask).where(DayTask.day_id == c1.day_id)
        ).scalars().all()
        assert len(tasks) >= 2
        for t in tasks:
            hints = session.execute(
                select(TaskHint).where(TaskHint.task_id == t.id)
            ).scalars().all()
            assert len(hints) == 3

        # 4. Verify audit log entry
        audit_entry = session.execute(
            select(AuditLog).where(
                AuditLog.action == "batch_generation_start",
                AuditLog.actor_user_id == head_admin_user.id,
            )
        ).scalar()
        assert audit_entry is not None


# -------------------------------------------------------------------------
# 6. Job Controls: Pause, Resume, and Cancel
# -------------------------------------------------------------------------

def test_batch_manager_pause_resume_cancel(
    domain_with_stubs: Domain,
    head_admin_user: User,
):
    """Tests pausing, resuming, and cancelling a batch generation job."""
    # Ensure fresh job ID by clearing active
    batch_manager.domain_active_jobs.pop(domain_with_stubs.id, None)

    # Start generation for the whole domain
    job = batch_manager.start_batch_job(
        domain_id=domain_with_stubs.id,
        scope="domain",
        confirmed_multi_week=True,
        actor_user=head_admin_user,
    )

    try:
        # Allow worker thread to initialize targets before pausing
        time.sleep(0.05)

        # Pause
        try:
            paused_job = batch_manager.pause_batch_job(domain_id=domain_with_stubs.id, actor_user=head_admin_user)
            assert paused_job["status"] in {"paused", "completed"}
        except ValueError as err:
            assert "Cannot pause job in status 'completed'" in str(err)
            paused_job = {"status": "completed"}

        if paused_job["status"] == "paused":
            # Allow worker thread to park on pause_event so no active SQLite cursor remains
            time.sleep(0.05)

            # Resume
            resumed_job = batch_manager.resume_batch_job(domain_id=domain_with_stubs.id, actor_user=head_admin_user)
            assert resumed_job["status"] in {"running", "completed"}

            # Cancel
            if resumed_job["status"] == "running":
                try:
                    cancelled_job = batch_manager.cancel_batch_job(domain_id=domain_with_stubs.id, actor_user=head_admin_user)
                    assert cancelled_job["status"] == "cancelled"
                except ValueError as err:
                    assert "Cannot cancel job in status 'completed'" in str(err)
    finally:
        cancel_event = batch_manager.cancel_events.get(job["job_id"])
        if cancel_event:
            cancel_event.set()
        pause_event = batch_manager.pause_events.get(job["job_id"])
        if pause_event:
            pause_event.set()
        t = batch_manager.threads.get(job["job_id"])
        if t and t.is_alive():
            t.join(timeout=5.0)


# -------------------------------------------------------------------------
# 7. Multi-Week Confirmation Guardrail
# -------------------------------------------------------------------------

def test_multi_week_confirmation_guardrail(
    domain_with_stubs: Domain,
    head_admin_user: User,
):
    """Verifies that starting a batch job spanning >1 week without confirmation raises ValueError."""
    # Reset any previous active job
    batch_manager.domain_active_jobs.pop(domain_with_stubs.id, None)

    # Reset concepts to needs_content
    with TestingSessionLocal() as session:
        for cid in ["c_phase2_leader_election", "c_phase2_log_replication", "c_phase2_snapshotting"]:
            c = session.get(Concept, cid)
            if c:
                c.status = "needs_content"
        session.commit()

        # Estimation check
        est = estimate_generation_scope(db=session, domain_id=domain_with_stubs.id, scope="domain")
        assert est["weeks_count"] == 2
        assert est["requires_multi_week_confirmation"] is True

    # Starting without confirmation must fail
    with pytest.raises(ValueError) as exc_info:
        batch_manager.start_batch_job(
            domain_id=domain_with_stubs.id,
            scope="domain",
            confirmed_multi_week=False,
            actor_user=head_admin_user,
        )
    assert "Confirmation is strictly required for multi-week generation" in str(exc_info.value)

    # Starting with confirmation succeeds
    job = batch_manager.start_batch_job(
        domain_id=domain_with_stubs.id,
        scope="domain",
        confirmed_multi_week=True,
        actor_user=head_admin_user,
    )
    assert job["status"] in {"running", "completed"}

    # Signal cancellation and join so the thread does not leak into subsequent tests
    cancel_event = batch_manager.cancel_events.get(job["job_id"])
    if cancel_event:
        cancel_event.set()
    pause_event = batch_manager.pause_events.get(job["job_id"])
    if pause_event:
        pause_event.set()
    t = batch_manager.threads.get(job["job_id"])
    if t and t.is_alive():
        t.join(timeout=5.0)


# -------------------------------------------------------------------------
# 8. Individual Concept Validation and Regeneration
# -------------------------------------------------------------------------

def test_individual_concept_regeneration(
    domain_with_stubs: Domain,
    head_admin_user: User,
):
    """Tests individually validating and regenerating a single concept."""
    # 1. Validate empty concept
    with TestingSessionLocal() as session:
        c = session.get(Concept, "c_phase2_snapshotting")
        c.status = "needs_content"
        c.content_blocks = None
        session.commit()

        report_empty = validate_existing_concept(db=session, concept_id=c.id)
        assert report_empty["passed"] is False
        assert report_empty["status"] == "needs_content"
        assert "Concept has not been drafted yet" in report_empty["errors"][0]

    # 2. Regenerate single concept
    with TestingSessionLocal() as session:
        report_regen = regenerate_single_concept(
            db=session,
            concept_id="c_phase2_snapshotting",
            actor_user=head_admin_user,
        )
        assert report_regen["passed"] is True
        assert report_regen["status"] == "drafted"
        assert len(report_regen["errors"]) == 0

    # 3. Verify concept in DB & validate now passes
    with TestingSessionLocal() as session:
        c = session.get(Concept, "c_phase2_snapshotting")
        assert c.status == "drafted"
        assert c.content_blocks is not None

        report_valid = validate_existing_concept(db=session, concept_id=c.id)
        assert report_valid["passed"] is True
        assert report_valid["checks"]["required_fields"] is True


# -------------------------------------------------------------------------
# 9. API Endpoints, Head Admin RBAC & Audit Logging
# -------------------------------------------------------------------------

def test_phase2_api_endpoints_rbac_and_audit(
    client: TestClient,
    domain_with_stubs: Domain,
    head_admin_user: User,
    student_user: User,
):
    """Tests that students receive 403 Forbidden on all generation endpoints,

    while Head Admin can estimate, start, status, check, and regenerate,
    and actions are properly recorded in the AuditLog.
    """
    head_admin_token = create_access_token(head_admin_user.id)
    student_token = create_access_token(student_user.id)

    from app.database import get_db
    from app.main import app

    def override_db():
        with TestingSessionLocal() as session:
            yield session

    app.dependency_overrides[get_db] = override_db

    head_admin_headers = {"Authorization": f"Bearer {head_admin_token}"}
    student_headers = {"Authorization": f"Bearer {student_token}"}

    domain_id = domain_with_stubs.id

    # 1. Student attempts estimate -> 403
    res = client.post(
        f"/admin/syllabus/domains/{domain_id}/generate/estimate",
        headers=student_headers,
        json={"scope": "domain"},
    )
    assert res.status_code == 403

    # 2. Head Admin runs estimate -> 200
    res = client.post(
        f"/admin/syllabus/domains/{domain_id}/generate/estimate",
        headers=head_admin_headers,
        json={"scope": "domain"},
    )
    assert res.status_code == 200
    data = res.json()
    assert "concept_count" in data
    assert "total_estimated_tokens" in data
    assert "estimated_duration_seconds" in data
    assert data["requires_multi_week_confirmation"] is True

    # 3. Head Admin start multi-week without confirmation -> 400
    batch_manager.domain_active_jobs.pop(domain_id, None)
    res = client.post(
        f"/admin/syllabus/domains/{domain_id}/generate/start",
        headers=head_admin_headers,
        json={"scope": "domain", "confirmed_multi_week": False},
    )
    assert res.status_code == 400
    assert "Confirmation is strictly required" in res.json()["detail"]

    # 4. Head Admin start with confirmation -> 200
    res = client.post(
        f"/admin/syllabus/domains/{domain_id}/generate/start",
        headers=head_admin_headers,
        json={"scope": "domain", "confirmed_multi_week": True},
    )
    assert res.status_code == 200
    assert res.json()["status"] in {"running", "completed"}

    # 5. Check generation status -> 200
    res = client.get(
        f"/admin/syllabus/domains/{domain_id}/generate/status",
        headers=head_admin_headers,
    )
    assert res.status_code == 200
    assert "progress_pct" in res.json()

    # Wait for background job to finish
    job_id = batch_manager.domain_active_jobs.get(domain_id)
    if job_id and job_id in batch_manager.threads:
        batch_manager.threads[job_id].join(timeout=10.0)

    # 6. Single concept checks & regeneration
    concept_id = "c_phase2_leader_election"
    res_checks = client.get(
        f"/admin/syllabus/concepts/{concept_id}/checks",
        headers=head_admin_headers,
    )
    assert res_checks.status_code == 200

    res_regen = client.post(
        f"/admin/syllabus/concepts/{concept_id}/regenerate",
        headers=head_admin_headers,
    )
    assert res_regen.status_code == 200
    assert res_regen.json()["concept_id"] == concept_id
    assert res_regen.json()["passed"] is True

    # 7. Audit log verification
    with TestingSessionLocal() as session:
        regen_log = session.execute(
            select(AuditLog).where(
                AuditLog.action == "concept_regenerate",
                AuditLog.actor_user_id == head_admin_user.id,
            )
        ).scalar()
        assert regen_log is not None
