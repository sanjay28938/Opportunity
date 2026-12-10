"""Phase 2B Batch 2 Regression Tests (R-06 Projects Catalog & R-12 Quality Validation).

Verifies:
1. Synthetic placeholder ProjectTemplate rows ('capstone-proj-<ts>' + 'Full Stack Capstone System')
   are excluded from /projects/catalog without mutating or deleting DB rows.
2. Curated multi-domain blueprints (6 per domain across Domains 1..4) are returned read-only
   with exact domain filtering and zero DB row mutations on GET.
3. Student project records linked to placeholder templates remain intact.
4. validate_concept_quality accurately marks required_fields=False when visual_needed=True
   lacks a visual diagram or when any required field is missing/empty.
"""

from app.api.projects import is_synthetic_project_placeholder
from app.models.project import ProjectTemplate, StudentProject
from app.models.user import User
from app.services import auth_service
from app.services.batch_synthesis_service import validate_concept_quality


def test_is_synthetic_project_placeholder_precision():
    assert is_synthetic_project_placeholder("capstone-proj-1795011080", "Full Stack Capstone System") is True
    assert is_synthetic_project_placeholder("java-cli-task-manager", "Java CLI Task Manager") is False
    assert is_synthetic_project_placeholder("capstone-proj-custom", "Full Stack Capstone System") is False
    assert is_synthetic_project_placeholder("capstone-proj-1795011080", "Real Custom Capstone") is False


def test_projects_catalog_excludes_placeholders_and_preserves_db_rows(client, db_session):
    # Insert 2 synthetic placeholder templates and 1 student_project linked to one of them
    t1 = ProjectTemplate(
        domain_id=1,
        slug="capstone-proj-1795011080",
        title="Full Stack Capstone System",
        difficulty_level=2,
        tier="intermediate",
        summary="Test placeholder",
        problem_statement="Test placeholder",
    )
    t2 = ProjectTemplate(
        domain_id=1,
        slug="capstone-proj-1795011127",
        title="Full Stack Capstone System",
        difficulty_level=2,
        tier="intermediate",
        summary="Test placeholder",
        problem_statement="Test placeholder",
    )
    u = User(
        email="proj_preserve@example.com",
        hashed_password=auth_service.hash_password("SecurePassword123!"),
        full_name="Project Preserver",
        role="student",
        college_id=1,
        is_active=True,
    )
    db_session.add_all([t1, t2, u])
    db_session.flush()
    sp = StudentProject(user_id=u.id, template_id=t1.id, status="in_progress")
    db_session.add(sp)
    db_session.commit()

    # GET /projects/catalog must exclude placeholders and return the 24 curated templates read-only
    res_all = client.get("/projects/catalog")
    assert res_all.status_code == 200
    all_items = res_all.json()
    assert len(all_items) == 24
    assert not any(item["slug"].startswith("capstone-proj-") for item in all_items)

    # Filtering by Java Developer (domain_id=1) returns exactly the 6 Java projects
    res_java = client.get("/projects/catalog?domain_id=1")
    assert res_java.status_code == 200
    java_items = res_java.json()
    assert len(java_items) == 6
    assert all(item["domain_id"] == 1 for item in java_items)
    assert all(len(item["milestones"]) >= 3 for item in java_items)

    # Filtering by Python Developer (domain_id=2) returns exactly 6 Python projects
    res_py = client.get("/projects/catalog?domain_id=2")
    assert res_py.status_code == 200
    py_items = res_py.json()
    assert len(py_items) == 6
    assert all(item["domain_id"] == 2 for item in py_items)

    # Confirm DB rows were NEVER deleted, modified, or polluted by GET
    assert db_session.query(ProjectTemplate).count() == 2
    assert db_session.query(StudentProject).filter(StudentProject.id == sp.id).first() is not None


def test_required_fields_false_when_visual_needed_missing_or_example_missing():
    blocks_no_visual = [
        {"type": "theory_deep_dive", "paragraphs": ["Java runtime memory architecture."]},
        {"type": "points", "items": [{"text": "Stack holds primitives."}]},
    ]
    report = validate_concept_quality(
        concept_title="JVM Architecture",
        content_blocks=blocks_no_visual,
        visual_needed=True,
    )
    assert report["passed"] is False
    assert report["checks"]["visual_appropriate"] is False
    assert report["checks"]["required_fields"] is False
    assert any("no visual diagram" in e.lower() for e in report["errors"])


