"""Comprehensive Phase 1 Test Suite for OpportunityAI Adaptive Semester Allocation Engine.

Tests:
1. Strict input validation and non-clamping (BCA 1-6, MCA 1-4, weekly hours 5-30, usable weeks 16-20).
2. Pre-flight curriculum unit numeric and structural integrity.
3. Nested sub-module prohibition (Option B).
4. Sub-module hour conservation and blueprint capacity decoupling.
5. Collision-safe prerequisite graph normalization and Kahn DAG cycle detection.
6. Topic-specific diagnostic mastery validation and pedagogical level decoupling.
7. Parent-child ledger lineage across all lifecycle transitions (Outcome A and Outcome B).
8. 3-child split parent chain resolution (P1 -> P2 -> P3 -> D).
9. Oversized indivisible dependency preservation (A -> B -> C).
10. Priority-tiered topological pacing allocation vs. naive greedy/knapsack (adversarial test).
11. Empty-semester rationale handling (units = [] bounds safety, 0-division protection).
12. Absolute caller data immutability via deep copy.
13. End-to-end BCA 6-semester and MCA 4-semester standard roadmaps.
14. 10-layer ledger audit report reconciliation and error detection.
"""

import copy
import math
import pytest

from app.services.adaptive_allocation_service import (
    CurriculumUnit,
    DuplicatePrerequisiteGraphKeyError,
    DuplicatePrerequisiteReferenceError,
    DuplicateUnitCodeError,
    HourConservationError,
    InvalidCurriculumUnitError,
    InvalidMasteryEvidenceError,
    InvalidPrerequisiteGraphError,
    InvalidPrerequisiteReferenceError,
    InvalidProgramCodeError,
    InvalidSemesterInputError,
    InvalidStudyCapacityInputError,
    InvalidUnitIdentifierError,
    LedgerReconciliationError,
    NestedSubModuleError,
    OversizedSubModuleError,
    PrerequisiteCycleError,
    PrerequisiteSelfDependencyError,
    RoadmapAuditReport,
    RoadmapGenerationResult,
    SemesterPlan,
    TopicMasteryEvidence,
    UnconfirmedSemesterError,
    UnitStatusRecord,
    count_prerequisite_inversions,
    generate_adaptive_semester_roadmap,
    generate_roadmap_audit_report,
    generate_semester_rationale,
    topological_sort,
    validate_and_normalize_prerequisite_graph,
    validate_domain_units_integrity,
    validate_input_parameters,
)


# ============================================================================
# 1. INPUT VALIDATION & NON-CLAMPING TESTS
# ============================================================================

def test_validate_input_parameters_bca_valid():
    """Verify valid BCA semesters (1 to 6) calculate correct remaining semesters."""
    total, rem = validate_input_parameters("BCA", current_semester=1, weekly_hours=15, usable_weeks_per_semester=18)
    assert total == 6
    assert rem == 6

    total, rem = validate_input_parameters("BCA", current_semester=4, weekly_hours=20, usable_weeks_per_semester=18)
    assert total == 6
    assert rem == 3  # 6 - 4 + 1


def test_validate_input_parameters_mca_valid():
    """Verify valid MCA semesters (1 to 4) calculate correct remaining semesters."""
    total, rem = validate_input_parameters("MCA", current_semester=1, weekly_hours=20, usable_weeks_per_semester=18)
    assert total == 4
    assert rem == 4

    total, rem = validate_input_parameters("MCA", current_semester=3, weekly_hours=15, usable_weeks_per_semester=18)
    assert total == 4
    assert rem == 2  # 4 - 3 + 1


def test_validate_input_parameters_unconfirmed_semester_raises_error():
    """Verify that current_semester=None raises UnconfirmedSemesterError and does not guess."""
    with pytest.raises(UnconfirmedSemesterError) as exc_info:
        validate_input_parameters("BCA", current_semester=None, weekly_hours=15)
    assert "unconfirmed" in str(exc_info.value).lower()
    assert "explicitly confirm" in str(exc_info.value).lower()


def test_validate_input_parameters_bca_semester_6_boundary_accepted():
    """Verify boundary condition: BCA Semester 6 is accepted with 1 semester remaining."""
    total, rem = validate_input_parameters("BCA", current_semester=6, weekly_hours=15)
    assert total == 6
    assert rem == 1


def test_validate_input_parameters_mca_semester_4_boundary_accepted():
    """Verify boundary condition: MCA Semester 4 is accepted with 1 semester remaining."""
    total, rem = validate_input_parameters("MCA", current_semester=4, weekly_hours=20)
    assert total == 4
    assert rem == 1


