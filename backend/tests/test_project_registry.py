import shutil
import tempfile
import pytest
from pathlib import Path
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.database import Base
from app.models.domain import Domain
from app.models.project import ProjectTemplate
from app.services.project_registry import (
    get_all_project_blueprints,
    get_project_blueprint,
    validate_11_publication_gates,
    sync_project_templates_to_db,
)

@pytest.fixture
def test_env():
    temp_dir = Path(tempfile.mkdtemp())
    engine = create_engine(f"sqlite:///{temp_dir}/test_registry.db")
    Base.metadata.create_all(engine)
    Session = sessionmaker(bind=engine)
    db = Session()

    for d_id, name in [(1, "Java"), (2, "Python"), (3, "Full Stack"), (4, "Data Analyst")]:
        db.add(Domain(id=d_id, name=name, description=name, version_tag="v1"))
    db.commit()

    yield {"db": db}

    db.close()
    shutil.rmtree(temp_dir, ignore_errors=True)

def test_all_24_projects_pass_11_publication_gates():
    blueprints = get_all_project_blueprints()
    assert len(blueprints) == 24

    domain_counts = {}
    all_prereqs = set()

    for p in blueprints:
        d_id = p["domain_id"]
        domain_counts[d_id] = domain_counts.get(d_id, 0) + 1
        all_prereqs.update(p["prerequisites"])

        valid, violations = validate_11_publication_gates(p)
        assert valid is True, f"Project {p['slug']} failed gates: {violations}"
        assert 3 <= len(p["milestones"]) <= 5
        assert len(p["defense_questions"]) == 3
        assert p["rubrics"]["functional_threshold"] >= 0.80
        assert p["rubrics"]["quality_threshold"] >= 0.75

    # 6 projects per domain across Domains 1 to 4
    for d_id in [1, 2, 3, 4]:
        assert domain_counts[d_id] == 6

    # Verify exactly 44 unique prerequisite concept IDs
    assert len(all_prereqs) == 44

def test_sync_templates_to_db(test_env):
    db = test_env["db"]
    count = sync_project_templates_to_db(db)
    assert count == 24

    templates = db.query(ProjectTemplate).all()
    assert len(templates) == 24

    # Idempotent re-sync
    count2 = sync_project_templates_to_db(db)
    assert count2 == 24
    templates2 = db.query(ProjectTemplate).all()
    assert len(templates2) == 24
