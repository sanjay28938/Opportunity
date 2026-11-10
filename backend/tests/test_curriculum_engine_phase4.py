"""Curriculum Engine Phase 4 Tests: Visualizer Packs B & C and Working Examples."""

import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError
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
from app.schemas.curriculum import WorkingExampleBlock
from app.services.auth_service import create_access_token, hash_password


def create_auth_headers(db: Session, email: str = "phase4_tester@example.com") -> dict[str, str]:
    """Helper to provision a test student and return Authorization bearer headers."""
    user = User(
        email=email,
        full_name="Phase4 Tester",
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
        target_role="Java Developer",
        duration_months=3,
        onboarding_completed=True,
    )
    db.add(profile)
    db.commit()
    db.refresh(user)

    token = create_access_token(str(user.id))
    return {"Authorization": f"Bearer {token}"}


# ============================================================================
# 1. PACK B VISUALIZERS TEST
# ============================================================================

def test_visualizer_registry_pack_b_schemas():
    """All 5 Pack B visualizers exist with pack='B', valid metadata and default params."""
    pack_b_expected = [
        "oop_objects",
        "jvm_memory",
        "exception_flow",
        "hashmap_buckets",
        "thread_timeline",
    ]

    for v_id in pack_b_expected:
        assert is_valid_visualizer(v_id), f"Pack B visualizer '{v_id}' not found in registry"
        meta = get_visualizer_metadata(v_id)
        assert meta is not None
        assert meta["pack"] == "B"
        assert meta["kind"] in ("3d", "animation2d", "trace", "table", "playground")
        assert len(meta["description"]) > 10
        assert "default_params" in meta
        assert isinstance(meta["default_params"], dict)

    # Test specific defaults
    jvm_meta = get_visualizer_metadata("jvm_memory")
    assert jvm_meta["default_params"]["eden_capacity_mb"] == 100

    hashmap_meta = get_visualizer_metadata("hashmap_buckets")
    assert hashmap_meta["default_params"]["capacity"] == 8

    threads_meta = get_visualizer_metadata("thread_timeline")
    assert threads_meta["default_params"]["synchronized"] is True


# ============================================================================
# 2. PACK C VISUALIZERS TEST
# ============================================================================

def test_visualizer_registry_pack_c_schemas():
    """All Pack C visualizers exist with pack='C', valid metadata, aliases and default params."""
    pack_c_expected = [
        "dom_tree",
        "http_request_response",
        "http_request_flow",
        "event_loop",
        "sql_joins",
        "db_relations",
        "css_box_model",
        "box_model_3d",
    ]

    for v_id in pack_c_expected:
        assert is_valid_visualizer(v_id), f"Pack C visualizer '{v_id}' not found in registry"
        meta = get_visualizer_metadata(v_id)
        assert meta is not None
        assert meta["pack"] == "C"
        assert meta["kind"] in ("3d", "animation2d", "trace", "table", "playground")
        assert len(meta["description"]) > 10
        assert "default_params" in meta
        assert isinstance(meta["default_params"], dict)

    # Check aliases
    http_resp = get_visualizer_metadata("http_request_response")
    http_flow = get_visualizer_metadata("http_request_flow")
    assert http_resp["default_params"]["status_code"] == 200
    assert http_flow["default_params"]["status_code"] == 200

    sql_joins = get_visualizer_metadata("sql_joins")
    db_rel = get_visualizer_metadata("db_relations")
    assert sql_joins["default_params"]["join_type"] == "INNER"
    assert db_rel["default_params"]["join_type"] == "INNER"

    css_box = get_visualizer_metadata("css_box_model")
    box_3d = get_visualizer_metadata("box_model_3d")
    assert css_box["default_params"]["margin"] == 20
    assert box_3d["default_params"]["box_sizing"] == "content-box"


# ============================================================================
# 3. API ENDPOINT FILTERING FOR PACKS B & C
# ============================================================================

def test_visualizer_api_pack_b_and_c(client: TestClient, db_session: Session):
    """GET /curriculum/visualizers respects pack filters B and C, returns full parameter metadata."""
    headers = create_auth_headers(db_session, email="pack_filter_tester@example.com")

    # Pack B
    res_b = client.get("/curriculum/visualizers?pack=B", headers=headers)
    assert res_b.status_code == 200
    data_b = res_b.json()
    assert "oop_objects" in data_b
    assert "jvm_memory" in data_b
    assert "exception_flow" in data_b
    assert "hashmap_buckets" in data_b
    assert "thread_timeline" in data_b
    for item in data_b.values():
        assert item["pack"] == "B"

    # Pack C
    res_c = client.get("/curriculum/visualizers?pack=C", headers=headers)
    assert res_c.status_code == 200
    data_c = res_c.json()
    assert "dom_tree" in data_c
    assert "http_request_response" in data_c
    assert "event_loop" in data_c
    assert "sql_joins" in data_c
    assert "css_box_model" in data_c
    for item in data_c.values():
        assert item["pack"] == "C"

    # Single Pack B item
    res_single_b = client.get("/curriculum/visualizers/jvm_memory", headers=headers)
    assert res_single_b.status_code == 200
    assert res_single_b.json()["default_params"]["eden_capacity_mb"] == 100

    # Single Pack C item
    res_single_c = client.get("/curriculum/visualizers/sql_joins", headers=headers)
    assert res_single_c.status_code == 200
    assert res_single_c.json()["default_params"]["join_type"] == "INNER"


# ============================================================================
# 4. WORKING EXAMPLES SCHEMA TESTS
# ============================================================================

def test_working_example_block_schemas():
    """Validates WorkingExampleBlock model across playground, api_simulator, and calculation kinds."""
    # 1. Playground block
    play_block = WorkingExampleBlock.model_validate({
        "type": "working_example",
        "kind": "playground",
        "title": "Interactive String Slicing Sandbox",
        "description": "Modify the indices and verify the extracted substring.",
        "starter": "text = 'OpportunityAI'\nprint(text[0:11:2])",
        "checks": [{"expected": "Opruiy"}],
    })
    assert play_block.kind == "playground"
    assert "text" in play_block.starter

    # 2. API simulator block
    api_block = WorkingExampleBlock.model_validate({
        "type": "working_example",
        "kind": "api_simulator",
        "title": "REST API Simulator",
        "starter": "GET /api/v1/students/123",
        "params": {"default_status": 200, "resource": "students"},
    })
    assert api_block.kind == "api_simulator"
    assert api_block.params["default_status"] == 200

    # 3. Calculation block
    calc_block = WorkingExampleBlock.model_validate({
        "type": "working_example",
        "kind": "calculation",
        "title": "Memory Offset Derivation",
        "starter": "Address = Base + (Index * ElementSize)",
        "expected_result": "0x1010",
        "params": {"base": "0x1000", "index": 4, "size": 4},
    })
    assert calc_block.kind == "calculation"
    assert calc_block.expected_result == "0x1010"

    # 4. Invalid kind raises validation error
    with pytest.raises(ValidationError):
        WorkingExampleBlock.model_validate({
            "type": "working_example",
            "kind": "unsupported_kind",
            "starter": "foo = 1",
        })