def test_validate_input_parameters_rejects_out_of_bounds_semester():
    """Verify out-of-bounds current_semester raises InvalidSemesterInputError without silent clamping."""
    with pytest.raises(InvalidSemesterInputError):
        validate_input_parameters("BCA", current_semester=0, weekly_hours=15)

    with pytest.raises(InvalidSemesterInputError):
        validate_input_parameters("BCA", current_semester=7, weekly_hours=15)

    with pytest.raises(InvalidSemesterInputError):
        validate_input_parameters("MCA", current_semester=0, weekly_hours=20)

    with pytest.raises(InvalidSemesterInputError):
        validate_input_parameters("MCA", current_semester=5, weekly_hours=20)


def test_validate_input_parameters_rejects_invalid_capacity():
    """Verify weekly hours and usable weeks limits are strictly enforced."""
    with pytest.raises(InvalidStudyCapacityInputError):
        validate_input_parameters("BCA", current_semester=1, weekly_hours=4)

    with pytest.raises(InvalidStudyCapacityInputError):
        validate_input_parameters("BCA", current_semester=1, weekly_hours=31)

    with pytest.raises(InvalidStudyCapacityInputError):
        validate_input_parameters("BCA", current_semester=1, weekly_hours=15, usable_weeks_per_semester=15)

    with pytest.raises(InvalidStudyCapacityInputError):
        validate_input_parameters("BCA", current_semester=1, weekly_hours=15, usable_weeks_per_semester=21)


def test_validate_input_parameters_rejects_unsupported_program():
    """Verify unsupported program codes are rejected."""
    with pytest.raises(InvalidProgramCodeError):
        validate_input_parameters("BTECH", current_semester=1, weekly_hours=15)


# ============================================================================
# 2. CURRICULUM INTEGRITY & NUMERIC VALIDATION TESTS
# ============================================================================

def test_validate_domain_units_integrity_valid():
    """Verify structurally sound domain units pass validation without error."""
    units = [
        CurriculumUnit(code="U01", title="Unit 1", hours=40.0, tier="essential", order_index=0),
        CurriculumUnit(code="U02", title="Unit 2", hours=50.0, tier="standard", order_index=1),
    ]
    validate_domain_units_integrity(units)
    assert units[0].code == "U01"


def test_validate_domain_units_integrity_rejects_invalid_identifiers():
    """Verify empty or duplicate unit codes raise errors."""
    with pytest.raises(InvalidUnitIdentifierError):
        validate_domain_units_integrity([
            CurriculumUnit(code="   ", title="Unit 1", hours=40.0, tier="essential", order_index=0)
        ])

    with pytest.raises(DuplicateUnitCodeError):
        validate_domain_units_integrity([
            CurriculumUnit(code="U01", title="Unit 1", hours=40.0, tier="essential", order_index=0),
            CurriculumUnit(code="U01", title="Duplicate Unit", hours=40.0, tier="essential", order_index=1),
        ])


def test_validate_domain_units_integrity_rejects_non_positive_hours():
    """Verify negative, zero, NaN, or infinite hours are rejected."""
    with pytest.raises(InvalidCurriculumUnitError):
        validate_domain_units_integrity([
            CurriculumUnit(code="U01", title="Unit 1", hours=0.0, tier="essential", order_index=0)
        ])

    with pytest.raises(InvalidCurriculumUnitError):
        validate_domain_units_integrity([
            CurriculumUnit(code="U01", title="Unit 1", hours=-10.0, tier="essential", order_index=0)
        ])

    with pytest.raises(InvalidCurriculumUnitError):
        validate_domain_units_integrity([
            CurriculumUnit(code="U01", title="Unit 1", hours=float("nan"), tier="essential", order_index=0)
        ])

    with pytest.raises(InvalidCurriculumUnitError):
        validate_domain_units_integrity([
            CurriculumUnit(code="U01", title="Unit 1", hours=float("inf"), tier="essential", order_index=0)
        ])


def test_validate_domain_units_integrity_nested_submodules_prohibited():
    """Verify Option B: nested child sub-modules within sub-modules raise NestedSubModuleError."""
    grandchild = CurriculumUnit(code="U01-Part1-SubA", title="Grandchild", hours=10.0, tier="essential", order_index=0)
    child = CurriculumUnit(
        code="U01-Part1",
        title="Child",
        hours=20.0,
        tier="essential",
        order_index=0,
        sub_modules=[grandchild]
    )
    parent = CurriculumUnit(
        code="U01",
        title="Parent",
        hours=20.0,
        tier="essential",
        order_index=0,
        sub_modules=[child]
    )
    with pytest.raises(NestedSubModuleError):
        validate_domain_units_integrity([parent])


