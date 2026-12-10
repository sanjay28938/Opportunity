import pytest
from app.services.curriculum_service import (
    JAVA_VISUALIZER_MAP,
    build_short_lesson_and_go_deeper,
)


def test_java_visualizer_map_curated_entries():
    """Verify all 17 curated Java concept IDs are mapped to their intended visualizers."""
    # Week 1: JVM Memory
    for cid in ["d1_w1d1_c1", "d1_w1d1_c2", "d1_w1d1_c3"]:
        assert cid in JAVA_VISUALIZER_MAP
        assert JAVA_VISUALIZER_MAP[cid]["visualizer"] == "jvm_memory"

    # Week 3: OOP Objects
    for cid in ["d1_w3d1_c1", "d1_w3d1_c2", "d1_w3d1_c3"]:
        assert cid in JAVA_VISUALIZER_MAP
        assert JAVA_VISUALIZER_MAP[cid]["visualizer"] == "oop_objects"

    # Week 6: HashMap Buckets
    for cid in ["d1_w6d1_c1", "d1_w6d1_c2", "d1_w6d1_c3"]:
        assert cid in JAVA_VISUALIZER_MAP
        assert JAVA_VISUALIZER_MAP[cid]["visualizer"] == "hashmap_buckets"

    # Week 11: Exception Flow
    for cid in ["d1_w11d1_c1", "d1_w11d1_c2", "d1_w11d1_c3", "d1_w11d2_c1", "d1_w11d2_c2"]:
        assert cid in JAVA_VISUALIZER_MAP
        assert JAVA_VISUALIZER_MAP[cid]["visualizer"] == "exception_flow"

    # Week 12: Thread Timeline
    for cid in ["d1_w12d1_c1", "d1_w12d1_c2", "d1_w12d1_c3"]:
        assert cid in JAVA_VISUALIZER_MAP
        assert JAVA_VISUALIZER_MAP[cid]["visualizer"] == "thread_timeline"

    assert len(JAVA_VISUALIZER_MAP) == 17


def test_build_short_lesson_curated_java_visualizers():
    """Verify build_short_lesson_and_go_deeper attaches the curated visualizers."""
    # Test JVM Memory concept
    lesson, _ = build_short_lesson_and_go_deeper(
        concept_title="Java Memory Architecture",
        content_blocks=[],
        concept_id="d1_w1d1_c1",
    )
    assert lesson.visualizer is not None
    assert lesson.visualizer.visualizer == "jvm_memory"
    assert "heap_mb" in lesson.visualizer.params

    # Test Exception Flow concept
    lesson, _ = build_short_lesson_and_go_deeper(
        concept_title="Java Exception Propagation",
        content_blocks=[],
        concept_id="d1_w11d1_c1",
    )
    assert lesson.visualizer is not None
    assert lesson.visualizer.visualizer == "exception_flow"
    assert lesson.visualizer.params.get("exception_type") == "ArithmeticException"


def test_java_unmapped_concept_code_trace_fallback():
    """Unmapped Java concepts must fall back to code_trace visualizer."""
    lesson, _ = build_short_lesson_and_go_deeper(
        concept_title="Java Switch Expressions",
        content_blocks=[],
        concept_id="d1_w2d1_c5",
    )
    assert lesson.visualizer is not None
    assert lesson.visualizer.visualizer == "code_trace"
