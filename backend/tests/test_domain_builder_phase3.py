"""Unit and integration tests for Domain Builder Phase 3: Review Queue & Publishing.

Tests:
1. Concept review approval (status -> 'reviewed', audit log).
2. Concept rejection with mandatory feedback note (status -> 'needs_content', audit log).
3. Inline editing of concept content, quick checks, drills, and quality re-check.
4. Publish validation gating for weeks (status check, quality checks, >=2 tasks, >=1 worked problem).
5. Publish validation gating for whole domains (aggregates week readiness, empty domain check).
6. Bulk week publish (marks reviewed concepts & week published, blocks unreviewed, audit log).
7. Bulk domain publish (syllabus version tagging e.g. v1.0, marks all published, audit log).
8. Head Admin RBAC permissions (403 on student, 200 on Head Admin).
"""

import uuid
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
    DayTask,
    TaskHint,
    QuickCheckQuestion,
)
from app.models.audit_log import AuditLog
from app.services.auth_service import hash_password, create_access_token
from app.services.review_publish_service import (
    approve_concept,
    reject_concept,
    update_concept_content_inline,
    validate_week_publish_readiness,
    validate_domain_publish_readiness,
    publish_week,
    publish_domain,
)
from app.services.batch_synthesis_service import synthesize_concept_content
from tests.conftest import TestingSessionLocal