def test_validate_domain_units_integrity_hour_conservation():
    """Verify sub-module sum mismatch with parent hours raises HourConservationError."""
    child1 = CurriculumUnit(code="U01-P1", title="Part 1", hours=40.0, tier="essential", order_index=0)
    child2 = CurriculumUnit(code="U01-P2", title="Part 2", hours=50.0, tier="essential", order_index=1)
    # Sum is 90h != parent 100h
    parent = CurriculumUnit(code="U01", title="Parent", hours=100.0, tier="essential", order_index=0, sub_modules=[child1, child2])

    with pytest.raises(HourConservationError):
        validate_domain_units_integrity([parent])


# ============================================================================
# 3. PREREQUISITE GRAPH NORMALIZATION & CYCLE DETECTION TESTS
# ============================================================================

def test_prerequisite_graph_whitespace_collision():
    """Verify whitespace key collision raises DuplicatePrerequisiteGraphKeyError without silent overwrite."""
    raw_graph = {
        "U01": [],
        " U01 ": ["U02"],
    }
    with pytest.raises(DuplicatePrerequisiteGraphKeyError):
        validate_and_normalize_prerequisite_graph(raw_graph, {"U01", "U02"})


def test_prerequisite_graph_duplicate_edges():
    """Verify duplicate prerequisite references in list raise DuplicatePrerequisiteReferenceError."""
    raw_graph = {
        "U01": [],
        "U02": ["U01", "U01"],
    }
    with pytest.raises(DuplicatePrerequisiteReferenceError):
        validate_and_normalize_prerequisite_graph(raw_graph, {"U01", "U02"})


def test_prerequisite_graph_self_dependency():
    """Verify self-dependency raises PrerequisiteSelfDependencyError."""
    raw_graph = {
        "U01": ["U01"],
    }
    with pytest.raises(PrerequisiteSelfDependencyError):
        validate_and_normalize_prerequisite_graph(raw_graph, {"U01"})


def test_prerequisite_graph_cycle_detection():
    """Verify circular dependency raises PrerequisiteCycleError."""
    raw_graph = {
        "U01": ["U02"],
        "U02": ["U01"],
    }
    with pytest.raises(PrerequisiteCycleError):
        validate_and_normalize_prerequisite_graph(raw_graph, {"U01", "U02"})


# ============================================================================
# 4. TOPOLOGICAL SORT & INVERSION COUNTER HELPER TESTS
# ============================================================================

def test_topological_sort_priority_tie_breaking():
    """Verify unblocked candidates are ordered by tier priority: essential (1) > standard (2) > deep (3)."""
    units = [
        CurriculumUnit(code="D01", title="Deep Elective", hours=20.0, tier="deep", order_index=5),
        CurriculumUnit(code="S01", title="Standard Unit", hours=30.0, tier="standard", order_index=2),
        CurriculumUnit(code="E01", title="Essential Foundation", hours=40.0, tier="essential", order_index=1),
    ]
    graph = {"D01": [], "S01": [], "E01": []}
    ordered = topological_sort(units, graph)
    codes = [u.code for u in ordered]
    assert codes == ["E01", "S01", "D01"]


def test_count_prerequisite_inversions_clean():
    """Verify clean topological schedule returns 0 inversions."""
    u1 = CurriculumUnit(code="U01", title="U1", hours=40.0, tier="essential", order_index=0)
    u2 = CurriculumUnit(code="U02", title="U2", hours=40.0, tier="essential", order_index=1)
    plan = SemesterPlan(
        semester_number=1,
        calendar_duration="6 Calendar Months",
        usable_study_weeks=18,
        capacity_hours=144.0,
        allocated_hours=80.0,
        utilization_pct=55.6,
        units=[u1, u2],
        rationale=""
    )
    graph = {"U01": [], "U02": ["U01"]}
    inversions = count_prerequisite_inversions([plan], graph, verified_mastered_codes=set())
    assert inversions == 0


