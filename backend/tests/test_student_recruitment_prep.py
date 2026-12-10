import pytest
from datetime import datetime, timezone
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.models.user import User
from app.models.college import College
from app.models.domain import Domain
from app.models.profile import Profile
from app.models.understanding import ConceptUnderstandingRecord
from app.models.curriculum import Concept
from app.models.project import ProjectTemplate, StudentProject, ProjectCredential
from app.models.company import (
    Company,
    RecruitmentRequest,
    RecruitmentShortlist,
    ShortlistCandidate,
    StudentRecruitmentPreparation,
    StudentRecruitmentTopicProgress,
    StudentRecruitmentMockInterview,
)
from app.services import recruitment_service


def test_student_recruitment_preparation_three_distinct_jds(db_session: Session, client: TestClient):
    """
    Integration verification of JD-specific preparation & factual ATS resume
    across 3 distinct job profiles:
    1. Data Analyst
    2. Python Developer
    3. AI/ML Engineer
    """
    db = db_session
    # 1. Setup Student with authentic profile and platform evidence
    college = College(name="Tech Institute of Science", college_code="TIS01", city="Bengaluru", status="active")
    db.add(college)
    db.commit()
    db.refresh(college)

    student = User(
        email="shreya.candidate@tis.edu",
        full_name="Shreya Sharma",
        role="student",
        hashed_password="hashed_pwd_placeholder",
        college_id=college.id,
        consent_given=True,
    )
    db.add(student)

    hr_user = User(
        email="hr.lead@campus.org",
        full_name="HR Director",
        role="hr",
        hashed_password="hashed_pwd_placeholder",
        consent_given=True,
    )
    db.add(hr_user)
    db.commit()
    db.refresh(student)
    db.refresh(hr_user)

    company = Company(
        name="Global Tech Solutions",
        slug="global-tech-solutions",
        website="https://globaltech.example.com",
        industry="Technology",
        description="Software development enterprise",
        created_by_user_id=hr_user.id,
        is_verified=True,
    )
    db.add(company)
    db.commit()
    db.refresh(company)

    # Student Profile: Knows Python & SQL well; has not learned PyTorch or MLOps
    profile = Profile(
        user_id=student.id,
        college_name="Tech Institute of Science",
        course="B.Tech Computer Science",
        year_of_study=4,
        skills=["Python", "SQL", "Git"],
        self_rated_skills={"Python": "Advanced", "SQL": "Intermediate", "FastAPI": "Basic"},
        interests=["Data Science", "Backend"],
        target_role="Software Engineer",
        hours_per_week=20,
    )
    db.add(profile)

    # Ensure Domain exists
    domain = db.query(Domain).first()
    if not domain:
        domain = Domain(name="Software Engineering", slug="software-engineering", description="Engineering")
        db.add(domain)
        db.commit()
        db.refresh(domain)

    # Concept & CUI records
    first_concept = db.query(Concept).first()
    if not first_concept:
        # Create week, day, concept
        from app.models.curriculum import CurriculumWeek, CurriculumDay
        cw = CurriculumWeek(domain_id=domain.id, week_number=1, title="Python Intro", goal="Learn python")
        db.add(cw)
        db.commit()
        db.refresh(cw)
        cd = CurriculumDay(week_id=cw.id, day_number=1, title="Python Core", goal="Core")
        db.add(cd)
        db.commit()
        db.refresh(cd)
        first_concept = Concept(id="py-core-1", day_id=cd.id, title="Python Fundamentals")
        db.add(first_concept)
        db.commit()
        db.refresh(first_concept)

    cui_py = ConceptUnderstandingRecord(
        user_id=student.id,
        concept_id=first_concept.id,
        cui=0.88,
        mastery_status="VERIFIED_MASTERED",
    )
    db.add(cui_py)

    # Project Template & Student Project
    template = db.query(ProjectTemplate).first()
    if not template:
        template = ProjectTemplate(
            domain_id=domain.id,
            slug="automated-data-pipeline",
            title="Automated Data Pipeline Engine",
            summary="Scalable pipeline written in Python and SQL for streaming aggregations.",
            problem_statement="Build streaming aggregation pipeline",
            prerequisites=["Python", "SQL", "Pandas"],
            defense_questions=[
                {
                    "question": "How do you handle backpressure?",
                    "talking_points": ["Buffer limits", "Flow control"],
                    "tricky_follow_up": "What if consumers stall?",
                }
            ],
        )
        db.add(template)
        db.commit()
        db.refresh(template)

    proj = StudentProject(
        user_id=student.id,
        template_id=template.id,
        status="completed",
        rubric_scores={"architecture": 95, "testing": 90},
    )
    db.add(proj)
    db.commit()
    db.refresh(proj)

    cred = ProjectCredential(
        credential_id="CRED-OPP-9921",
        student_project_id=proj.id,
        key_id="k1",
        project_template_version=1,
        test_suite_version="v1.0.0",
        user_public_id=str(student.id),
        evidence_digest="sha256:digest123",
        test_results_digest="sha256:tests123",
        rubric_evidence_digest="sha256:rubric123",
        verification_tier="verified",
        canonical_payload="{}",
        hmac_signature="sig_abc123_tamper_evident",
        expires_at=datetime.now(timezone.utc),
    )
    db.add(cred)
    db.commit()

    # -------------------------------------------------------------------------
    # JD 1: Data Analyst
    # Requirements: SQL, Python, Pandas, Tableau, Statistics
    # -------------------------------------------------------------------------
    jd_da = RecruitmentRequest(
        company_id=company.id,
        hr_user_id=hr_user.id,
        title="Junior Data Analyst",
        description="Seeking an analytical thinker to query high-volume databases, prepare reports, and build dashboards.",
        location="Bengaluru",
        employment_type="full_time",
        college_scope="all",
        required_skills=["SQL", "Python", "Pandas"],
        optional_skills=["Tableau", "Statistics"],
        tools_technologies=["PostgreSQL", "PowerBI"],
        matching_threshold=70.0,
        status="active",
    )
    db.add(jd_da)

    # -------------------------------------------------------------------------
    # JD 2: Python Backend Developer
    # Requirements: Python, FastAPI, PostgreSQL, Docker, Redis
    # -------------------------------------------------------------------------
    jd_py = RecruitmentRequest(
        company_id=company.id,
        hr_user_id=hr_user.id,
        title="Python Backend Developer",
        description="Design and maintain asynchronous microservices, REST APIs, and database migrations.",
        location="Remote",
        employment_type="full_time",
        college_scope="all",
        required_skills=["Python", "FastAPI", "Redis"],
        optional_skills=["Docker", "PostgreSQL"],
        tools_technologies=["Git", "Pytest", "FastAPI"],
        matching_threshold=70.0,
        status="active",
    )
    db.add(jd_py)

    # -------------------------------------------------------------------------
    # JD 3: AI / ML Engineer
    # Requirements: Python, PyTorch, Scikit-Learn, MLOps, NLP
    # -------------------------------------------------------------------------
    jd_ml = RecruitmentRequest(
        company_id=company.id,
        hr_user_id=hr_user.id,
        title="AI / ML Engineer",
        description="Build and evaluate deep learning architectures, fine-tune transformer models, and optimize inference.",
        location="Hyderabad",
        employment_type="full_time",
        college_scope="all",
        required_skills=["PyTorch", "Scikit-Learn", "Python"],
        optional_skills=["MLOps", "NLP"],
        tools_technologies=["Docker", "CUDA"],
        matching_threshold=65.0,
        status="active",
    )
    db.add(jd_ml)
    db.commit()
    db.refresh(jd_da)
    db.refresh(jd_py)
    db.refresh(jd_ml)

    # Shortlist student for all 3 drives to test individual preparation flows
    for jd_req in [jd_da, jd_py, jd_ml]:
        sl = RecruitmentShortlist(
            recruitment_request_id=jd_req.id,
            company_id=company.id,
            submitted_by_hr_id=hr_user.id,
            status="approved",
        )
        db.add(sl)
        db.commit()
        db.refresh(sl)

        cand = ShortlistCandidate(
            shortlist_id=sl.id,
            recruitment_request_id=jd_req.id,
            student_id=student.id,
            match_score=85.0,
            matched_skills=["Python", "SQL"],
            missing_skills=["PyTorch", "Docker"],
            status="approved",
        )
        db.add(cand)
        db.commit()

    # -------------------------------------------------------------------------
    # VERIFICATION 1: Skill Gap Classification Across 3 Distinct JDs
    # -------------------------------------------------------------------------
    auth_data = recruitment_service._get_student_authentic_portfolio_data(db, student)

    # Data Analyst gaps
    gaps_da = recruitment_service.classify_student_skills_for_jd(jd_da, auth_data)
    # Python & SQL should be in revision/strengthen because student has CUI & project
    da_rev_skills = [s["skill"] for s in gaps_da["revision"]]
    assert any("Python" in s or "SQL" in s for s in da_rev_skills), "Python/SQL should be classified as Revision/Strengthen"
    # Tableau / PowerBI / Pandas should be in learn or strengthen
    da_learn_skills = [s["skill"] for s in gaps_da["learn"]]
    assert len(da_learn_skills) > 0, "Missing tools like Tableau/PowerBI must be in learn"

    # Python Developer gaps
    gaps_py = recruitment_service.classify_student_skills_for_jd(jd_py, auth_data)
    # Python is verified in project -> Revision
    py_rev_skills = [s["skill"] for s in gaps_py["revision"]]
    assert any("Python" in s for s in py_rev_skills)
    # Redis is required with no evidence -> High Priority Learn
    py_learn_skills = [s["skill"] for s in gaps_py["learn"]]
    assert any("Redis" in s for s in py_learn_skills)
    # Optional Docker -> Medium Priority Strengthen
    py_str_skills = [s["skill"] for s in gaps_py["strengthen"]]
    assert any("Docker" in s for s in py_str_skills)

    # AI/ML Engineer gaps
    gaps_ml = recruitment_service.classify_student_skills_for_jd(jd_ml, auth_data)
    # PyTorch and Scikit-Learn have NO student evidence -> High Priority Learn
    ml_learn_skills = [s["skill"] for s in gaps_ml["learn"]]
    assert any("PyTorch" in s or "Scikit-Learn" in s for s in ml_learn_skills)

    # -------------------------------------------------------------------------
    # VERIFICATION 2: End-to-End Preparation Roadmap Generation
    # -------------------------------------------------------------------------
    roadmap_res = recruitment_service.generate_preparation_roadmap(db, student, jd_da.id)
    assert roadmap_res["job_title"] == "Junior Data Analyst"
    assert "modules" in roadmap_res
    assert len(roadmap_res["modules"]) >= 2
    # Module 1 addresses foundational learn gaps
    mod1 = roadmap_res["modules"][0]
    assert "topics" in mod1 and len(mod1["topics"]) > 0
    assert "learning_objectives" in mod1

    # -------------------------------------------------------------------------
    # VERIFICATION 3: ATS One-Page Factual Resume Generation & Edit Preservation
    # -------------------------------------------------------------------------
    resume_res = recruitment_service.generate_jd_tailored_resume(db, student, jd_da.id)
    assert resume_res["student_name"] == "Shreya Sharma"
    assert resume_res["email"] == "shreya.candidate@tis.edu"
    assert resume_res["target_role"] == "Junior Data Analyst"
    assert "Languages & Runtimes" in resume_res["technical_skills"] or "Technical Skills" in resume_res["technical_skills"]
    assert len(resume_res["projects"]) >= 1
    assert resume_res["projects"][0]["has_credential"] is True
    assert resume_res["projects"][0]["credential_id"] == "CRED-OPP-9921"
    # Never fabricates: student has not approved yet
    assert resume_res["approved_by_student"] is False

    # Student modifies resume summary & phone
    from app.schemas.recruitment import ResumeUpdateRequest, ResumeExternalItem
    update_payload = ResumeUpdateRequest(
        professional_summary="Analytical Computer Science student with practical data pipeline milestone execution.",
        phone="+91 9988776655",
        location="Bengaluru, Karnataka",
    )
    updated_resume = recruitment_service.update_student_tailored_resume(db, student, jd_da.id, update_payload)
    assert updated_resume["phone"] == "+91 9988776655"
    assert updated_resume["professional_summary"] == "Analytical Computer Science student with practical data pipeline milestone execution."

    # Regenerate specific section (projects) without wiping custom summary and phone!
    recruitment_service.regenerate_resume_section(db, student, jd_da.id, "projects")
    persisted_resume = recruitment_service.get_student_tailored_resume(db, student, jd_da.id)
    assert persisted_resume["phone"] == "+91 9988776655", "Phone edit must be preserved!"
    assert persisted_resume["professional_summary"] == "Analytical Computer Science student with practical data pipeline milestone execution.", "Summary edit must be preserved!"

    # Append external experience tagged verified: False
    ext_item = ResumeExternalItem(
        type="project",
        title="Open Source Kaggle Benchmark",
        subtitle="Independent Research",
        description="Benchmarked gradient boosted trees on tabular loan dataset.",
        technologies=["Python", "XGBoost"],
        bullets=["Achieved 0.89 AUC ROC on test split."],
        verified=False,
    )
    res_with_ext = recruitment_service.add_resume_external_item(db, student, jd_da.id, ext_item)
    assert len(res_with_ext["external_experience"]) == 1
    assert res_with_ext["external_experience"][0]["verified"] is False, "External additions must be tagged unverified"

    # Explicit student approval
    recruitment_service.approve_student_resume(db, student, jd_da.id)
    approved_res = recruitment_service.get_student_tailored_resume(db, student, jd_da.id)
    assert approved_res["approved_by_student"] is True

    # -------------------------------------------------------------------------
    # VERIFICATION 4: P1 Learn & Practice + Project Defense
    # -------------------------------------------------------------------------
    topic_mod = recruitment_service.get_topic_learning_module(db, student, jd_da.id, "SQL")
    assert topic_mod["topic_key"] == "SQL"
    assert "concept_explanation" in topic_mod and len(topic_mod["concept_explanation"]) > 20
    assert "examples" in topic_mod and len(topic_mod["examples"]) > 0
    assert topic_mod["visual_diagram"] is not None
    assert len(topic_mod["practice_questions"]) > 0

    # Submit practice answer
    from app.schemas.recruitment import PracticeSubmissionRequest
    sub_payload = PracticeSubmissionRequest(
        topic_key="SQL",
        question_id=topic_mod["practice_questions"][0]["id"],
        submission="SELECT customer_id, COUNT(order_id) FROM orders GROUP BY customer_id HAVING COUNT(order_id) > 2;",
    )
    eval_res = recruitment_service.evaluate_practice_attempt(db, student, jd_da.id, sub_payload)
    assert eval_res["passed"] is True
    assert eval_res["score"] >= 80.0
    assert "feedback" in eval_res
    assert "ideal_solution" in eval_res

    # Project defense guide
    def_guides = recruitment_service.get_project_defense_guide(db, student, jd_da.id)
    assert len(def_guides) >= 1
    assert def_guides[0]["project_title"] == "Automated Data Pipeline Engine"
    assert len(def_guides[0]["tech_stack_justification"]) > 0
    assert len(def_guides[0]["defense_questions"]) > 0

    # -------------------------------------------------------------------------
    # VERIFICATION 5: P2 Mock Interview Simulator
    # -------------------------------------------------------------------------
    mock_session = recruitment_service.start_mock_interview(db, student, jd_da.id, round_type="technical")
    assert mock_session.status == "in_progress"
    assert len(mock_session.questions) >= 2

    # Submit answer to question 0
    from app.schemas.recruitment import MockInterviewSubmitRequest
    ans_payload = MockInterviewSubmitRequest(
        session_id=mock_session.id,
        question_index=0,
        answer="I analyze B-Tree indexing, table scan bottlenecks, and transaction isolation levels. In my data pipeline project, using proper indexing and composite keys reduced execution time by 40% and prevented query timeouts.",
    )
    eval_ans = recruitment_service.evaluate_mock_interview_answer(db, student, mock_session.id, ans_payload)
    assert eval_ans["accuracy_score"] >= 70.0
    assert eval_ans["reasoning_score"] >= 70.0
    assert eval_ans["overall_score"] >= 70.0
    assert "feedback" in eval_ans