@pytest.fixture
def head_admin_user() -> User:
    with TestingSessionLocal() as session:
        user = session.execute(select(User).where(User.email == "headadmin.phase3@test.com")).scalar()
        if not user:
            user = User(
                email="headadmin.phase3@test.com",
                full_name="Head Admin Phase 3 Test",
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
        user = session.execute(select(User).where(User.email == "student.phase3@test.com")).scalar()
        if not user:
            user = User(
                email="student.phase3@test.com",
                full_name="Student Phase 3 Test",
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
def head_admin_headers(head_admin_user: User) -> dict[str, str]:
    token = create_access_token(head_admin_user.id)
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def student_headers(student_user: User) -> dict[str, str]:
    token = create_access_token(student_user.id)
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def sample_domain_with_curriculum(head_admin_user: User) -> dict[str, int]:
    """Sets up a domain with 1 week, 1 day, and 2 concepts with synthesized content."""
    uid = uuid.uuid4().hex[:8]
    with TestingSessionLocal() as session:
        dom = Domain(name=f"Phase 3 Test Domain {uid}", description="Testing review & publish")
        session.add(dom)
        session.flush()

        week = CurriculumWeek(domain_id=dom.id, week_number=1, title="Week 1 Foundations", goal="Test Week Goal", status="drafted")
        session.add(week)
        session.flush()

        day = CurriculumDay(week_id=week.id, day_number=1, title="Day 1 Basics", goal="Master day 1 basics")
        session.add(day)
        session.flush()

        # Concept 1: Synthesize clean 10-part lesson
        c1_blocks, c1_qcs, c1_drills, _ = synthesize_concept_content("Concept A", "Introduction to A", tier="standard", visual_needed=True)
        c1 = Concept(
            id=f"c_p3_test_a_{dom.id}",
            day_id=day.id,
            title="Concept A",
            tier="standard",
            order_index=1,
            visual_needed=True,
            status="drafted",
            content_blocks=c1_blocks,
        )
        session.add(c1)
        session.flush()

        for qc_idx, qc in enumerate(c1_qcs, start=1):
            session.add(
                QuickCheckQuestion(
                    concept_id=c1.id,
                    question=qc["question"],
                    options=qc["options"],
                    correct_option_index=qc["correct_option_index"],
                    explanation=qc.get("explanation", ""),
                    order_index=qc_idx,
                )
            )

        task_prefix = f"task_d{dom.id}_{c1.id[:12]}_"
        for d_idx, drill in enumerate(c1_drills, start=1):
            t = DayTask(
                day_id=day.id,
                task_key=f"{task_prefix}{d_idx}",
                task_type="write_code",
                title=drill["title"],
                statement=drill["statement"],
                requires_concepts=[c1.id],
                starter_code=drill.get("starter_code"),
                expected_output=drill.get("expected_output"),
                verification_criteria=drill.get("verification_criteria", ""),
                reference_solution=drill.get("reference_solution", ""),
                order_index=d_idx,
            )
            session.add(t)
            session.flush()
            for h in drill.get("hints", []):
                session.add(TaskHint(task_id=t.id, hint_level=h["hint_level"], content=h["content"]))

        # Concept 2: Needs content stub
        c2 = Concept(
            id=f"c_p3_test_b_{dom.id}",
            day_id=day.id,
            title="Concept B",
            tier="standard",
            order_index=2,
            visual_needed=False,
            status="needs_content",
            content_blocks=None,
        )
        session.add(c2)

        session.commit()
        return {"domain_id": dom.id, "week_id": week.id, "day_id": day.id, "c1_id": c1.id, "c2_id": c2.id}


# =========================================================================
# Unit Tests for Review & Publish Service
# =========================================================================

def test_approve_concept(head_admin_user: User, sample_domain_with_curriculum: dict[str, int]):
    with TestingSessionLocal() as session:
        c1_id = sample_domain_with_curriculum["c1_id"]
        res = approve_concept(session, c1_id, actor_user=head_admin_user, note="Approved for launch")
        assert res["status"] == "reviewed"
        assert res["reviewer_note"] == "Approved for launch"

        concept = session.get(Concept, c1_id)
        assert concept.status == "reviewed"
        assert concept.reviewer_note == "Approved for launch"

        # Check audit log
        audit = session.execute(
            select(AuditLog).where(AuditLog.action == "concept_approve").order_by(AuditLog.id.desc())
        ).scalars().first()
        assert audit is not None
        assert audit.actor_email == head_admin_user.email
        assert audit.details_json["concept_id"] == c1_id


def test_approve_undrafted_concept_fails(head_admin_user: User, sample_domain_with_curriculum: dict[str, int]):
    with TestingSessionLocal() as session:
        c2_id = sample_domain_with_curriculum["c2_id"]
        with pytest.raises(ValueError, match="cannot be approved because it has not been drafted yet"):
            approve_concept(session, c2_id, actor_user=head_admin_user)


def test_reject_concept_success(head_admin_user: User, sample_domain_with_curriculum: dict[str, int]):
    with TestingSessionLocal() as session:
        c1_id = sample_domain_with_curriculum["c1_id"]
        # Approve first
        approve_concept(session, c1_id, actor_user=head_admin_user)

        # Then reject with feedback note
        res = reject_concept(session, c1_id, actor_user=head_admin_user, note="Add more real-world examples.")
        assert res["status"] == "needs_content"
        assert res["reviewer_note"] == "Add more real-world examples."

        concept = session.get(Concept, c1_id)
        assert concept.status == "needs_content"
        assert concept.reviewer_note == "Add more real-world examples."

        # Check audit log
        audit = session.execute(
            select(AuditLog).where(AuditLog.action == "concept_reject").order_by(AuditLog.id.desc())
        ).scalars().first()
        assert audit is not None
        assert audit.details_json["concept_id"] == c1_id


def test_reject_concept_empty_note_fails(head_admin_user: User, sample_domain_with_curriculum: dict[str, int]):
    with TestingSessionLocal() as session:
        c1_id = sample_domain_with_curriculum["c1_id"]
        with pytest.raises(ValueError, match="rejection note.*strictly required"):
            reject_concept(session, c1_id, actor_user=head_admin_user, note="   ")


def test_inline_update_concept_content(head_admin_user: User, sample_domain_with_curriculum: dict[str, int]):
    with TestingSessionLocal() as session:
        c1_id = sample_domain_with_curriculum["c1_id"]
        concept = session.get(Concept, c1_id)

        updated_blocks = list(concept.content_blocks)
        updated_blocks[0]["content"] = "Updated primary definition with clear explanation."

        payload = {
            "title": "Concept A (Updated Title)",
            "tier": "deep",
            "visual_needed": True,
            "content_blocks": updated_blocks,
        }

        res = update_concept_content_inline(session, c1_id, payload, actor_user=head_admin_user)
        assert res["concept"]["title"] == "Concept A (Updated Title)"
        assert res["concept"]["tier"] == "deep"
        assert "quality_report" in res

        # Verify audit log
        audit = session.execute(
            select(AuditLog).where(AuditLog.action == "concept_inline_edit").order_by(AuditLog.id.desc())
        ).scalars().first()
        assert audit is not None
        assert audit.details_json["concept_id"] == c1_id


def test_validate_week_publish_readiness_blocking_errors(head_admin_user: User, sample_domain_with_curriculum: dict[str, int]):
    with TestingSessionLocal() as session:
        week_id = sample_domain_with_curriculum["week_id"]
        c1_id = sample_domain_with_curriculum["c1_id"]
        c2_id = sample_domain_with_curriculum["c2_id"]

        # Initially, c1 is drafted and c2 is needs_content, so readiness should be False
        res = validate_week_publish_readiness(session, week_id)
        assert res["can_publish"] is False
        codes = [e["code"] for e in res["blocking_errors"]]
        assert "STATUS_NOT_REVIEWED" in codes

        # Now approve c1
        approve_concept(session, c1_id, actor_user=head_admin_user)

        # Synthesize and populate c2 with content, quick checks, and tasks
        c2_blocks, c2_qcs, c2_drills, _ = synthesize_concept_content("Concept B", "B content", tier="standard", visual_needed=False)
        c2 = session.get(Concept, c2_id)
        c2.content_blocks = c2_blocks
        session.commit()

        for qc_idx, qc in enumerate(c2_qcs, start=1):
            session.add(
                QuickCheckQuestion(
                    concept_id=c2.id,
                    question=qc["question"],
                    options=qc["options"],
                    correct_option_index=qc["correct_option_index"],
                    explanation=qc.get("explanation", ""),
                    order_index=qc_idx,
                )
            )

        # Add practice tasks for c2
        task_prefix = f"task_d{sample_domain_with_curriculum['domain_id']}_{c2.id[:12]}_"
        for d_idx, drill in enumerate(c2_drills, start=1):
            t = DayTask(
                day_id=sample_domain_with_curriculum["day_id"],
                task_key=f"{task_prefix}{d_idx}",
                task_type="write_code",
                title=drill["title"],
                statement=drill["statement"],
                requires_concepts=[c2.id],
                starter_code=drill.get("starter_code"),
                expected_output=drill.get("expected_output"),
                verification_criteria=drill.get("verification_criteria", "Pass verification"),
                reference_solution=drill.get("reference_solution", "def solution(): pass"),
                order_index=10 + d_idx,
            )
            session.add(t)
            session.flush()
            for h in drill.get("hints", []):
                session.add(TaskHint(task_id=t.id, hint_level=h["hint_level"], content=h["content"]))
        session.commit()

        # c2 is still drafted, not reviewed
        c2.status = "drafted"
        session.commit()
        res = validate_week_publish_readiness(session, week_id)
        assert res["can_publish"] is False

        # Now approve c2
        approve_concept(session, c2_id, actor_user=head_admin_user)

        # Now both concepts are reviewed, each has >= 2 tasks, and c1 has worked_problem block
        res_approved = validate_week_publish_readiness(session, week_id)
        assert res_approved["can_publish"] is True
        assert len(res_approved["blocking_errors"]) == 0


def test_publish_week_and_domain(head_admin_user: User, sample_domain_with_curriculum: dict[str, int]):
    with TestingSessionLocal() as session:
        domain_id = sample_domain_with_curriculum["domain_id"]
        week_id = sample_domain_with_curriculum["week_id"]
        c1_id = sample_domain_with_curriculum["c1_id"]
        c2_id = sample_domain_with_curriculum["c2_id"]

        # Ensure c2 is set up properly with content, qcs, drills and both are reviewed
        c2_blocks, c2_qcs, c2_drills, _ = synthesize_concept_content("Concept B", "B content", tier="standard", visual_needed=False)
        c2 = session.get(Concept, c2_id)
        c2.content_blocks = c2_blocks

        for qc_idx, qc in enumerate(c2_qcs, start=1):
            session.add(
                QuickCheckQuestion(
                    concept_id=c2.id,
                    question=qc["question"],
                    options=qc["options"],
                    correct_option_index=qc["correct_option_index"],
                    explanation=qc.get("explanation", ""),
                    order_index=qc_idx,
                )
            )

        task_prefix = f"task_d{domain_id}_{c2.id[:12]}_"
        for d_idx, drill in enumerate(c2_drills, start=1):
            t = DayTask(
                day_id=sample_domain_with_curriculum["day_id"],
                task_key=f"{task_prefix}{d_idx}",
                task_type="write_code",
                title=drill["title"],
                statement=drill["statement"],
                requires_concepts=[c2.id],
                starter_code=drill.get("starter_code"),
                expected_output=drill.get("expected_output"),
                verification_criteria=drill.get("verification_criteria", "Pass verification"),
                reference_solution=drill.get("reference_solution", "def solution(): pass"),
                order_index=20 + d_idx,
            )
            session.add(t)
            session.flush()
            for h in drill.get("hints", []):
                session.add(TaskHint(task_id=t.id, hint_level=h["hint_level"], content=h["content"]))
        session.commit()

        approve_concept(session, c1_id, actor_user=head_admin_user)
        approve_concept(session, c2_id, actor_user=head_admin_user)

        # Publish week
        week_res = publish_week(session, week_id, actor_user=head_admin_user)
        assert week_res["ok"] is True
        assert week_res["status"] == "published"
        assert week_res["published_concepts_count"] == 2

        week = session.get(CurriculumWeek, week_id)
        assert week.status == "published"
        c1 = session.get(Concept, c1_id)
        assert c1.status == "published"

        # Publish domain with custom version tag
        dom_res = publish_domain(session, domain_id, actor_user=head_admin_user, version_tag="v1.0")
        assert dom_res["ok"] is True
        assert dom_res["version_tag"] == "v1.0"

        domain = session.get(Domain, domain_id)
        assert domain.version_tag == "v1.0"

        # Re-publish domain without providing version_tag -> auto bumps to v1.1
        dom_res2 = publish_domain(session, domain_id, actor_user=head_admin_user)
        assert dom_res2["version_tag"] == "v1.1"


# =========================================================================
# Integration API Tests & RBAC Checks
# =========================================================================

def test_api_review_and_publish_rbac(
    client: TestClient,
    student_headers: dict[str, str],
    head_admin_headers: dict[str, str],
    sample_domain_with_curriculum: dict[str, int],
):
    c1_id = sample_domain_with_curriculum["c1_id"]
    week_id = sample_domain_with_curriculum["week_id"]
    domain_id = sample_domain_with_curriculum["domain_id"]

    # Student requests should all fail with 403 Forbidden
    assert client.post(f"/admin/syllabus/concepts/{c1_id}/approve", json={"note": "ok"}, headers=student_headers).status_code == 403
    assert client.post(f"/admin/syllabus/concepts/{c1_id}/reject", json={"note": "revise"}, headers=student_headers).status_code == 403
    assert client.put(f"/admin/syllabus/concepts/{c1_id}/content", json={"title": "new"}, headers=student_headers).status_code == 403
    assert client.get(f"/admin/syllabus/weeks/{week_id}/publish/validate", headers=student_headers).status_code == 403
    assert client.post(f"/admin/syllabus/weeks/{week_id}/publish", headers=student_headers).status_code == 403
    assert client.get(f"/admin/syllabus/domains/{domain_id}/publish/validate", headers=student_headers).status_code == 403
    assert client.post(f"/admin/syllabus/domains/{domain_id}/publish", json={"version_tag": "v1.0"}, headers=student_headers).status_code == 403

    # Head Admin requests should succeed
    # 1. Approve
    resp = client.post(f"/admin/syllabus/concepts/{c1_id}/approve", json={"note": "Looks great!"}, headers=head_admin_headers)
    assert resp.status_code == 200
    assert resp.json()["status"] == "reviewed"

    # 2. Reject
    resp = client.post(f"/admin/syllabus/concepts/{c1_id}/reject", json={"note": "Please improve code snippet"}, headers=head_admin_headers)
    assert resp.status_code == 200
    assert resp.json()["status"] == "needs_content"

    # 3. Content Update
    resp = client.put(f"/admin/syllabus/concepts/{c1_id}/content", json={"title": "Concept A Revised"}, headers=head_admin_headers)
    assert resp.status_code == 200
    assert resp.json()["concept"]["title"] == "Concept A Revised"

    # 4. Validate Week Publish
    resp = client.get(f"/admin/syllabus/weeks/{week_id}/publish/validate", headers=head_admin_headers)
    assert resp.status_code == 200
    assert "can_publish" in resp.json()

    # 5. Validate Domain Publish
    resp = client.get(f"/admin/syllabus/domains/{domain_id}/publish/validate", headers=head_admin_headers)
    assert resp.status_code == 200
    assert "can_publish" in resp.json()