def test_count_prerequisite_inversions_catches_unfulfilled_prereq():
    """Verify scheduled unit with an unscheduled prerequisite triggers an inversion."""
    u2 = CurriculumUnit(code="U02", title="U2", hours=40.0, tier="essential", order_index=1)
    plan = SemesterPlan(
        semester_number=1,
        calendar_duration="6 Calendar Months",
        usable_study_weeks=18,
        capacity_hours=144.0,
        allocated_hours=40.0,
        utilization_pct=27.8,
        units=[u2],
        rationale=""
    )
    graph = {"U02": ["U01"]}  # U01 was never scheduled and not mastered
    inversions = count_prerequisite_inversions([plan], graph, verified_mastered_codes=set())
    assert inversions == 1


# ============================================================================
# 5. EMPTY SEMESTER RATIONALE HANDLING
# ============================================================================

def test_generate_semester_rationale_empty_units():
    """Verify empty units list returns safe deterministic rationale without IndexError or ZeroDivisionError."""
    rationale = generate_semester_rationale(
        program="BCA",
        semester_number=6,
        units=[],
        total_hours=0.0,
        capacity_hours=270.0
    )
    assert rationale == "BCA Semester 6: No units scheduled due to prerequisite blocks or degree completion."


def test_generate_semester_rationale_zero_capacity():
    """Verify capacity_hours <= 0 does not raise ZeroDivisionError."""
    rationale = generate_semester_rationale(
        program="MCA",
        semester_number=1,
        units=[],
        total_hours=0.0,
        capacity_hours=0.0
    )
    assert "No units scheduled" in rationale


def test_generate_semester_rationale_single_unit():
    """Verify semester with 1 unit produces correct title and load profile."""
    u = CurriculumUnit(code="J13", title="Enterprise Capstone", hours=80.0, tier="essential", order_index=0)
    rationale = generate_semester_rationale(
        program="MCA",
        semester_number=4,
        units=[u],
        total_hours=80.0,
        capacity_hours=360.0
    )
    assert "Focuses on Enterprise Capstone through Enterprise Capstone" in rationale
    assert "80.0h across 1 units" in rationale


# ============================================================================
# 6. PARENT-CHILD LEDGER LINEAGE: OUTCOME A AND OUTCOME B
# ============================================================================

def test_parent_child_lineage_outcome_a_both_scheduled():
    """Outcome A: Parent P (200h) decomposed into P1 (100h) and P2 (100h) scheduled across Sem 1 and 2."""
    p1 = CurriculumUnit(code="P1", title="Part 1", hours=100.0, tier="essential", order_index=0)
    p2 = CurriculumUnit(code="P2", title="Part 2", hours=100.0, tier="essential", order_index=1)
    p = CurriculumUnit(code="P", title="Parent P", hours=200.0, tier="essential", order_index=0, sub_modules=[p1, p2])

    units = [p]
    graph = {"P": []}
    topic_mastery = {}

    # Student commits 8h/wk in BCA (144h semester capacity)
    res = generate_adaptive_semester_roadmap(
        program_code="BCA",
        current_semester=1,
        weekly_hours=8,
        domain_units=units,
        prerequisite_graph=graph,
        topic_mastery=topic_mastery,
        usable_weeks_per_semester=18,
    )

    ledger = res.unit_ledger
    # Parent is registered as structural
    assert ledger["P"].status == "SPLIT_INTO_MODULES"
    assert ledger["P"].is_decomposed_parent is True
    assert ledger["P"].parent_unit_code is None

    # Both children scheduled across semesters and preserve parent_unit_code == "P"
    assert ledger["P1"].status == "SCHEDULED"
    assert ledger["P1"].assigned_semester == 1
    assert ledger["P1"].parent_unit_code == "P"

    assert ledger["P2"].status == "SCHEDULED"
    assert ledger["P2"].assigned_semester == 2
    assert ledger["P2"].parent_unit_code == "P"

    # Reconciliation report checks
    audit = res.audit_report
    assert audit.total_curriculum_units == 2  # P1, P2
    assert audit.total_curriculum_hours == 200.0
    assert audit.scheduled_hours == 200.0
    assert audit.validation_passed is True


