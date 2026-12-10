import shutil
import tempfile
import pytest
from pathlib import Path
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.database import Base
from app.models.user import User
from app.models.domain import Domain
from app.models.curriculum import Concept
from app.models.project import ProjectTemplate, StudentProject, ProjectMilestoneAttempt, ProjectCUIEvidenceLedger
from app.models.understanding import ConceptUnderstandingRecord, UnderstandingAttemptHistory
from app.services.project_service import emit_project_cui_evidence_server_derived, SecurityViolationException

@pytest.fixture
def test_env():
    temp_dir = Path(tempfile.mkdtemp())
    engine = create_engine(f"sqlite:///{temp_dir}/test_cui.db")
    Base.metadata.create_all(engine)
    Session = sessionmaker(bind=engine)
    db = Session()

    user = User(id=1, email="student@test.com", hashed_password="pw", full_name="Student", role="student")
    db.add(user)
    domain = Domain(id=1, name="Java Developer", description="Java", version_tag="v1")
    db.add(domain)

    from app.models.curriculum import CurriculumWeek, CurriculumDay

    week = CurriculumWeek(id=1, domain_id=1, week_number=1, title="Week 1", goal="Goal")
    db.add(week)
    day = CurriculumDay(id=1, week_id=1, day_number=1, title="Day 1", goal="Goal 1")
    db.add(day)

    concept = Concept(
        id="d1_w1d1_c1",
        day_id=1,
        title="Java Syntax Core",
        order_index=0
    )
    db.add(concept)

    template = ProjectTemplate(
        id=1, domain_id=1, slug="java-test", title="Java Test Project", summary="Summary",
        problem_statement="Problem Statement", prerequisites=["d1_w1d1_c1"],
        milestones=[
            {
                "index": 0, "name": "M0", "instructions": "Feature M0",
                "deliverables": ["Task.java"], "concept_ids": ["d1_w1d1_c1"],
                "milestone_type": "feature_implementation"
            },
            {
                "index": 1, "name": "M1", "instructions": "Repair M1",
                "deliverables": ["Cleaner.java"], "concept_ids": ["d1_w1d1_c1"],
                "milestone_type": "fault_repair",
                "fault_repair_spec": "Pre-patch reproduces CME; post-patch repairs it."
            }
        ],
        rubrics={"functional_threshold": 0.80, "quality_threshold": 0.75},
        defense_questions=[{"id": "q1", "prompt": "P1"}, {"id": "q2", "prompt": "P2"}, {"id": "q3", "prompt": "P3"}],
        starter_files={"Task.java": ""}, version=1, test_suite_version="v1.0.0"
    )
    db.add(template)

    project = StudentProject(
        id=1, user_id=1, template_id=1, status="in_progress", current_milestone_index=0,
        workspace_version=1, workspace_manifest={}, rubric_scores={}, defense_submission={}
    )
    db.add(project)
    db.commit()

    yield {"db": db, "project": project, "template": template, "user": user}

    db.close()
    shutil.rmtree(temp_dir, ignore_errors=True)

def test_feature_milestone_emits_transfer_evidence(test_env):
    db = test_env["db"]

    attempt = ProjectMilestoneAttempt(
        student_project_id=1,
        milestone_index=0,
        milestone_version=1,
        test_suite_version="v1.0.0",
        milestone_type="feature_implementation",
        passed=True,
        functional_score=1.0,
        rubric_score=0.85,
        hint_level_unlocked=0,
        is_infrastructure_failure=False,
        hidden_tests_passed=5,
        hidden_tests_total=5,
        test_output={"status": "PASSED"}
    )
    db.add(attempt)
    db.commit()

    emitted = emit_project_cui_evidence_server_derived(db, attempt.id, current_user_id=1)
    assert emitted is True

    # Check ledger
    ledger = db.query(ProjectCUIEvidenceLedger).filter_by(milestone_attempt_id=attempt.id).first()
    assert ledger is not None
    assert ledger.evidence_type == "transfer"
    assert ledger.concept_id == "d1_w1d1_c1"
    assert ledger.emitted_score == 1.0

    # Check understanding record created
    rec = db.query(ConceptUnderstandingRecord).filter_by(user_id=1, concept_id="d1_w1d1_c1").first()
    assert rec is not None
    assert rec.transfer_score == 1.0

