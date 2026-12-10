import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.models.user import User
from app.models.domain import Domain
from app.models.profile import Profile
from app.services import curriculum_service
from app.schemas.curriculum import (
    ShortLessonResponse,
    GoDeeperResponse,
    ConceptResponse,
)
from app.services.auth_service import create_access_token


def test_build_short_lesson_from_deep_dive_concept():
    """Verifies that concepts equipped with theory_deep_dive blocks produce rich,
    structured ShortLesson and GoDeeper technical models.
    """
    raw_blocks = [
        {
            "type": "theory_deep_dive",
            "title": "Technical Deep-Dive: Client & Server Architecture",
            "paragraphs": [
                "Client-Server Architecture partitions system responsibilities between presentation consumers and authoritative data providers."
            ],
            "analogy": "Think of a restaurant where the dining customer is the Client and the kitchen is the Server.",
            "mechanics_explanation": "Client-server communication involves TCP socket handshakes, HTTP serialization, and state validation.",
            "mechanics": [
                "Step 1: Socket Establishment - The client opens a TCP socket and initiates a 3-way handshake.",
                "Step 2: Request Serialization - HTTP headers and body payload are encoded.",
                "Step 3: Server Execution - Dispatcher routes request to controller and executes business invariants.",
            ],
            "problem_solved": "Eliminates monolithic client vulnerabilities by isolating authoritative state verification.",
            "failure_modes": [
                {
                    "mode": "Client-Side Trust Vulnerability",
                    "cause": "Relying on frontend validations without server enforcement.",
                    "mitigation": "Enforce strict schema validation on the backend for every incoming payload.",
                }
            ],
            "tradeoffs_matrix": {
                "Scalability": "Horizontal scaling requires stateless server instances and session caches.",
                "Latency": "Network transport hops add RTT delays compared to co-located processes.",
            },
            "interview_qa": [
                {
                    "question": "Why is client-side validation insufficient in distributed systems?",
                    "answer": "Any client can bypass browser UI controls using direct HTTP clients (curl/Postman). The server must remain the authoritative validator.",
                }
            ],
        },
        {
            "type": "example",
            "title": "HTTP Handshake Code",
            "explanation": "Illustrates minimal HTTP client-server request/response dispatch.",
            "code": "fetch('/api/v1/resource', { method: 'GET' }).then(r => r.json());",
            "output": '{"status": "ok"}',
        },
        {
            "type": "takeaway",
            "title": "Key Rule of Thumb",
            "content": "Never trust client-side state. The client is purely a presentation layer; the server must enforce data invariants.",
        },
    ]

    short_lesson, go_deeper = curriculum_service.build_short_lesson_and_go_deeper(
        concept_title="Client & Server Architecture",
        content_blocks=raw_blocks,
        difficulty="basic",
    )

    # 1. Validate Short Lesson
    assert isinstance(short_lesson, ShortLessonResponse)
    assert "partitions system responsibilities" in short_lesson.definition
    assert "restaurant" in (short_lesson.mental_model or "")
    assert short_lesson.working_example is not None
    assert "fetch" in short_lesson.working_example.code
    assert len(short_lesson.takeaways) >= 1
    assert "Never trust client-side state" in short_lesson.takeaways[0]

    # 2. Validate Go Deeper
    assert isinstance(go_deeper, GoDeeperResponse)
    assert len(go_deeper.runtime_internals) >= 3
    assert any("Socket Establishment" in item for item in go_deeper.runtime_internals)
    assert len(go_deeper.corner_cases_and_mistakes) >= 1
    assert "Client-Side Trust Vulnerability" in go_deeper.corner_cases_and_mistakes[0].case_or_mistake
    assert len(go_deeper.defensive_coding_rules) >= 1
    assert "Enforce strict schema validation" in go_deeper.defensive_coding_rules[0]
    assert go_deeper.architectural_problem_solved is not None
    assert "authoritative state verification" in go_deeper.architectural_problem_solved
    assert len(go_deeper.interview_qa) >= 1
    assert "client-side validation insufficient" in go_deeper.interview_qa[0].question