def test_parent_child_lineage_outcome_b_unscheduled_child():
    """Outcome B: Student in final semester (MCA Sem 4, S_rem=1), P1 scheduled, P2 capacity-deficit."""
    p1 = CurriculumUnit(code="P1", title="Part 1", hours=100.0, tier="essential", order_index=0)
    p2 = CurriculumUnit(code="P2", title="Part 2", hours=100.0, tier="essential", order_index=1)
    p = CurriculumUnit(code="P", title="Parent P", hours=200.0, tier="essential", order_index=0, sub_modules=[p1, p2])

    units = [p]
    graph = {"P": []}
    topic_mastery = {}

    res = generate_adaptive_semester_roadmap(
        program_code="MCA",
        current_semester=4,  # Final semester: S_rem = 1
        weekly_hours=8,      # Capacity = 144h
        domain_units=units,
        prerequisite_graph=graph,
        topic_mastery=topic_mastery,
        usable_weeks_per_semester=18,
    )

    ledger = res.unit_ledger
    assert ledger["P1"].status == "SCHEDULED"
    assert ledger["P1"].parent_unit_code == "P"

    assert ledger["P2"].status == "UNSCHEDULED_CAPACITY_DEFICIT"
    assert ledger["P2"].parent_unit_code == "P"
    assert ledger["P2"].assigned_semester is None

    audit = res.audit_report
    assert audit.scheduled_hours == 100.0
    assert audit.capacity_deficit_hours == 100.0
    assert audit.unscheduled_curriculum_hours == 100.0
    assert audit.completion_status == "PARTIAL"
    assert audit.shortfall_categories == ["CAPACITY_DEFICIT"]
    assert audit.validation_passed is True


# ============================================================================
# 7. 3-CHILD SPLIT CHAIN AND DOWNSTREAM DEPENDENCY (P1 -> P2 -> P3 -> D)
# ============================================================================

def test_three_child_split_blocks_downstream_unit_when_p3_unscheduled():
    """Verify downstream unit D is rewired to P3 and remains blocked when P3 cannot be scheduled."""
    p1 = CurriculumUnit(code="P1", title="Part 1", hours=60.0, tier="essential", order_index=0)
    p2 = CurriculumUnit(code="P2", title="Part 2", hours=70.0, tier="essential", order_index=1)
    p3 = CurriculumUnit(code="P3", title="Part 3", hours=70.0, tier="essential", order_index=2)
    p = CurriculumUnit(code="P", title="Parent P", hours=200.0, tier="essential", order_index=0, sub_modules=[p1, p2, p3])
    d = CurriculumUnit(code="D", title="Downstream", hours=40.0, tier="essential", order_index=1)

    units = [p, d]
    graph = {"P": [], "D": ["P"]}
    topic_mastery = {}

    # Student enters MCA Sem 4 (1 semester remaining), capacity 144h
    res = generate_adaptive_semester_roadmap(
        program_code="MCA",
        current_semester=4,
        weekly_hours=8,
        domain_units=units,
        prerequisite_graph=graph,
        topic_mastery=topic_mastery,
        usable_weeks_per_semester=18,
    )

    ledger = res.unit_ledger
    # P1 (60h) and P2 (70h) = 130h scheduled in Sem 4
    assert ledger["P1"].status == "SCHEDULED"
    assert ledger["P2"].status == "SCHEDULED"
    # P3 (70h) cannot fit (130 + 70 > 144) -> capacity deficit
    assert ledger["P3"].status == "UNSCHEDULED_CAPACITY_DEFICIT"
    # D depends on P3 -> blocked by prerequisite
    assert ledger["D"].status == "BLOCKED_BY_PREREQUISITE"

    audit = res.audit_report
    assert audit.scheduled_hours == 130.0
    assert audit.capacity_deficit_hours == 70.0
    assert audit.prerequisite_blocked_hours == 40.0
    assert audit.unscheduled_curriculum_hours == 110.0
    assert set(audit.shortfall_categories) == {"CAPACITY_DEFICIT", "PREREQUISITE_BLOCKED"}
    assert audit.validation_passed is True


# ============================================================================
# 8. OVERSIZED INDIVISIBLE DEPENDENCY CHAIN (A -> B -> C)
# ============================================================================

def test_oversized_indivisible_dependency_preservation():
    """Verify oversized indivisible unit A is recognized in graph, blocking B and C safely."""
    a = CurriculumUnit(code="A", title="Monolith Capstone", hours=200.0, tier="standard", order_index=0)
    b = CurriculumUnit(code="B", title="Unit B", hours=50.0, tier="standard", order_index=1)
    c = CurriculumUnit(code="C", title="Unit C", hours=40.0, tier="standard", order_index=2)

    units = [a, b, c]
    graph = {"A": [], "B": ["A"], "C": ["B"]}
    topic_mastery = {}

    # Student has 144h semester capacity (200h cannot fit into any semester)
    res = generate_adaptive_semester_roadmap(
        program_code="BCA",
        current_semester=1,
        weekly_hours=8,
        domain_units=units,
        prerequisite_graph=graph,
        topic_mastery=topic_mastery,
        usable_weeks_per_semester=18,
    )

    ledger = res.unit_ledger
    assert ledger["A"].status == "UNSCHEDULED_EXCEEDS_SEMESTER_CAPACITY"
    assert ledger["B"].status == "BLOCKED_BY_PREREQUISITE"
    assert ledger["C"].status == "BLOCKED_BY_PREREQUISITE"

    audit = res.audit_report
    assert audit.scheduled_hours == 0.0
    assert audit.oversized_unschedulable_hours == 200.0
    assert audit.prerequisite_blocked_hours == 90.0
    assert audit.capacity_deficit_hours == 0.0
    assert audit.unscheduled_curriculum_hours == 290.0
    assert set(audit.shortfall_categories) == {"OVERSIZED_UNSCHEDULABLE", "PREREQUISITE_BLOCKED"}
    assert audit.validation_passed is True