def test_fault_repair_requires_both_reproduction_and_repair(test_env):
    db = test_env["db"]

    # Attempt with repair = True but defect_reproduced_pre_patch = False
    attempt_no_repro = ProjectMilestoneAttempt(
        student_project_id=1,
        milestone_index=1,
        milestone_version=1,
        test_suite_version="v1.0.0",
        milestone_type="fault_repair",
        passed=True,
        functional_score=1.0,
        rubric_score=0.85,
        defect_reproduced_pre_patch=False,  # Failed reproduction!
        defect_repaired_post_patch=True,
        is_infrastructure_failure=False,
        hidden_tests_passed=5,
        hidden_tests_total=5,
        test_output={}
    )
    db.add(attempt_no_repro)
    db.commit()

    # Must NOT emit evidence because pre-patch defect was not reproduced!
    emitted = emit_project_cui_evidence_server_derived(db, attempt_no_repro.id, current_user_id=1)
    assert emitted is False
    assert db.query(ProjectCUIEvidenceLedger).filter_by(milestone_attempt_id=attempt_no_repro.id).first() is None

    # Attempt with BOTH reproduction and repair = True
    attempt_valid = ProjectMilestoneAttempt(
        student_project_id=1,
        milestone_index=1,
        milestone_version=1,
        test_suite_version="v1.0.0",
        milestone_type="fault_repair",
        passed=True,
        functional_score=0.90,
        rubric_score=0.80,
        hint_level_unlocked=1,
        defect_reproduced_pre_patch=True,   # Both verified!
        defect_repaired_post_patch=True,
        is_infrastructure_failure=False,
        hidden_tests_passed=5,
        hidden_tests_total=5,
        test_output={}
    )
    db.add(attempt_valid)
    db.commit()

    emitted_valid = emit_project_cui_evidence_server_derived(db, attempt_valid.id, current_user_id=1)
    assert emitted_valid is True

    ledger = db.query(ProjectCUIEvidenceLedger).filter_by(milestone_attempt_id=attempt_valid.id).first()
    assert ledger is not None
    assert ledger.evidence_type == "debug"
    assert ledger.emitted_score == 0.90

def test_infrastructure_failure_zero_cui_bypass(test_env):
    db = test_env["db"]

    attempt_infra = ProjectMilestoneAttempt(
        student_project_id=1,
        milestone_index=0,
        milestone_version=1,
        test_suite_version="v1.0.0",
        milestone_type="feature_implementation",
        passed=False,
        functional_score=0.0,
        rubric_score=0.0,
        is_infrastructure_failure=True,  # Docker failure
        hidden_tests_passed=0,
        hidden_tests_total=5,
        test_output={"error": "DOCKER_UNAVAILABLE"}
    )
    db.add(attempt_infra)
    db.commit()

    emitted = emit_project_cui_evidence_server_derived(db, attempt_infra.id, current_user_id=1)
    assert emitted is False
    assert db.query(ProjectCUIEvidenceLedger).filter_by(milestone_attempt_id=attempt_infra.id).first() is None

def test_version_mismatch_rejects_cui_emission(test_env):
    db = test_env["db"]

    # Attempt with obsolete milestone version
    attempt_stale = ProjectMilestoneAttempt(
        student_project_id=1,
        milestone_index=0,
        milestone_version=999,  # Mismatched template version
        test_suite_version="v1.0.0",
        milestone_type="feature_implementation",
        passed=True,
        functional_score=1.0,
        rubric_score=0.85,
        is_infrastructure_failure=False,
        hidden_tests_passed=5,
        hidden_tests_total=5,
        test_output={}
    )
    db.add(attempt_stale)
    db.commit()

    with pytest.raises(SecurityViolationException, match="does not match template version"):
        emit_project_cui_evidence_server_derived(db, attempt_stale.id, current_user_id=1)