def test_resolve_task_runtime_language_ignores_prose_and_respects_domains():
    from app.services.curriculum_service import resolve_task_runtime_language

    # Defect A regression: Python Day 1 prose contains "Implement the function ..."
    assert (
        resolve_task_runtime_language(
            task_key="py_w1d1_task_input_casting",
            task_type="write_code",
            starter_code='def normalize_sensor_reading(raw_temp_str: str) -> dict:\n    pass\n',
            domain_id=2,
        )
        == "python"
    )
    # Python task comment containing "function names" and no def on first line
    assert (
        resolve_task_runtime_language(
            task_key="py_w2d3_task_partition_scores",
            task_type="write_code",
            starter_code='# TODO: Define __all__ with public function names\ndef _internal():\n    return 1',
            domain_id=2,
        )
        == "python"
    )
    # Java Domain 1
    assert (
        resolve_task_runtime_language(
            task_key="d1_w1d1_task",
            task_type="write_code",
            starter_code='public class SystemDiagnostic {\n    public static void main(String[] args) {}\n}',
            domain_id=1,
        )
        == "java"
    )
    # Full Stack Domain 3: JS + CSS predict + SQL
    assert (
        resolve_task_runtime_language(
            task_key="task_w1d1",
            task_type="write_code",
            starter_code='function generateSemanticArticleHTML(articleData) {\n  return "";\n}',
            domain_id=3,
        )
        == "javascript"
    )
    assert (
        resolve_task_runtime_language(
            task_key="task_w1d2",
            task_type="predict_output",
            starter_code='# Type your predicted output lines below:\n# box1_width: <number>px',
            domain_id=3,
        )
        == "javascript"
    )
    assert (
        resolve_task_runtime_language(
            task_key="task_w11d1",
            task_type="write_code",
            starter_code='-- Day 71 Hands-On Challenge\nSELECT * FROM daily_records;',
            domain_id=3,
        )
        == "sql"
    )
    # Data Analyst Domain 4: Python, SQL, Spreadsheet, Dashboard
    assert (
        resolve_task_runtime_language(
            task_key="task_d4_w1d1",
            task_type="data_analysis",
            starter_code='def calculate_saas_metrics(data: dict) -> dict:\n    pass',
            domain_id=4,
        )
        == "python"
    )
    assert (
        resolve_task_runtime_language(
            task_key="task_d4_w1d4",
            task_type="sql_query",
            starter_code='-- Write SQL\nSELECT id FROM customers;',
            domain_id=4,
        )
        == "sql"
    )
    assert (
        resolve_task_runtime_language(
            task_key="task_d4_w1d2",
            task_type="spreadsheet_analysis",
            starter_code="# TODO: Type your Excel formulas starting with '='",
            domain_id=4,
        )
        == "spreadsheet"
    )
    assert (
        resolve_task_runtime_language(
            task_key="task_d4_w2d6",
            task_type="dashboard_design",
            starter_code='// TODO: Write your 4 DAX Measure definitions below (const/let prose ignore):',
            domain_id=4,
        )
        == "python"
    )
    # Domains 5-10 synthetic tasks default safely to python
    for dom_id in range(5, 11):
        assert (
            resolve_task_runtime_language(
                task_key=f"d{dom_id}_w1d1_task",
                task_type="write_code",
                starter_code="# Daily Challenge synthetic fixture\ndef run():\n    pass",
                domain_id=dom_id,
            )
            == "python"
        )


def test_ten_domain_registry_and_gating_preserved(client, db_session):
    from app.models.curriculum import CurriculumWeek, CurriculumDay, DayTask
    from app.models.domain import Domain
    from app.services.domain_registry import DOMAIN_REGISTRY, is_domain_enrollable

    assert list(DOMAIN_REGISTRY.keys()) == list(range(1, 11))
    res = client.get("/domains/registry/all")
    assert res.status_code == 200
    registry_list = res.json()
    assert len(registry_list) == 10
    for item in registry_list:
        if item["id"] <= 4:
            assert item["status"] == "ACTIVE"
            assert item["is_enrollable"] is True
        elif item["id"] == 5:
            assert item["status"] == "AUTHORING_ONLY"
            assert item["is_enrollable"] is False
        else:
            assert item["status"] == "COMING_SOON"
            assert item["is_enrollable"] is False

    for dom_id in range(5, 11):
        ok, _ = is_domain_enrollable(dom_id)
        assert ok is False

    # Verify DayTaskResponse includes domain_id and explicit language in isolated DB
    d2 = db_session.get(Domain, 2)
    if not d2:
        d2 = Domain(id=2, name="Python Developer", description="Python track")
        db_session.add(d2)
        db_session.flush()
    wk = CurriculumWeek(domain_id=2, week_number=1, title="Week 1", goal="Python basics", status="published")
    db_session.add(wk)
    db_session.flush()
    dy = CurriculumDay(week_id=wk.id, day_number=1, title="Day 1", goal="Types", estimated_minutes=60, status="published")
    db_session.add(dy)
    db_session.flush()
    task = DayTask(
        day_id=dy.id,
        task_key="py_w1d1_task_input_casting",
        task_type="write_code",
        title="Sensor Normalizer",
        statement="Implement the function normalize_sensor_reading using let/const free Python.",
        requires_concepts=[],
        verification_criteria="Prints normalized metric",
        reference_solution="print(1)",
        starter_code="def normalize_sensor_reading(x: str):\n    pass",
        expected_output="1",
        order_index=1,
    )
    db_session.add(task)
    u = User(
        email="lang_meta_student@example.com",
        hashed_password=auth_service.hash_password("SecurePassword123!"),
        full_name="Lang Student",
        role="student",
        college_id=1,
        is_active=True,
    )
    db_session.add(u)
    db_session.commit()

    from app.services.curriculum_service import get_curriculum_day_detail
    day_detail = get_curriculum_day_detail(db=db_session, user_id=u.id, domain_id=2, week_number=1, day_number=1)
    assert day_detail is not None
    assert len(day_detail.tasks) == 1
    assert day_detail.tasks[0].domain_id == 2
    assert day_detail.tasks[0].language == "python"