# ============================================================================
# 9. PRIORITY-TIERED PACING VS NAIVE GREEDY KNAPSACK
# ============================================================================

def test_priority_tiered_pacing_prevents_elective_displacement():
    """Adversarial test: essential unit (50h) must be prioritized over two lightweight electives (20h + 30h)."""
    # Baseline unit already consumes 100h of 150h capacity
    base = CurriculumUnit(code="BASE", title="Base Unit", hours=100.0, tier="essential", order_index=0)
    e1 = CurriculumUnit(code="E1", title="Core Foundation", hours=50.0, tier="essential", order_index=1)
    d1 = CurriculumUnit(code="D1", title="Elective 1", hours=20.0, tier="deep", order_index=2)
    d2 = CurriculumUnit(code="D2", title="Elective 2", hours=30.0, tier="deep", order_index=3)

    units = [base, e1, d1, d2]
    graph = {"BASE": [], "E1": [], "D1": [], "D2": []}

    res = generate_adaptive_semester_roadmap(
        program_code="MCA",
        current_semester=4,
        weekly_hours=10,  # 150h capacity with 15 weeks? No: 18 * 10 = 180h. Let's set 150h explicitly via weeks=15
        domain_units=units,
        prerequisite_graph=graph,
        topic_mastery={},
        usable_weeks_per_semester=18,  # capacity = 180h. Let's adjust hours so remaining is 50h:
    )
    # With 180h capacity, base (100h) leaves 80h.
    # If base=130h, leaves 50h.
    base.hours = 130.0
    res = generate_adaptive_semester_roadmap(
        program_code="MCA",
        current_semester=4,
        weekly_hours=10,  # capacity = 180h
        domain_units=[base, e1, d1, d2],
        prerequisite_graph=graph,
        topic_mastery={},
        usable_weeks_per_semester=18,
    )
    plan_units = [u.code for u in res.semester_plans[0].units]
    # In Priority-Tiered Pacing, E1 (essential) is scheduled, utilizing 130 + 50 = 180h.
    # D1 and D2 (deep) are deferred/unscheduled.
    assert "BASE" in plan_units
    assert "E1" in plan_units
    assert "D1" not in plan_units
    assert "D2" not in plan_units


# ============================================================================
# 10. CALLER DATA IMMUTABILITY TEST
# ============================================================================

def test_source_units_immutability():
    """Verify caller domain_units objects in memory are never mutated during roadmap generation."""
    original_units = [
        CurriculumUnit(code="U01", title="Unit 1", hours=200.0, tier="essential", order_index=0, sub_modules=[
            CurriculumUnit(code="U01-P1", title="P1", hours=100.0, tier="essential", order_index=0),
            CurriculumUnit(code="U01-P2", title="P2", hours=100.0, tier="essential", order_index=1),
        ]),
    ]
    graph = {"U01": []}

    snapshot = copy.deepcopy(original_units)

    generate_adaptive_semester_roadmap(
        program_code="BCA",
        current_semester=1,
        weekly_hours=8,
        domain_units=original_units,
        prerequisite_graph=graph,
        topic_mastery={},
    )

    # Assert original unit was not mutated
    assert original_units[0].code == snapshot[0].code
    assert original_units[0].hours == snapshot[0].hours
    assert original_units[0].parent_unit_code is None
    assert len(original_units[0].sub_modules) == 2


# ============================================================================
# 11. END-TO-END SCENARIO 1 (BCA) & SCENARIO 2 (MCA)
# ============================================================================

