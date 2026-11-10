import json
from pathlib import Path
import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.curriculum.visualizer_registry import (
    VISUALIZER_REGISTRY,
    is_valid_visualizer,
    get_visualizer_kind,
    get_visualizer_metadata,
    list_visualizers,
)
from app.models.user import User
from app.models.profile import Profile
from app.services.auth_service import create_access_token, hash_password


def create_auth_headers(db: Session, email: str = "visualizer_tester@example.com") -> dict[str, str]:
    """Helper to provision a student and return Authorization bearer headers."""
    user = User(
        email=email,
        full_name="Visualizer Tester",
        hashed_password=hash_password("SecurePassword123!"),
        role="student",
        college_id=1,
        is_active=True,
        consent_given=True,
    )
    db.add(user)
    db.flush()

    profile = Profile(
        user_id=user.id,
        college_name="Demo Institute of Technology",
        course="Computer Science",
        year_of_study=3,
        hours_per_week=20,
        domain_id=2,
        target_role="Python Developer",
        duration_months=3,
        onboarding_completed=True,
    )
    db.add(profile)
    db.commit()
    db.refresh(user)

    token = create_access_token(str(user.id))
    return {"Authorization": f"Bearer {token}"}


# ============================================================================
# 1. PACK A REGISTRY AND SCHEMA TESTS
# ============================================================================

def test_visualizer_registry_pack_a_schemas():
    """All 5 canonical Pack A visualizers exist in registry with valid kind, pack, and default params."""
    pack_a_expected = [
        "variable_reference_memory",
        "execution_call_stack",
        "loop_execution_flow",
        "array_memory_layout",
        "function_call_lifecycle",
    ]

    for v_id in pack_a_expected:
        assert is_valid_visualizer(v_id), f"Visualizer '{v_id}' not found in VISUALIZER_REGISTRY"
        meta = get_visualizer_metadata(v_id)
        assert meta is not None
        assert meta["pack"] == "A"
        assert meta["kind"] in ("3d", "animation2d", "trace", "table", "playground")
        assert len(meta["description"]) > 10
        assert "default_params" in meta
        assert isinstance(meta["default_params"], dict)


def test_visualizer_parameter_defaults():
    """Verifies that parameter defaults are populated and have proper types."""
    v_mem = get_visualizer_metadata("variable_reference_memory")
    assert v_mem["default_params"].get("show_addresses") is True
    assert v_mem["default_params"].get("gc_preview") is True

    v_stack = get_visualizer_metadata("execution_call_stack")
    assert v_stack["default_params"].get("max_depth") == 8

    v_loop = get_visualizer_metadata("loop_execution_flow")
    assert v_loop["default_params"].get("iterations") == 4

    v_arr = get_visualizer_metadata("array_memory_layout")
    assert v_arr["default_params"].get("element_size_bytes") == 4

    v_func = get_visualizer_metadata("function_call_lifecycle")
    assert v_func["default_params"].get("pass_by") == "reference"


# ============================================================================
# 2. METADATA API ENDPOINT TESTS
# ============================================================================

def test_visualizer_metadata_api(client: TestClient, db_session: Session):
    """GET /curriculum/visualizers returns registered visualizers; individual ID route returns detail."""
    headers = create_auth_headers(db_session, email="api_vis_tester@example.com")

    # 1. List all visualizers
    res = client.get("/curriculum/visualizers", headers=headers)
    assert res.status_code == 200
    data = res.json()
    assert "variable_reference_memory" in data
    assert "execution_call_stack" in data
    assert "loop_execution_flow" in data
    assert "array_memory_layout" in data
    assert "function_call_lifecycle" in data

    # 2. Filter by pack A
    res_pack = client.get("/curriculum/visualizers?pack=A", headers=headers)
    assert res_pack.status_code == 200
    pack_data = res_pack.json()
    for v_id, meta in pack_data.items():
        assert meta["pack"] == "A"

    # 3. Fetch single visualizer detail
    res_single = client.get("/curriculum/visualizers/variable_reference_memory", headers=headers)
    assert res_single.status_code == 200
    single_data = res_single.json()
    assert single_data["id"] == "variable_reference_memory"
    assert single_data["kind"] == "3d"
    assert single_data["default_params"]["show_addresses"] is True

    # 4. Unknown visualizer returns 404
    res_404 = client.get("/curriculum/visualizers/unknown_random_model", headers=headers)
    assert res_404.status_code == 404
    assert "not registered" in res_404.json()["detail"].lower()


# ============================================================================
# 3. WEEK 1 CURRICULUM INTEGRATION TEST
# ============================================================================

def test_week1_visualizers_validity():
    """All visualizers referenced in Python Developer Week 1 are registered in VISUALIZER_REGISTRY."""
    week1_path = Path(__file__).resolve().parent.parent / "data" / "curriculum" / "python_developer" / "week_1.json"
    assert week1_path.exists(), "Week 1 curriculum JSON file must exist"

    with open(week1_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    used_visualizers: set[str] = set()
    for day in data.get("days", []):
        for concept in day.get("concepts", []):
            for block in concept.get("content_blocks", []):
                if block.get("type") == "visual":
                    v_id = block.get("visualizer")
                    if v_id:
                        used_visualizers.add(v_id)

    assert len(used_visualizers) > 0, "Week 1 must contain visualizers"
    for v_id in used_visualizers:
        assert is_valid_visualizer(v_id), f"Week 1 visualizer '{v_id}' must be registered in VISUALIZER_REGISTRY"