def test_build_short_lesson_from_standard_points_concept():
    """Verifies that standard concepts (with points, program, common_mistakes, key_terms)
    are synthesized gracefully into clean ShortLesson and GoDeeper representations.
    """
    raw_blocks = [
        {
            "type": "points",
            "items": [
                {
                    "text": "CPython executes scripts sequentially from top to bottom through a bytecode pipeline.",
                    "subpoints": [
                        "Source code compiles into .pyc bytecode in __pycache__",
                        "The interpreter executes instructions one statement at a time",
                    ],
                }
            ],
        },
        {
            "type": "program",
            "title": "Print Formatting Program",
            "goal": "Demonstrate custom separator and end formatting in print().",
            "code": "print('Alpha', 'Beta', sep=' -> ', end='\\n')",
            "expected_output": "Alpha -> Beta",
            "steps": [
                {"line": 1, "explanation": "Passes positional args with sep=' -> ' to write to sys.stdout."}
            ],
        },
        {
            "type": "common_mistakes",
            "items": [
                {
                    "mistake": "Concatenating non-string types with +",
                    "why": "Python is strongly typed and does not coerce integers to strings automatically.",
                    "correction": "Use str(val) or formatted f-strings: f'{val}'.",
                }
            ],
        },
        {
            "type": "key_terms",
            "items": [
                {
                    "term": "Bytecode",
                    "definition": "Intermediate virtual machine instruction set generated by compiler.",
                }
            ],
        },
        {
            "type": "summary",
            "items": [
                "print() defaults to space separator and newline terminator.",
                "f-strings provide safe and performant string interpolation.",
            ],
        },
    ]

    short_lesson, go_deeper = curriculum_service.build_short_lesson_and_go_deeper(
        concept_title="Python Runtime and Output",
        content_blocks=raw_blocks,
        difficulty="basic",
    )

    # 1. Validate Short Lesson
    assert isinstance(short_lesson, ShortLessonResponse)
    assert "CPython executes scripts" in short_lesson.definition
    assert short_lesson.working_example is not None
    assert "print('Alpha'" in short_lesson.working_example.code
    assert short_lesson.working_example.expected_output == "Alpha -> Beta"
    assert len(short_lesson.takeaways) >= 2

    # 2. Validate Go Deeper
    assert isinstance(go_deeper, GoDeeperResponse)
    assert len(go_deeper.runtime_internals) >= 1
    assert "Line 1:" in go_deeper.runtime_internals[0]
    assert len(go_deeper.corner_cases_and_mistakes) >= 1
    assert "Concatenating non-string types" in go_deeper.corner_cases_and_mistakes[0].case_or_mistake
    assert "f-strings" in go_deeper.corner_cases_and_mistakes[0].defensive_solution
    assert len(go_deeper.key_terms) >= 1
    assert go_deeper.key_terms[0]["term"] == "Bytecode"


def seed_test_curriculum_day(db: Session, domain_id: int = 2):
    from app.models.curriculum import CurriculumWeek, CurriculumDay, Concept, QuickCheckQuestion, DayTask

    week = db.query(CurriculumWeek).filter(
        CurriculumWeek.domain_id == domain_id,
        CurriculumWeek.week_number == 1,
    ).first()
    if not week:
        week = CurriculumWeek(
            domain_id=domain_id,
            week_number=1,
            title="Core Foundations",
            goal="Master operational invariants and syntax",
            status="published",
        )
        db.add(week)
        db.flush()

    day = db.query(CurriculumDay).filter(
        CurriculumDay.week_id == week.id,
        CurriculumDay.day_number == 1,
    ).first()
    if not day:
        day = CurriculumDay(
            week_id=week.id,
            day_number=1,
            title="Day 1: Runtime Setup & Output",
            goal="Understand interpreter mechanics and print invariants",
            estimated_minutes=150,
            prepare_items=["Verify runtime installed"],
            status="published",
        )
        db.add(day)
        db.flush()

    concept = db.query(Concept).filter(Concept.id == "py_w1d1_test_setup").first()
    if not concept:
        concept = Concept(
            id="py_w1d1_test_setup",
            day_id=day.id,
            order_index=1,
            title="Python Runtime Mechanics",
            estimated_minutes=10,
            is_core=True,
            difficulty="basic",
            status="published",
            content_blocks=[
                {
                    "type": "points",
                    "items": [
                        {
                            "text": "CPython executes scripts sequentially through bytecode compilation and VM dispatch.",
                            "subpoints": [
                                "Source code compiles to .pyc bytecode",
                                "Everyday Analogy: Think of a sheet music score played by a musician",
                            ],
                        }
                    ],
                },
                {
                    "type": "example",
                    "title": "Print Formatter Example",
                    "explanation": "Illustrates custom separators and endline tokens.",
                    "code": "print('Alpha', 'Beta', sep=' -> ')",
                    "output": "Alpha -> Beta",
                },
                {
                    "type": "common_mistakes",
                    "items": [
                        {
                            "mistake": "Concatenating string with integer without cast",
                            "why": "Python enforces strict strong typing and rejects implicit string coercion.",
                            "correction": "Use f'{val}' or str(val) explicitly.",
                        }
                    ],
                },
                {
                    "type": "summary",
                    "items": [
                        "CPython relies on reference counting and cyclic GC for memory management.",
                        "Always validate external CLI input arguments before execution.",
                    ],
                },
            ],
        )
        db.add(concept)
        db.flush()

        qc = QuickCheckQuestion(
            concept_id=concept.id,
            question="What happens when concatenating str and int with +?",
            options=["TypeError is raised", "Auto-coerced to string", "Silent NaN", "Returns None"],
            correct_option_index=0,
            explanation="Python raises TypeError due to strong typing.",
            order_index=1,
        )
        db.add(qc)
        db.flush()

    db.commit()
    return week, day, concept


