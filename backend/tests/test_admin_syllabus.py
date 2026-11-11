"""Unit and integration tests for Head Admin Syllabus Management API.
Tests inspection of domains, 26-week curriculum retrieval, and click-to-edit mutations with audit logging.
"""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.models.user import User
from app.models.domain import Domain
from app.models.curriculum import CurriculumWeek, CurriculumDay, Concept, DayTask
from app.models.audit_log import AuditLog
from app.services.auth_service import hash_password, create_access_token


@pytest.fixture
def head_admin_user(db_session: Session) -> User:
    user = User(
        email="headadmin.syllabus@test.com",
        full_name="Head Admin Syllabus Test",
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
        email="student.syllabus@test.com",
        full_name="Student Syllabus Test",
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
def sample_curriculum(db_session: Session) -> dict:
    # Ensure domain 3 exists
    domain = db_session.get(Domain, 3)
    if not domain:
        domain = Domain(id=3, name="Full Stack Web Developer", description="Test Domain")
        db_session.add(domain)
        db_session.commit()

    week = CurriculumWeek(
        domain_id=3,
        week_number=1,
        title="Week 1: Web Architecture",
        goal="Master client-server concepts.",
        status="published",
    )
    db_session.add(week)
    db_session.flush()

    day = CurriculumDay(
        week_id=week.id,
        day_number=1,
        title="Day 1: Client and Server",
        goal="Understand HTTP request/response cycle.",
        estimated_minutes=150,
        status="published",
    )
    db_session.add(day)
    db_session.flush()

    concept = Concept(
        id="test_d3_w1d1_c1",
        day_id=day.id,
        order_index=1,
        title="Client & Server Models",
        estimated_minutes=30,
        is_core=True,
        difficulty="basic",
        content_blocks=[
            {
                "type": "theory_deep_dive",
                "title": "Technical Deep-Dive: Client & Server",
                "paragraphs": ["First paragraph overview.", "Second paragraph principles."],
                "analogy": "Restaurant waiter analogy.",
                "mechanics": ["Step 1: TCP Handshake", "Step 2: HTTP Stream"],
                "problem_solved": "Secures credentials on server.",
            }
        ],
    )
    db_session.add(concept)
    db_session.flush()

    task = DayTask(
        day_id=day.id,
        task_key="test_d3_w1d1_task",
        task_type="write_code",
        title="Day 1 Coding Drill",
        statement="Write client request handler.",
        starter_code="function solve() { return 'ok'; }",
        expected_output="ok",
        verification_criteria="Must return 'ok'",
        reference_solution="function solve() { return 'ok'; }",
        order_index=1,
    )
    db_session.add(task)
    db_session.commit()

    return {"week": week, "day": day, "concept": concept, "task": task}


def test_admin_syllabus_unauthorized_access(client: TestClient, student_user: User):
    """Anonymous and regular student users cannot access syllabus management."""
    # 1. Anonymous -> 401
    res1 = client.get("/admin/syllabus/domains")
    assert res1.status_code == 401

    # 2. Student -> 403 Forbidden
    student_token = create_access_token(student_user.id)
    res2 = client.get(
        "/admin/syllabus/domains",
        headers={"Authorization": f"Bearer {student_token}"},
    )
    assert res2.status_code == 403


def test_admin_syllabus_list_domains(client: TestClient, head_admin_user: User, sample_curriculum: dict):
    """Head Admin can list all domains with accurate counts."""
    admin_token = create_access_token(head_admin_user.id)
    res = client.get(
        "/admin/syllabus/domains",
        headers={"Authorization": f"Bearer {admin_token}"},
    )
    assert res.status_code == 200
    data = res.json()
    assert isinstance(data, list)
    assert len(data) >= 1

    fs_domain = next((d for d in data if d["id"] == 3), None)
    assert fs_domain is not None
    assert fs_domain["total_weeks"] >= 1
    assert fs_domain["total_days"] >= 1
    assert fs_domain["total_concepts"] >= 1


def test_admin_syllabus_get_weeks_tree(client: TestClient, head_admin_user: User, sample_curriculum: dict):
    """Head Admin can retrieve full weeks tree for target domain."""
    admin_token = create_access_token(head_admin_user.id)
    res = client.get(
        "/admin/syllabus/domains/3/weeks",
        headers={"Authorization": f"Bearer {admin_token}"},
    )
    assert res.status_code == 200
    tree = res.json()
    assert len(tree) >= 1
    w1 = tree[0]
    assert w1["week_number"] == 1
    assert len(w1["days"]) >= 1
    d1 = w1["days"][0]
    assert len(d1["concepts"]) >= 1
    assert d1["concepts"][0]["id"] == "test_d3_w1d1_c1"


def test_admin_syllabus_update_week(client: TestClient, head_admin_user: User, sample_curriculum: dict, db_session: Session):
    """Head Admin can update a week's title and goal; audit log is created."""
    admin_token = create_access_token(head_admin_user.id)
    week_id = sample_curriculum["week"].id

    payload = {
        "title": "Week 1: Advanced Cloud Foundations",
        "goal": "Comprehensively master cloud architecture and network protocols.",
    }

    res = client.put(
        f"/admin/syllabus/weeks/{week_id}",
        headers={"Authorization": f"Bearer {admin_token}"},
        json=payload,
    )
    assert res.status_code == 200
    res_data = res.json()
    assert res_data["title"] == payload["title"]
    assert res_data["goal"] == payload["goal"]

    # Verify audit log
    audit = db_session.query(AuditLog).filter(AuditLog.action == "update_curriculum_week").first()
    assert audit is not None
    assert audit.actor_user_id == head_admin_user.id
    assert audit.details_json["week_id"] == week_id


def test_admin_syllabus_update_concept(client: TestClient, head_admin_user: User, sample_curriculum: dict, db_session: Session):
    """Head Admin can update a concept's title and content blocks; audit log is created."""
    admin_token = create_access_token(head_admin_user.id)
    concept_id = sample_curriculum["concept"].id

    new_blocks = [
        {
            "type": "theory_deep_dive",
            "title": "Updated Theory Deep-Dive",
            "paragraphs": ["Updated paragraph 1.", "Updated paragraph 2."],
            "analogy": "Updated mental model analogy.",
            "mechanics": ["Step 1", "Step 2", "Step 3"],
            "problem_solved": "Updated problem solved in production.",
        }
    ]

    payload = {
        "title": "Updated Client-Server Paradigm",
        "estimated_minutes": 45,
        "difficulty": "intermediate",
        "is_core": True,
        "content_blocks": new_blocks,
    }

    res = client.put(
        f"/admin/syllabus/concepts/{concept_id}",
        headers={"Authorization": f"Bearer {admin_token}"},
        json=payload,
    )
    assert res.status_code == 200
    res_data = res.json()
    assert res_data["title"] == "Updated Client-Server Paradigm"
    assert res_data["estimated_minutes"] == 45
    assert res_data["content_blocks"][0]["title"] == "Updated Theory Deep-Dive"

    # Verify audit log
    audit = db_session.query(AuditLog).filter(AuditLog.action == "update_curriculum_concept").first()
    assert audit is not None
    assert audit.actor_user_id == head_admin_user.id
    assert audit.details_json["concept_id"] == concept_id


def test_admin_syllabus_update_task(client: TestClient, head_admin_user: User, sample_curriculum: dict, db_session: Session):
    """Head Admin can update a day task's problem statement and criteria; audit log is created."""
    admin_token = create_access_token(head_admin_user.id)
    task_id = sample_curriculum["task"].id

    payload = {
        "title": "Production Client Request Handler",
        "statement": "Implement production request handler with timeout and retry logic.",
        "starter_code": "function handleRequest() { return 'verified'; }",
        "expected_output": "verified",
        "verification_criteria": "Must return 'verified' with zero unhandled errors.",
    }

    res = client.put(
        f"/admin/syllabus/tasks/{task_id}",
        headers={"Authorization": f"Bearer {admin_token}"},
        json=payload,
    )
    assert res.status_code == 200
    res_data = res.json()
    assert res_data["title"] == payload["title"]
    assert res_data["expected_output"] == "verified"

    # Verify audit log
    audit = db_session.query(AuditLog).filter(AuditLog.action == "update_curriculum_task").first()
    assert audit is not None
    assert audit.actor_user_id == head_admin_user.id
    assert audit.details_json["task_id"] == task_id


def test_admin_syllabus_notepad_challenge_format(client: TestClient, head_admin_user: User, sample_curriculum: dict, db_session: Session):
    """Head Admin can create and update tasks in Notepad/Written challenge format (task_type=short_explanation)."""
    admin_token = create_access_token(head_admin_user.id)
    headers = {"Authorization": f"Bearer {admin_token}"}
    day_id = sample_curriculum["day"].id

    # 1. Create a Notepad / Written Challenge Task
    create_payload = {
        "title": "Split-Brain Incident Post-Mortem",
        "statement": "Analyze network partition scenario where two nodes claimed master leadership.",
        "task_type": "short_explanation",
        "starter_code": "1. Failure Mode:\n2. Quorum Rule Applied:\n3. Prevention:",
        "expected_output": "",
        "verification_criteria": "Clear architectural reasoning covering quorum and heartbeat timeouts.",
    }
    create_res = client.post(f"/admin/syllabus/days/{day_id}/tasks", headers=headers, json=create_payload)
    assert create_res.status_code == 201
    created_task = create_res.json()
    assert created_task["task_type"] == "short_explanation"
    assert created_task["title"] == create_payload["title"]
    task_id = created_task["id"]

    # 2. Update task to modify statement and keep task_type as short_explanation
    update_payload = {
        "title": "Split-Brain Incident Post-Mortem (Updated)",
        "statement": "Updated deep scenario analyzing Raft term increments during partitioned quorum.",
        "task_type": "short_explanation",
        "starter_code": "1. Partition Detection:\n2. Quorum Recovery:",
        "expected_output": "",
        "verification_criteria": "Deep distributed consensus analysis.",
    }
    update_res = client.put(f"/admin/syllabus/tasks/{task_id}", headers=headers, json=update_payload)
    assert update_res.status_code == 200
    updated_task = update_res.json()
    assert updated_task["task_type"] == "short_explanation"
    assert updated_task["title"] == update_payload["title"]

    # Verify audit log recorded task_type
    audit = db_session.query(AuditLog).filter(
        AuditLog.action == "update_curriculum_task",
        AuditLog.details_json["task_id"].as_integer() == task_id,
    ).first()
    assert audit is not None
    assert audit.details_json.get("task_type") == "short_explanation"


def test_admin_create_update_delete_domain(client: TestClient, head_admin_user: User, db_session: Session):
    """Head Admin can create, update, and delete domains with audit logging."""
    admin_token = create_access_token(head_admin_user.id)
    headers = {"Authorization": f"Bearer {admin_token}"}

    # 1. Create Domain
    create_payload = {
        "name": "Cloud Security Architect",
        "description": "Enterprise cloud security, IAM, compliance, and threat mitigation.",
        "skills": ["AWS IAM", "OAuth2", "Zero Trust Architecture"],
    }
    create_res = client.post("/admin/syllabus/domains", headers=headers, json=create_payload)
    assert create_res.status_code == 201
    created_domain = create_res.json()
    assert created_domain["name"] == create_payload["name"]
    domain_id = created_domain["id"]

    # Verify audit log
    audit_create = db_session.query(AuditLog).filter(
        AuditLog.action == "create_domain",
        AuditLog.details_json["domain_id"].as_integer() == domain_id
    ).first()
    assert audit_create is not None
    assert audit_create.actor_user_id == head_admin_user.id

    # 2. Update Domain
    update_payload = {
        "name": "Enterprise Cloud Security Architect",
        "description": "Updated deep curriculum on zero trust.",
    }
    update_res = client.put(f"/admin/syllabus/domains/{domain_id}", headers=headers, json=update_payload)
    assert update_res.status_code == 200
    updated_domain = update_res.json()
    assert updated_domain["name"] == update_payload["name"]

    # 3. Delete Domain (no enrolled students)
    del_res = client.delete(f"/admin/syllabus/domains/{domain_id}", headers=headers)
    assert del_res.status_code == 200
    assert del_res.json()["ok"] is True

    # Verify Domain no longer in DB
    domain_in_db = db_session.get(Domain, domain_id)
    assert domain_in_db is None


def test_admin_delete_domain_safety_guardrail(client: TestClient, head_admin_user: User, student_user: User, db_session: Session):
    """Deleting a domain with enrolled students requires force=true."""
    from app.models.profile import Profile
    admin_token = create_access_token(head_admin_user.id)
    headers = {"Authorization": f"Bearer {admin_token}"}

    # Create test domain
    domain = Domain(name="Test Safety Domain", description="Safety test")
    db_session.add(domain)
    db_session.commit()
    db_session.refresh(domain)

    # Attach student profile
    profile = Profile(
        user_id=student_user.id,
        college_name="Apex Engineering College",
        course="Computer Science & Engineering",
        target_role="Test Role",
        domain_id=domain.id,
        hours_per_week=20,
        year_of_study=4,
    )
    db_session.add(profile)
    db_session.commit()

    # Attempt deletion without force -> 400
    del_fail = client.delete(f"/admin/syllabus/domains/{domain.id}", headers=headers)
    assert del_fail.status_code == 400
    assert "force=true" in del_fail.json()["detail"]

    # Deletion with force=true -> 200
    del_success = client.delete(f"/admin/syllabus/domains/{domain.id}?force=true", headers=headers)
    assert del_success.status_code == 200

    # Verify profile domain_id was set to None
    db_session.refresh(profile)
    assert profile.domain_id is None


def test_admin_roadmap_control_lifecycle(client: TestClient, head_admin_user: User, sample_curriculum: dict, db_session: Session):
    """Head Admin can add weeks, toggle status, add days, add concepts with 10-part textbook, add tasks, and delete them."""
    admin_token = create_access_token(head_admin_user.id)
    headers = {"Authorization": f"Bearer {admin_token}"}

    # 1. Create a new Week
    week_payload = {
        "title": "Week 27: Distributed Systems Mastery",
        "goal": "Master distributed consensus, Raft protocol, and vector clocks.",
        "status": "draft",
    }
    w_res = client.post("/admin/syllabus/domains/3/weeks", headers=headers, json=week_payload)
    assert w_res.status_code == 201
    w_data = w_res.json()
    new_week_id = w_data["id"]
    assert w_data["status"] == "draft"

    # 2. Toggle status of Week
    status_res = client.patch(f"/admin/syllabus/weeks/{new_week_id}/status", headers=headers, json={"status": "published"})
    assert status_res.status_code == 200
    assert status_res.json()["status"] == "published"

    # 3. Create a Day in the new Week
    day_payload = {
        "day_number": 1,
        "title": "Day 1: Raft Consensus Invariants",
        "goal": "Understand leader election and log replication.",
        "estimated_minutes": 150,
    }
    d_res = client.post(f"/admin/syllabus/weeks/{new_week_id}/days", headers=headers, json=day_payload)
    assert d_res.status_code == 201
    d_data = d_res.json()
    new_day_id = d_data["id"]

    # 4. Create a Concept in the Day (verifying default 10-part textbook synthesis)
    concept_payload = {
        "title": "Raft Leader Election State Transitions",
        "estimated_minutes": 15,
        "difficulty": "advanced",
        "is_core": True,
    }
    c_res = client.post(f"/admin/syllabus/days/{new_day_id}/concepts", headers=headers, json=concept_payload)
    assert c_res.status_code == 201
    c_data = c_res.json()
    new_concept_id = c_data["id"]
    assert len(c_data["content_blocks"]) >= 1
    # Verify 10-part textbook chapter
    td_block = next((b for b in c_data["content_blocks"] if b["type"] == "theory_deep_dive"), None)
    assert td_block is not None
    assert "formal_foundations" in td_block
    assert "case_study" in td_block
    assert "interview_qa" in td_block
    assert "rule_of_thumb" in td_block

    # 5. Create a Task in the Day
    task_payload = {
        "title": "Implement Heartbeat Timer",
        "statement": "Simulate election timeout with randomized jitter.",
        "starter_code": "function startTimer() { return true; }",
        "expected_output": "true",
        "verification_criteria": "Must jitter between 150ms and 300ms.",
    }
    t_res = client.post(f"/admin/syllabus/days/{new_day_id}/tasks", headers=headers, json=task_payload)
    assert t_res.status_code == 201
    t_data = t_res.json()
    new_task_id = t_data["id"]

    # 6. Delete Task
    del_t_res = client.delete(f"/admin/syllabus/tasks/{new_task_id}", headers=headers)
    assert del_t_res.status_code == 200

    # 7. Delete Concept
    del_c_res = client.delete(f"/admin/syllabus/concepts/{new_concept_id}", headers=headers)
    assert del_c_res.status_code == 200

    # 8. Delete Day
    del_d_res = client.delete(f"/admin/syllabus/days/{new_day_id}", headers=headers)
    assert del_d_res.status_code == 200

    # 9. Delete Week
    del_w_res = client.delete(f"/admin/syllabus/weeks/{new_week_id}", headers=headers)
    assert del_w_res.status_code == 200

