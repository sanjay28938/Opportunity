import pytest
from app.curriculum.pedagogy_registry import (
    CURATED_PEDAGOGY_REGISTRY,
    CONCEPT_ID_ALIASES,
    get_curated_pedagogy,
    SynthesizedSourcePedagogy,
)
from app.services.curriculum_service import build_short_lesson_and_go_deeper


def test_pedagogy_registry_coverage_across_domains():
    """Verify 25 foundational concepts across all 4 domains are present."""
    domain_counts = {1: 0, 2: 0, 3: 0, 4: 0}
    for item in CURATED_PEDAGOGY_REGISTRY.values():
        assert item.domain_id in domain_counts
        domain_counts[item.domain_id] += 1

    assert domain_counts[1] >= 7, f"Domain 1 has {domain_counts[1]} concepts, expected >= 7"
    assert domain_counts[2] >= 6, f"Domain 2 has {domain_counts[2]} concepts, expected >= 6"
    assert domain_counts[3] >= 6, f"Domain 3 has {domain_counts[3]} concepts, expected >= 6"
    assert domain_counts[4] >= 6, f"Domain 4 has {domain_counts[4]} concepts, expected >= 6"
    assert len(CURATED_PEDAGOGY_REGISTRY) >= 25


def test_pedagogy_item_quality_contracts():
    """Verify each curated item satisfies strict pedagogical quality gates."""
    for cid, item in CURATED_PEDAGOGY_REGISTRY.items():
        assert len(item.title) > 3, f"{cid} title too short"
        assert len(item.definition) > 30, f"{cid} definition too short"
        assert len(item.mental_model) > 30, f"{cid} mental model too short"
        assert len(item.common_misconceptions) >= 1, f"{cid} missing misconceptions"
        for m in item.common_misconceptions:
            assert "misconception" in m and len(m["misconception"]) > 10
            assert "truth" in m and len(m["truth"]) > 10
            assert "correction" in m and len(m["correction"]) > 10
        assert "code" in item.working_example and len(item.working_example["code"]) > 10
        assert "expected_output" in item.working_example and len(item.working_example["expected_output"]) > 0
        assert len(item.key_takeaways) >= 3, f"{cid} has fewer than 3 takeaways"
        assert len(item.visualizer_kind) > 2, f"{cid} missing visualizer_kind"


def test_pedagogy_aliases_resolution():
    """Verify alias mapping correctly resolves to curated items."""
    for alias, target in CONCEPT_ID_ALIASES.items():
        item = get_curated_pedagogy(alias)
        assert item is not None, f"Alias {alias} -> {target} failed to resolve"
        assert item.concept_id == target


def test_synthesized_pedagogy_fallback_quality_gates():
    """Verify SynthesizedSourcePedagogy fallback creates complete structures without AI hallucination."""
    fallback = SynthesizedSourcePedagogy.synthesize(
        concept_title="Test Fallback Concept",
        content_blocks=[
            {"type": "explanation", "content": "A detailed architectural concept for systems."},
            {"type": "code", "code": "def run(): pass"},
            {"type": "summary", "items": ["Key rule 1", "Key rule 2", "Key rule 3"]},
        ],
        concept_id="custom_w1d1_c1",
    )
    assert len(fallback.definition) > 10
    assert len(fallback.mental_model) > 10
    assert len(fallback.key_takeaways) >= 3
    assert len(fallback.working_example["code"]) > 5
    assert len(fallback.common_misconceptions) >= 1


def test_build_short_lesson_integration_with_curated_pedagogy():
    """Verify build_short_lesson_and_go_deeper uses curated pedagogy when available."""
    # Java concept
    lesson, deeper = build_short_lesson_and_go_deeper(
        concept_title="JVM Architecture",
        content_blocks=[],
        concept_id="d1_w1d1_c1",
    )
    assert "Heap" in lesson.definition or "JVM" in lesson.definition
    assert "warehouse" in lesson.mental_model.lower()
    assert lesson.visualizer is not None
    assert lesson.visualizer.visualizer == "jvm_memory"
    assert len(deeper.corner_cases_and_mistakes) >= 1

    # Python concept via alias
    py_lesson, py_deeper = build_short_lesson_and_go_deeper(
        concept_title="Python Memory Model",
        content_blocks=[],
        concept_id="py_w1d1_c1",
    )
    assert "heap" in py_lesson.definition.lower() or "pointer" in py_lesson.definition.lower()
    assert "luggage" in py_lesson.mental_model.lower()
    assert py_lesson.visualizer is not None
    assert py_lesson.visualizer.visualizer == "variable_reference_memory"
    assert len(py_deeper.corner_cases_and_mistakes) >= 1