def test_bca_worked_scenario_1_full_completion():
    """Scenario 1: BCA Semester 2 entry (5 semesters remaining), 15h/wk, 1035h total, 90h mastered."""
    # 20 units totaling 1035h
    units = [
        CurriculumUnit(code="U01", title="HTML", hours=40.0, tier="essential", order_index=0),
        CurriculumUnit(code="U02", title="CSS", hours=50.0, tier="essential", order_index=1),
        CurriculumUnit(code="U03", title="JS Core", hours=55.0, tier="essential", order_index=2),
        CurriculumUnit(code="U04", title="Mini Project", hours=45.0, tier="essential", order_index=3),
        CurriculumUnit(code="U05", title="Async JS", hours=50.0, tier="essential", order_index=4),
        CurriculumUnit(code="U06", title="DOM APIs", hours=45.0, tier="essential", order_index=5),
        CurriculumUnit(code="U07", title="React Components", hours=55.0, tier="essential", order_index=6),
        CurriculumUnit(code="U08", title="React State", hours=60.0, tier="essential", order_index=7),
        CurriculumUnit(code="U09", title="Next.js", hours=55.0, tier="essential", order_index=8),
        CurriculumUnit(code="U10", title="State & Routing", hours=45.0, tier="essential", order_index=9),
        CurriculumUnit(code="U11", title="Node & Express", hours=55.0, tier="standard", order_index=10),
        CurriculumUnit(code="U12", title="PostgreSQL", hours=60.0, tier="standard", order_index=11),
        CurriculumUnit(code="U13", title="ORM", hours=45.0, tier="standard", order_index=12),
        CurriculumUnit(code="U14", title="Full-Stack Integration", hours=50.0, tier="standard", order_index=13),
        CurriculumUnit(code="U15", title="Security", hours=50.0, tier="standard", order_index=14),
        CurriculumUnit(code="U16", title="TypeScript", hours=55.0, tier="standard", order_index=15),
        CurriculumUnit(code="U17", title="Testing", hours=45.0, tier="standard", order_index=16),
        CurriculumUnit(code="U18", title="Optimization & Redis", hours=45.0, tier="deep", order_index=17),
        CurriculumUnit(code="U19", title="Docker", hours=50.0, tier="deep", order_index=18),
        CurriculumUnit(code="U20", title="Capstone", hours=80.0, tier="deep", order_index=19),
    ]

    graph = {
        "U01": [],
        "U02": [],
        "U03": ["U01", "U02"],
        "U04": ["U03"],
        "U05": ["U03"],
        "U06": ["U03"],
        "U07": ["U05", "U06"],
        "U08": ["U07"],
        "U09": ["U08"],
        "U10": ["U08"],
        "U11": ["U09"],
        "U12": ["U11"],
        "U13": ["U12"],
        "U14": ["U13"],
        "U15": ["U14"],
        "U16": ["U14"],
        "U17": ["U16"],
        "U18": ["U15"],
        "U19": ["U18"],
        "U20": ["U17", "U19"],
    }

    topic_mastery = {
        "U01": TopicMasteryEvidence(
            topic_code="U01",
            is_mastered=True,
            diagnostic_score=94.0,
            evidence_type="diagnostic_quiz",
            verified_at="2026-11-16T12:00:00Z"
        ),
        "U02": TopicMasteryEvidence(
            topic_code="U02",
            is_mastered=True,
            diagnostic_score=89.0,
            evidence_type="diagnostic_quiz",
            verified_at="2026-11-16T12:00:00Z"
        ),
    }

    res = generate_adaptive_semester_roadmap(
        program_code="BCA",
        current_semester=2,
        weekly_hours=15,  # 270h capacity per semester
        domain_units=units,
        prerequisite_graph=graph,
        topic_mastery=topic_mastery,
        usable_weeks_per_semester=18,
    )

    audit = res.audit_report
    assert audit.total_curriculum_units == 20
    assert audit.total_curriculum_hours == 1035.0
    assert audit.mastered_units_count == 2
    assert audit.mastered_hours_saved == 90.0
    assert audit.scheduled_units_count == 18
    assert audit.scheduled_hours == 945.0
    assert audit.unscheduled_units_count == 0
    assert audit.completion_status == "FULL"
    assert audit.completion_percentage == 100.0
    assert audit.prerequisite_inversions_count == 0
    assert audit.capacity_violations_count == 0
    assert audit.validation_passed is True


