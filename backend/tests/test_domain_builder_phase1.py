"""Unit and integration tests for Domain Builder Phase 1.
Tests blueprint CSV validation, draft stub creation, domain cloning,
shared concept linking with fallback content resolution, progress metrics,
Head Admin RBAC permissions, and audit logging.
"""

import pytest
from fastapi import HTTPException
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.models.user import User
from app.models.domain import Domain, Skill
from app.models.curriculum import CurriculumWeek, CurriculumDay, Concept, DayTask
from app.models.audit_log import AuditLog
from app.services.auth_service import hash_password, create_access_token
from app.services.domain_builder_service import (
    validate_blueprint_csv,
    import_blueprint,
    clone_domain,
    link_shared_concept,
    unlink_shared_concept,
    get_domain_progress,
    resolve_concept_content_blocks,
)


@pytest.fixture
def head_admin_user(db_session: Session) -> User:
    user = User(
        email="headadmin.domainbuilder@test.com",
        full_name="Head Admin Domain Builder Test",
        hashed_password=hash_password("AdminPass123!"),
        role="head_admin",
        consent_given=True,
        must_change_password=False,
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    return user


@pytest.fixture
def student_user(db_session: Session) -> User:
    user = User(
        email="student.domainbuilder@test.com",
        full_name="Student Domain Builder Test",
        hashed_password=hash_password("StudentPass123!"),
        role="student",
        consent_given=True,
        must_change_password=False,
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    return user


@pytest.fixture
def base_domain(db_session: Session) -> Domain:
    domain = db_session.get(Domain, 101)
    if not domain:
        domain = Domain(
            id=101,
            name="Cloud Systems Engineer",
            description="Enterprise cloud architecture track",
        )
        db_session.add(domain)
        db_session.flush()
        for skill_name in ["AWS", "Kubernetes", "Terraform"]:
            db_session.add(Skill(domain_id=domain.id, name=skill_name, is_core=True))
        db_session.commit()
        db_session.refresh(domain)
    return domain


@pytest.fixture
def sample_curriculum_tree(db_session: Session, base_domain: Domain) -> dict:
    week = CurriculumWeek(
        domain_id=base_domain.id,
        week_number=1,
        title="Week 1: Cloud Architecture Foundations",
        goal="Master core cloud building blocks.",
        status="published",
    )
    db_session.add(week)
    db_session.flush()

    day = CurriculumDay(
        week_id=week.id,
        day_number=1,
        title="Day 1: Virtualization & Compute",
        goal="Understand hypervisors and virtual compute units.",
        estimated_minutes=150,
        status="published",
        day_type="learn",
    )
    db_session.add(day)
    db_session.flush()

    concept = Concept(
        id="c_cloud_w1d1_1",
        day_id=day.id,
        order_index=1,
        title="Hypervisors and Hardware Virtualization",
        estimated_minutes=30,
        is_core=True,
        difficulty="basic",
        tier="essential",
        visual_needed=True,
        status="published",
        content_blocks=[
            {
                "type": "theory_deep_dive",
                "title": "Hypervisors Deep Dive",
                "paragraphs": ["Type 1 vs Type 2 virtualization."],
                "mechanics": ["CPU instructions trap & emulate"],
            }
        ],
    )
    db_session.add(concept)
    db_session.flush()

    task = DayTask(
        day_id=day.id,
        task_key="task_cloud_w1d1",
        task_type="coding",
        title="Spin up local hypervisor container",
        statement="Write a Dockerfile and start a containerized workload.",
        starter_code="FROM alpine:latest",
        expected_output="OK",
        verification_criteria="Container runs and exits with status 0",
        reference_solution="FROM alpine:latest\nCMD [\"echo\", \"OK\"]",
        order_index=1,
    )
    db_session.add(task)
    db_session.commit()

    return {"domain": base_domain, "week": week, "day": day, "concept": concept, "task": task}


# =========================================================================
# 1. Blueprint CSV Validation Tests
# =========================================================================

def test_validate_blueprint_csv_success():
    valid_csv = """week,week_title,day,day_title,day_type,concept_title,tier,visual_needed
1,Core Foundations,1,Environment Setup,learn,Runtime Internals,essential,yes
1,Core Foundations,1,Environment Setup,learn,Package Management,standard,no
1,Core Foundations,2,Syntax Mastery,learn,Pointers and Allocations,deep,yes
2,Advanced Systems,1,Concurrency,project,Lock-Free Ring Buffer,deep,no
"""
    result = validate_blueprint_csv(valid_csv)
    assert result["valid"] is True
    assert result["error_count"] == 0
    assert result["total_rows"] == 4
    assert result["valid_rows_count"] == 4
    assert result["summary"]["weeks_count"] == 2
    assert result["summary"]["days_count"] == 3
    assert result["summary"]["concepts_count"] == 4

    rows = result["rows"]
    assert rows[0]["week"] == 1
    assert rows[0]["day"] == 1
    assert rows[0]["day_type"] == "learn"
    assert rows[0]["tier"] == "essential"
    assert rows[0]["visual_needed"] is True
    assert rows[3]["day_type"] == "project"
    assert rows[3]["visual_needed"] is False


def test_validate_blueprint_csv_errors():
    invalid_csv = """week,week_title,day,day_title,day_type,concept_title,tier,visual_needed
0,Week Zero,1,Day One,learn,Bad Week Number,essential,yes
1,Week One,8,Day Eight,learn,Bad Day Number,standard,no
1,Week One,2,Day Two,exam,Invalid Day Type,essential,yes
1,Week One,3,Day Three,learn,,standard,yes
1,Week One,4,Day Four,learn,Invalid Tier,ultra,yes
1,Week One,5,Day Five,learn,Invalid Visual,deep,sometimes
"""
    result = validate_blueprint_csv(invalid_csv)
    assert result["valid"] is False
    assert result["error_count"] == 6

    columns_with_errors = [err["column"] for err in result["errors"]]
    assert "week" in columns_with_errors
    assert "day" in columns_with_errors
    assert "day_type" in columns_with_errors
    assert "concept_title" in columns_with_errors
    assert "tier" in columns_with_errors
    assert "visual_needed" in columns_with_errors


def test_validate_blueprint_csv_cumulative_days_and_aliases():
    # Multi-week CSV with cumulative days (Week 1 Day 1..7, Week 2 Day 8..14, Week 26 Day 182)
    # Also tests header aliases (week_number, day_number) and text prefixes ("Week 2", "Day 8")
    csv_text = """week_number,week_title,day_number,day_title,day_type,concept_title,tier,visual_needed
1,Web Basics,1,Web Intro,learn,Client-Server,essential,yes
1,Web Basics,7,HTML Forms,revision,Forms and Validation,standard,no
Week 2,CSS Mastery,Day 8,Box Model,learn,Margin and Padding,essential,yes
2,CSS Mastery,14,Flexbox Project,project,Responsive Nav,deep,no
26,Final Capstone,182,Capstone Deploy,project,Production Launch,deep,yes
"""
    result = validate_blueprint_csv(csv_text)
    assert result["valid"] is True, f"Validation failed with errors: {result['errors']}"
    assert result["error_count"] == 0
    assert result["total_rows"] == 5
    assert result["valid_rows_count"] == 5
    assert result["summary"]["weeks_count"] == 3
    assert result["summary"]["days_count"] == 5

    rows = result["rows"]
    # Week 1 Day 1 -> day_num 1
    assert rows[0]["week"] == 1 and rows[0]["day"] == 1
    # Week 1 Day 7 -> day_num 7
    assert rows[1]["week"] == 1 and rows[1]["day"] == 7
    # Week 2 Day 8 -> normalized to day_num 1
    assert rows[2]["week"] == 2 and rows[2]["day"] == 1
    # Week 2 Day 14 -> normalized to day_num 7
    assert rows[3]["week"] == 2 and rows[3]["day"] == 7
    # Week 26 Day 182 -> normalized to day_num 7 (182 - 25*7 = 7)
    assert rows[4]["week"] == 26 and rows[4]["day"] == 7


# =========================================================================
# 2. Blueprint Import Service Tests
# =========================================================================

def test_import_blueprint_creates_draft_stubs(db_session: Session, head_admin_user: User, base_domain: Domain):
    validated_rows = [
        {
            "row_number": 1,
            "week": 1,
            "week_title": "Architecture Deep Dive",
            "day": 1,
            "day_title": "Processor Architecture",
            "day_type": "learn",
            "concept_title": "Instruction Pipelines",
            "tier": "essential",
            "visual_needed": True,
        },
        {
            "row_number": 2,
            "week": 1,
            "week_title": "Architecture Deep Dive",
            "day": 1,
            "day_title": "Processor Architecture",
            "day_type": "learn",
            "concept_title": "Branch Prediction Unit",
            "tier": "deep",
            "visual_needed": False,
        },
        {
            "row_number": 3,
            "week": 1,
            "week_title": "Architecture Deep Dive",
            "day": 2,
            "day_title": "Hardware Benchmark Project",
            "day_type": "project",
            "concept_title": "Latency Measurement Suite",
            "tier": "standard",
            "visual_needed": True,
        },
    ]

    import_result = import_blueprint(
        db=db_session,
        domain_id=base_domain.id,
        validated_rows=validated_rows,
        actor_user=head_admin_user,
    )

    assert import_result["weeks_created"] >= 1
    assert import_result["days_created"] >= 2
    assert import_result["concepts_created"] == 3

    # Verify stubs in DB
    stubs = (
        db_session.query(Concept)
        .join(CurriculumDay, Concept.day_id == CurriculumDay.id)
        .join(CurriculumWeek, CurriculumDay.week_id == CurriculumWeek.id)
        .filter(CurriculumWeek.domain_id == base_domain.id, Concept.status == "needs_content")
        .all()
    )
    assert len(stubs) == 3
    for stub in stubs:
        assert stub.content_blocks == []
        assert stub.status == "needs_content"

    # Verify audit log recorded
    audit_entry = (
        db_session.query(AuditLog)
        .filter(AuditLog.action == "blueprint_import", AuditLog.actor_user_id == head_admin_user.id)
        .first()
    )
    assert audit_entry is not None
    assert audit_entry.details_json["domain_id"] == base_domain.id
    assert audit_entry.details_json["concepts_created"] == 3


# =========================================================================
# 3. Domain Cloning Tests
# =========================================================================

def test_clone_domain_deep_copy(
    db_session: Session, head_admin_user: User, sample_curriculum_tree: dict
):
    source_domain = sample_curriculum_tree["domain"]

    cloned_domain = clone_domain(
        db=db_session,
        source_domain_id=source_domain.id,
        new_name="Cloned Cloud Track",
        new_description="Cloned specialization track",
        skills=["Go", "CloudNative"],
        actor_user=head_admin_user,
    )

    assert cloned_domain.id != source_domain.id
    assert cloned_domain.name == "Cloned Cloud Track"

    # Verify cloned hierarchy
    cloned_weeks = (
        db_session.query(CurriculumWeek)
        .filter(CurriculumWeek.domain_id == cloned_domain.id)
        .all()
    )
    assert len(cloned_weeks) == 1
    assert cloned_weeks[0].status == "draft"

    cloned_days = (
        db_session.query(CurriculumDay)
        .filter(CurriculumDay.week_id == cloned_weeks[0].id)
        .all()
    )
    assert len(cloned_days) == 1
    assert cloned_days[0].day_type == "learn"

    cloned_concepts = (
        db_session.query(Concept)
        .filter(Concept.day_id == cloned_days[0].id)
        .all()
    )
    assert len(cloned_concepts) == 1
    assert cloned_concepts[0].title == sample_curriculum_tree["concept"].title
    assert cloned_concepts[0].tier == "essential"
    assert cloned_concepts[0].visual_needed is True

    # Verify cloned task
    cloned_tasks = (
        db_session.query(DayTask)
        .filter(DayTask.day_id == cloned_days[0].id)
        .all()
    )
    assert len(cloned_tasks) == 1
    assert cloned_tasks[0].title == sample_curriculum_tree["task"].title

    # Audit log check
    audit_entry = (
        db_session.query(AuditLog)
        .filter(AuditLog.action == "clone_domain", AuditLog.actor_user_id == head_admin_user.id)
        .first()
    )
    assert audit_entry is not None
    assert audit_entry.details_json["target_domain_id"] == cloned_domain.id


# =========================================================================
# 4. Link & Unlink Shared Concept Tests
# =========================================================================

def test_link_and_unlink_shared_concept(
    db_session: Session, head_admin_user: User, sample_curriculum_tree: dict
):
    source_concept = sample_curriculum_tree["concept"]

    # Create target concept stub
    target_concept = Concept(
        id="c_target_stub_test_1",
        day_id=sample_curriculum_tree["day"].id,
        order_index=2,
        title="Virtualization Mechanics Reused",
        estimated_minutes=30,
        is_core=True,
        difficulty="basic",
        status="needs_content",
        content_blocks=[],
    )
    db_session.add(target_concept)
    db_session.commit()

    # Link target concept to source concept
    link_result = link_shared_concept(
        db=db_session,
        concept_id=target_concept.id,
        source_concept_id=source_concept.id,
        actor_user=head_admin_user,
    )
    assert link_result.shared_from_concept_id == source_concept.id

    db_session.refresh(target_concept)
    assert target_concept.shared_from_concept_id == source_concept.id

    # Test resolving fallback content
    resolved_blocks = resolve_concept_content_blocks(db_session, target_concept)
    assert len(resolved_blocks) > 0
    assert resolved_blocks[0]["type"] == "theory_deep_dive"
    assert resolved_blocks[0]["title"] == "Hypervisors Deep Dive"

    # Prevent self link
    with pytest.raises(HTTPException) as exc_info:
        link_shared_concept(db_session, target_concept.id, target_concept.id, head_admin_user)
    assert exc_info.value.status_code == 400

    # Prevent circular link
    with pytest.raises(HTTPException) as exc_info:
        link_shared_concept(db_session, source_concept.id, target_concept.id, head_admin_user)
    assert exc_info.value.status_code == 400

    # Unlink
    unlink_result = unlink_shared_concept(
        db=db_session, concept_id=target_concept.id, actor_user=head_admin_user
    )
    assert unlink_result.shared_from_concept_id is None
    db_session.refresh(target_concept)
    assert target_concept.shared_from_concept_id is None


# =========================================================================
# 5. Domain Progress Breakdown Tests
# =========================================================================

def test_get_domain_progress_metrics(
    db_session: Session, base_domain: Domain, sample_curriculum_tree: dict
):
    day = sample_curriculum_tree["day"]

    # Add concepts in various statuses
    c_draft = Concept(
        id="c_prog_draft",
        day_id=day.id,
        order_index=2,
        title="Draft Concept",
        status="drafted",
        content_blocks=[{"type": "theory_deep_dive"}],
    )
    c_reviewed = Concept(
        id="c_prog_reviewed",
        day_id=day.id,
        order_index=3,
        title="Reviewed Concept",
        status="reviewed",
        content_blocks=[{"type": "theory_deep_dive"}],
    )
    c_needs = Concept(
        id="c_prog_needs",
        day_id=day.id,
        order_index=4,
        title="Needs Content Concept",
        status="needs_content",
        content_blocks=[],
    )
    db_session.add_all([c_draft, c_reviewed, c_needs])
    db_session.commit()

    progress = get_domain_progress(db_session, base_domain.id)
    assert progress["total_concepts"] >= 4
    assert progress["needs_content"] >= 1
    assert progress["drafted"] >= 1
    assert progress["reviewed"] >= 1
    assert progress["published"] >= 1

    # Check percentages are numeric and valid
    assert 0 <= progress["pct_published"] <= 100
    assert 0 <= progress["pct_needs_content"] <= 100


# =========================================================================
# 6. Head Admin RBAC & API Endpoints Tests
# =========================================================================

def test_domain_builder_rbac_non_admin_forbidden(
    client: TestClient, student_user: User, base_domain: Domain
):
    token = create_access_token(student_user.id)
    headers = {"Authorization": f"Bearer {token}"}

    # Preview blueprint
    res = client.post(
        f"/admin/syllabus/domains/{base_domain.id}/blueprint/preview",
        json={"csv_text": "week,week_title,day,day_title,day_type,concept_title,tier,visual_needed"},
        headers=headers,
    )
    assert res.status_code == 403

    # Import blueprint
    res = client.post(
        f"/admin/syllabus/domains/{base_domain.id}/blueprint/import",
        json={"rows": []},
        headers=headers,
    )
    assert res.status_code == 403

    # Clone domain
    res = client.post(
        f"/admin/syllabus/domains/{base_domain.id}/clone",
        json={"new_name": "Unauthorized Clone"},
        headers=headers,
    )
    assert res.status_code == 403

    # Link shared concept
    res = client.post(
        "/admin/syllabus/concepts/dummy_id/link-shared",
        json={"source_concept_id": "dummy_source"},
        headers=headers,
    )
    assert res.status_code == 403

    # Unlink shared concept
    res = client.delete(
        "/admin/syllabus/concepts/dummy_id/link-shared",
        headers=headers,
    )
    assert res.status_code == 403


def test_domain_builder_api_endpoints_head_admin_success(
    client: TestClient, head_admin_user: User, sample_curriculum_tree: dict
):
    token = create_access_token(head_admin_user.id)
    headers = {"Authorization": f"Bearer {token}"}
    domain = sample_curriculum_tree["domain"]

    # 1. Preview blueprint
    preview_csv = """week,week_title,day,day_title,day_type,concept_title,tier,visual_needed
1,Foundations,1,Compute,learn,VM Sizing Models,standard,yes
"""
    res = client.post(
        f"/admin/syllabus/domains/{domain.id}/blueprint/preview",
        json={"csv_text": preview_csv},
        headers=headers,
    )
    assert res.status_code == 200
    data = res.json()
    assert data["valid"] is True
    assert data["total_rows"] == 1

    # 2. Import blueprint
    res = client.post(
        f"/admin/syllabus/domains/{domain.id}/blueprint/import",
        json={"rows": data["rows"]},
        headers=headers,
    )
    assert res.status_code == 201
    import_data = res.json()
    assert import_data["ok"] is True
    assert import_data["concepts_created"] == 1

    # 3. Clone domain
    res = client.post(
        f"/admin/syllabus/domains/{domain.id}/clone",
        json={"new_name": "API Cloned Track", "new_description": "API test clone", "skills": ["Cloud"]},
        headers=headers,
    )
    assert res.status_code == 201
    clone_data = res.json()
    assert clone_data["name"] == "API Cloned Track"

    # 4. Domain Progress
    res = client.get(
        f"/admin/syllabus/domains/{domain.id}/progress",
        headers=headers,
    )
    assert res.status_code == 200
    prog_data = res.json()
    assert prog_data["domain_id"] == domain.id
    assert "pct_published" in prog_data
    assert "needs_content" in prog_data