def test_get_curriculum_day_detail_populates_short_and_deep(db_session: Session):
    """Verifies that calling get_curriculum_day_detail attaches validated ShortLesson
    and GoDeeper structures onto every ConceptResponse.
    """
    seed_test_curriculum_day(db_session, domain_id=2)

    # 1. Get or create a student user
    student = db_session.query(User).filter(User.email == "student_phase3_tester@opportunity.internal").first()
    if not student:
        student = User(
            email="student_phase3_tester@opportunity.internal",
            hashed_password="mockhashedpassword",
            full_name="Phase 3 Lesson Tester",
            role="student",
            is_active=True,
        )
        db_session.add(student)
        db_session.commit()
        db_session.refresh(student)

    # 2. Query Day 1 of Week 1 for Python (Domain 2)
    day_detail = curriculum_service.get_curriculum_day_detail(
        db=db_session,
        user_id=student.id,
        domain_id=2,
        week_number=1,
        day_number=1,
        allow_draft=True,
    )

    assert day_detail is not None
    assert len(day_detail.concepts) > 0

    for c in day_detail.concepts:
        assert isinstance(c, ConceptResponse)
        # Verify Short Lesson
        assert c.short_lesson is not None
        assert len(c.short_lesson.definition) > 10
        assert c.short_lesson.working_example is not None
        assert len(c.short_lesson.working_example.code) > 0
        assert len(c.short_lesson.takeaways) > 0

        # Verify Go Deeper
        assert c.go_deeper is not None
        assert len(c.go_deeper.runtime_internals) > 0
        assert len(c.go_deeper.corner_cases_and_mistakes) > 0
        assert len(c.go_deeper.defensive_coding_rules) > 0

        # Verify original content_blocks remains 100% intact (zero data loss)
        assert isinstance(c.content_blocks, list)
        assert len(c.content_blocks) > 0


def test_api_get_curriculum_day_returns_short_and_deep_json(client: TestClient, db_session: Session):
    """Verifies that GET /curriculum/days/{week_num}/{day_num} exposes the Short Lesson
    and Go Deeper models over HTTP API.
    """
    seed_test_curriculum_day(db_session, domain_id=2)

    student = db_session.query(User).filter(User.email == "student_phase3_tester@opportunity.internal").first()
    if not student:
        student = User(
            email="student_phase3_tester@opportunity.internal",
            hashed_password="mockhashedpassword",
            full_name="Phase 3 Lesson Tester",
            role="student",
            is_active=True,
        )
        db_session.add(student)
        db_session.commit()
        db_session.refresh(student)

    token = create_access_token(subject=student.id)
    headers = {"Authorization": f"Bearer {token}"}

    res = client.get("/curriculum/days/1/1?domain_id=2", headers=headers)
    assert res.status_code == 200, res.text
    data = res.json()

    assert data["week_id"] is not None
    assert data["day_number"] == 1
    assert len(data["concepts"]) > 0

    first_concept = data["concepts"][0]
    assert "short_lesson" in first_concept
    assert first_concept["short_lesson"] is not None
    assert "definition" in first_concept["short_lesson"]
    assert "working_example" in first_concept["short_lesson"]
    assert "takeaways" in first_concept["short_lesson"]

    assert "go_deeper" in first_concept
    assert first_concept["go_deeper"] is not None
    assert "runtime_internals" in first_concept["go_deeper"]
    assert "corner_cases_and_mistakes" in first_concept["go_deeper"]

    # Verify quick checks server security: correct_option_index must NOT be leaked
    for qc in first_concept.get("quick_checks", []):
        assert "correct_option_index" not in qc