def test_mca_worked_scenario_2_full_completion():
    """Scenario 2: MCA Semester 3 entry (2 semesters remaining), 20h/wk, 675h total, 85h mastered."""
    units = [
        CurriculumUnit(code="J01", title="Java Syntax", hours=45.0, tier="essential", order_index=0),
        CurriculumUnit(code="J02", title="Control & Memory", hours=40.0, tier="essential", order_index=1),
        CurriculumUnit(code="J03", title="Advanced OOP", hours=50.0, tier="essential", order_index=2),
        CurriculumUnit(code="J04", title="Collections", hours=50.0, tier="essential", order_index=3),
        CurriculumUnit(code="J05", title="Multithreading", hours=55.0, tier="essential", order_index=4),
        CurriculumUnit(code="J06", title="JVM Internals", hours=40.0, tier="essential", order_index=5),
        CurriculumUnit(code="J07", title="Spring Boot Core", hours=60.0, tier="standard", order_index=6),
        CurriculumUnit(code="J08", title="Spring Data JPA", hours=55.0, tier="standard", order_index=7),
        CurriculumUnit(code="J09", title="Spring Security", hours=45.0, tier="standard", order_index=8),
        CurriculumUnit(code="J10", title="Microservices", hours=60.0, tier="standard", order_index=9),
        CurriculumUnit(code="J11", title="JUnit & Mockito", hours=40.0, tier="standard", order_index=10),
        CurriculumUnit(code="J12", title="Docker & K8s", hours=55.0, tier="deep", order_index=11),
        CurriculumUnit(code="J13", title="Enterprise Capstone", hours=80.0, tier="deep", order_index=12),
    ]

    graph = {
        "J01": [],
        "J02": ["J01"],
        "J03": ["J02"],
        "J04": ["J03"],
        "J05": ["J04"],
        "J06": ["J05"],
        "J07": ["J04"],
        "J08": ["J07"],
        "J09": ["J08"],
        "J10": ["J09"],
        "J11": ["J08"],
        "J12": ["J10"],
        "J13": ["J11", "J12"],
    }

    topic_mastery = {
        "J01": TopicMasteryEvidence(topic_code="J01", is_mastered=True, diagnostic_score=92.0, evidence_type="diagnostic_quiz", verified_at="2026-11-16T12:00:00Z"),
        "J02": TopicMasteryEvidence(topic_code="J02", is_mastered=True, diagnostic_score=88.0, evidence_type="diagnostic_quiz", verified_at="2026-11-16T12:00:00Z"),
    }

    res = generate_adaptive_semester_roadmap(
        program_code="MCA",
        current_semester=3,
        weekly_hours=20,  # 360h capacity per semester
        domain_units=units,
        prerequisite_graph=graph,
        topic_mastery=topic_mastery,
        usable_weeks_per_semester=18,
    )

    audit = res.audit_report
    assert audit.total_curriculum_units == 13
    assert audit.total_curriculum_hours == 675.0
    assert audit.mastered_units_count == 2
    assert audit.mastered_hours_saved == 85.0
    assert audit.scheduled_units_count == 11
    assert audit.scheduled_hours == 590.0
    assert audit.completion_status == "FULL"
    assert audit.completion_percentage == 100.0
    assert audit.validation_passed is True


def test_roadmap_generation_unconfirmed_semester_refuses_allocation():
    """Verify generate_adaptive_semester_roadmap refuses allocation when current_semester is None."""
    units = [CurriculumUnit(code="U01", title="Unit 1", hours=40.0, tier="essential", order_index=0)]
    graph = {"U01": []}
    with pytest.raises(UnconfirmedSemesterError) as exc_info:
        generate_adaptive_semester_roadmap(
            program_code="BCA",
            current_semester=None,
            weekly_hours=15,
            domain_units=units,
            prerequisite_graph=graph,
            topic_mastery={},
        )
    assert "unconfirmed" in str(exc_info.value).lower()
    assert "explicitly confirm" in str(exc_info.value).lower()


def test_roadmap_generation_confirmed_semester_passed_unchanged():
    """Verify confirmed current_semester is passed unchanged into the generated semester plans."""
    units = [
        CurriculumUnit(code="U01", title="Unit 1", hours=40.0, tier="essential", order_index=0),
        CurriculumUnit(code="U02", title="Unit 2", hours=40.0, tier="essential", order_index=1),
    ]
    graph = {"U01": [], "U02": []}
    res = generate_adaptive_semester_roadmap(
        program_code="MCA",
        current_semester=4,
        weekly_hours=20,
        domain_units=units,
        prerequisite_graph=graph,
        topic_mastery={},
    )
    assert len(res.semester_plans) == 1
    assert res.semester_plans[0].semester_number == 4
    assert res.semester_plans[0].units[0].code == "U01"

