"""Adaptive Intelligence & Visual Learning Engine — Phase 1: Semester Allocation Engine.

Deterministic, capacity-respecting semester roadmap generator for BCA (3-Year / 6-Sem)
and MCA (2-Year / 4-Sem) students with Priority-Tiered Topological Pacing and 10-layer
mathematical ledger reconciliation.
"""

from dataclasses import dataclass, field
from typing import Literal, Optional
import copy
import math


class InvalidSemesterInputError(Exception):
    """Raised when current_semester is out of bounds for the degree program."""
    pass


class UnconfirmedSemesterError(InvalidSemesterInputError):
    """Raised when roadmap generation is requested for a profile with an unconfirmed current_semester (None)."""
    pass


class InvalidStudyCapacityInputError(Exception):
    """Raised when weekly_hours or usable_weeks_per_semester are outside documented limits."""
    pass


class InvalidProgramCodeError(Exception):
    """Raised when an unsupported program code is supplied."""
    pass


class InvalidCurriculumUnitError(Exception):
    """Raised when a unit has invalid hours (non-finite, negative, zero), invalid title, or invalid tier."""
    pass


class HourConservationError(Exception):
    """Raised when the sum of sub-module hours does not equal the decomposed parent unit hours."""
    pass


class OversizedSubModuleError(Exception):
    """Raised when an atomic sub-module exceeds single-semester capacity."""
    pass


class InvalidMasteryEvidenceError(Exception):
    """Raised when diagnostic mastery evidence fails schema, range, or code matching checks."""
    pass


class InvalidPrerequisiteGraphError(Exception):
    """Raised when prerequisite graph structure is malformed (not a dict or contains invalid collections)."""
    pass


class DuplicatePrerequisiteGraphKeyError(Exception):
    """Raised when prerequisite graph contains duplicate or colliding keys after whitespace normalization."""
    pass


class DuplicatePrerequisiteReferenceError(Exception):
    """Raised when a unit references duplicate prerequisite codes in its dependency list."""
    pass


class PrerequisiteCycleError(Exception):
    """Raised when a circular dependency is detected in the curriculum prerequisite graph."""
    pass


class InvalidPrerequisiteReferenceError(Exception):
    """Raised when a unit references a non-existent prerequisite code."""
    pass


class PrerequisiteSelfDependencyError(Exception):
    """Raised when a unit or sub-module depends on itself."""
    pass


class DuplicateUnitCodeError(Exception):
    """Raised when a unit or sub-module code collides with an existing code."""
    pass


class InvalidUnitIdentifierError(Exception):
    """Raised when a curriculum unit code is empty, whitespace, or invalid."""
    pass


class NestedSubModuleError(Exception):
    """Raised when a sub-module contains nested child sub-modules (policy prohibits multi-level nesting)."""
    pass


class LedgerReconciliationError(Exception):
    """Raised when post-generation audit reveals a mathematical discrepancy or unclassified unit."""
    pass


@dataclass
class CurriculumUnit:
    code: str
    title: str
    hours: float
    tier: Literal["essential", "standard", "deep"]
    order_index: int
    sub_modules: list["CurriculumUnit"] = field(default_factory=list)
    parent_unit_code: Optional[str] = None  # Populated when unit is a child sub-module


@dataclass
class TopicMasteryEvidence:
    topic_code: str
    is_mastered: bool
    diagnostic_score: float  # 0.0 to 100.0
    evidence_type: Literal["diagnostic_quiz", "completed_checkpoint", "prior_exemption"]
    verified_at: str


@dataclass
class UnitStatusRecord:
    unit_code: str
    title: str
    hours: float
    status: Literal[
        "SCHEDULED",
        "ALREADY_MASTERED",
        "SPLIT_INTO_MODULES",
        "DEFERRED_CAPACITY",
        "BLOCKED_BY_PREREQUISITE",
        "UNSCHEDULED_CAPACITY_DEFICIT",
        "UNSCHEDULED_EXCEEDS_SEMESTER_CAPACITY",
    ]
    assigned_semester: Optional[int] = None
    scheduling_history: list[str] = field(default_factory=list)
    is_decomposed_parent: bool = False
    parent_unit_code: Optional[str] = None  # Preserved across ALL lifecycle transitions
    reason: str = ""


@dataclass
class SemesterPlan:
    semester_number: int
    calendar_duration: str
    usable_study_weeks: int
    capacity_hours: float
    allocated_hours: float
    utilization_pct: float
    units: list[CurriculumUnit]
    rationale: str


@dataclass
class RoadmapAuditReport:
    total_curriculum_units: int
    total_curriculum_hours: float
    mastered_units_count: int
    mastered_hours_saved: float
    scheduled_units_count: int
    scheduled_hours: float
    unscheduled_units_count: int
    unscheduled_curriculum_hours: float
    # Disaggregated Shortfall Metrics (Mutually Exclusive Partition)
    capacity_deficit_hours: float
    prerequisite_blocked_hours: float
    oversized_unschedulable_hours: float
    total_available_capacity: float
    completion_status: Literal["FULL", "PARTIAL"]
    shortfall_categories: list[Literal["CAPACITY_DEFICIT", "PREREQUISITE_BLOCKED", "OVERSIZED_UNSCHEDULABLE"]]
    completion_percentage: float
    prerequisite_inversions_count: int
    capacity_violations_count: int
    validation_passed: bool
    actionable_recommendations: list[str]


@dataclass
class RoadmapGenerationResult:
    semester_plans: list[SemesterPlan]
    unit_ledger: dict[str, UnitStatusRecord]
    audit_report: RoadmapAuditReport


def validate_input_parameters(
    program_code: str,
    current_semester: Optional[int],
    weekly_hours: int,
    usable_weeks_per_semester: int = 18,
) -> tuple[int, int]:
    """
    Validates all caller arguments against documented product limits.
    Rejects out-of-bounds inputs without silent clamping.
    Returns (total_semesters, remaining_semesters).
    """
    if current_semester is None:
        raise UnconfirmedSemesterError(
            f"Current semester is unconfirmed for {program_code}. Please explicitly confirm your current semester "
            f"({'1-6' if program_code == 'BCA' else '1-4'} for {program_code}) before generating an adaptive roadmap."
        )
    if program_code == "BCA":
        total_semesters = 6
        if not (1 <= current_semester <= 6):
            raise InvalidSemesterInputError(f"Invalid current_semester {current_semester} for BCA. Must be between 1 and 6.")
    elif program_code == "MCA":
        total_semesters = 4
        if not (1 <= current_semester <= 4):
            raise InvalidSemesterInputError(f"Invalid current_semester {current_semester} for MCA. Must be between 1 and 4.")
    else:
        raise InvalidProgramCodeError(f"Unsupported program code '{program_code}'. Only BCA and MCA are supported in this release.")

    if not (5 <= weekly_hours <= 30):
        raise InvalidStudyCapacityInputError(f"weekly_hours must be between 5 and 30. Received: {weekly_hours}.")

    if not (16 <= usable_weeks_per_semester <= 20):
        raise InvalidStudyCapacityInputError(f"usable_weeks_per_semester must be between 16 and 20. Received: {usable_weeks_per_semester}.")

    remaining_semesters = total_semesters - current_semester + 1
    return total_semesters, remaining_semesters


def validate_domain_units_integrity(
    domain_units: list[CurriculumUnit],
) -> None:
    """
    Validates curriculum units structure and numeric properties:
    1. Rejects empty, whitespace, or invalid identifiers.
    2. Rejects duplicate unit codes across original units.
    3. Validates numeric finite positive hours: rejects NaN, inf, negative, and zero hours.
       (Policy: Technical study units must have hours > 0.0).
    4. Validates title, tier in {"essential", "standard", "deep"}, and order_index >= 0.
    5. Enforces Nested Sub-Module Policy (Option B): Sub-modules must be atomic (zero nested sub-modules).
    6. Validates sub-module hour conservation (sum == parent.hours within 1e-6).
    7. Normalizes identifiers cleanly using strip().
    """
    seen_codes: set[str] = set()

    for u in domain_units:
        # Identifier validation
        if not u.code or not isinstance(u.code, str) or not u.code.strip():
            raise InvalidUnitIdentifierError(f"Curriculum unit contains empty or invalid code: {u!r}")
        clean_code = u.code.strip()
        u.code = clean_code
        if clean_code in seen_codes:
            raise DuplicateUnitCodeError(f"Duplicate curriculum unit code detected in domain syllabus: '{clean_code}'.")
        seen_codes.add(clean_code)

        # Title validation
        if not u.title or not isinstance(u.title, str) or not u.title.strip():
            raise InvalidCurriculumUnitError(f"Unit '{clean_code}' has empty or invalid title.")
        u.title = u.title.strip()

        # Tier validation
        if u.tier not in ["essential", "standard", "deep"]:
            raise InvalidCurriculumUnitError(f"Unit '{clean_code}' has invalid tier '{u.tier}'. Must be essential, standard, or deep.")

        # Order index validation
        if not isinstance(u.order_index, int) or u.order_index < 0:
            raise InvalidCurriculumUnitError(f"Unit '{clean_code}' has invalid order_index {u.order_index}. Must be an integer >= 0.")

        # Numeric finite hours validation
        if not isinstance(u.hours, (int, float)) or math.isnan(u.hours) or math.isinf(u.hours) or u.hours <= 0.0:
            raise InvalidCurriculumUnitError(f"Unit '{clean_code}' has invalid hours {u.hours}. Must be a finite positive number (> 0.0).")
        u.hours = float(u.hours)

        # Enforce 1-level atomic sub-module policy
        if u.sub_modules:
            sub_hours_sum = 0.0
            for sub in u.sub_modules:
                if not sub.code or not isinstance(sub.code, str) or not sub.code.strip():
                    raise InvalidUnitIdentifierError(f"Sub-module in unit '{clean_code}' has empty or invalid code.")
                clean_sub_code = sub.code.strip()
                sub.code = clean_sub_code
                if clean_sub_code in seen_codes:
                    raise DuplicateUnitCodeError(f"Sub-module code '{clean_sub_code}' collides with an existing code.")
                seen_codes.add(clean_sub_code)

                # Sub-module title validation
                if not sub.title or not isinstance(sub.title, str) or not sub.title.strip():
                    raise InvalidCurriculumUnitError(f"Sub-module '{clean_sub_code}' has empty or invalid title.")
                sub.title = sub.title.strip()

                # Sub-module tier & order index
                if sub.tier not in ["essential", "standard", "deep"]:
                    raise InvalidCurriculumUnitError(f"Sub-module '{clean_sub_code}' has invalid tier '{sub.tier}'.")
                if not isinstance(sub.order_index, int) or sub.order_index < 0:
                    raise InvalidCurriculumUnitError(f"Sub-module '{clean_sub_code}' has invalid order_index {sub.order_index}.")

                # Sub-module numeric finite hours
                if not isinstance(sub.hours, (int, float)) or math.isnan(sub.hours) or math.isinf(sub.hours) or sub.hours <= 0.0:
                    raise InvalidCurriculumUnitError(f"Sub-module '{clean_sub_code}' has invalid hours {sub.hours}. Must be finite positive number (> 0.0).")
                sub.hours = float(sub.hours)
                sub_hours_sum += sub.hours

                # Prohibit nested sub-modules
                if sub.sub_modules and len(sub.sub_modules) > 0:
                    raise NestedSubModuleError(
                        f"Nested sub-modules are prohibited. Unit '{clean_code}' -> sub-module '{clean_sub_code}' contains child sub-modules."
                    )

            # Hour conservation check between parent and children
            if abs(sub_hours_sum - u.hours) >= 1e-6:
                raise HourConservationError(
                    f"Sub-module sum ({sub_hours_sum}h) does not equal parent unit '{clean_code}' hours ({u.hours}h)."
                )


def validate_and_normalize_prerequisite_graph(
    raw_graph: dict[str, list[str]],
    valid_codes: set[str],
) -> dict[str, list[str]]:
    """
    Validates and normalizes the prerequisite dependency graph:
    1. Validates that raw_graph is a dictionary.
    2. Rejects duplicate or colliding keys after whitespace stripping (raising DuplicatePrerequisiteGraphKeyError).
    3. Validates that each dependency list is a valid list of non-empty strings.
    4. Detects duplicate edges within a unit's prerequisite list (raising DuplicatePrerequisiteReferenceError).
    5. Rejects self-dependencies (raising PrerequisiteSelfDependencyError).
    6. Rejects unknown keys or prerequisite references not in valid_codes (raising InvalidPrerequisiteReferenceError).
    7. Runs Kahn's algorithm to detect cycles, raising PrerequisiteCycleError if circular.
    8. Returns a clean, normalized dict mapping stripped keys to stripped prerequisite lists.
    """
    if not isinstance(raw_graph, dict):
        raise InvalidPrerequisiteGraphError(f"Prerequisite graph must be a dict. Received: {type(raw_graph).__name__}")

    normalized: dict[str, list[str]] = {}
    seen_raw_keys: dict[str, str] = {}  # clean_k -> original_k

    for k, prereq_list in raw_graph.items():
        if not isinstance(k, str) or not k.strip():
            raise InvalidPrerequisiteGraphError(f"Prerequisite graph contains empty or non-string key: {k!r}")
        clean_k = k.strip()

        if clean_k in seen_raw_keys:
            raise DuplicatePrerequisiteGraphKeyError(
                f"Collision in prerequisite graph keys after normalization: '{clean_k}' matches both '{seen_raw_keys[clean_k]}' and '{k}'."
            )
        seen_raw_keys[clean_k] = k

        if not isinstance(prereq_list, list):
            raise InvalidPrerequisiteGraphError(f"Prerequisites for unit '{clean_k}' must be a list. Received: {type(prereq_list).__name__}")

        clean_prereqs: list[str] = []
        seen_prereqs_for_unit: set[str] = set()

        for p in prereq_list:
            if not isinstance(p, str) or not p.strip():
                raise InvalidPrerequisiteReferenceError(f"Unit '{clean_k}' contains empty or non-string prerequisite: {p!r}")
            clean_p = p.strip()

            if clean_p == clean_k:
                raise PrerequisiteSelfDependencyError(f"Unit '{clean_k}' cannot depend on itself.")

            if clean_p in seen_prereqs_for_unit:
                raise DuplicatePrerequisiteReferenceError(f"Unit '{clean_k}' contains duplicate prerequisite reference: '{clean_p}'.")
            seen_prereqs_for_unit.add(clean_p)
            clean_prereqs.append(clean_p)

        normalized[clean_k] = clean_prereqs

    # Validate that all graph keys and prerequisite references exist in valid_codes
    for code, prereqs in normalized.items():
        if code not in valid_codes:
            raise InvalidPrerequisiteReferenceError(f"Prerequisite graph references unknown unit '{code}'.")
        for p in prereqs:
            if p not in valid_codes:
                raise InvalidPrerequisiteReferenceError(f"Unit '{code}' references non-existent prerequisite '{p}'.")

    # Kahn's Algorithm for cycle detection
    in_degree = {code: 0 for code in valid_codes}
    adj: dict[str, list[str]] = {code: [] for code in valid_codes}
    for code, prereqs in normalized.items():
        for p in prereqs:
            adj[p].append(code)
            in_degree[code] += 1

    queue = [c for c, deg in in_degree.items() if deg == 0]
    visited_count = 0
    while queue:
        curr = queue.pop(0)
        visited_count += 1
        for neighbor in adj[curr]:
            in_degree[neighbor] -= 1
            if in_degree[neighbor] == 0:
                queue.append(neighbor)

    if visited_count < len(valid_codes):
        cycle_nodes = [c for c, deg in in_degree.items() if deg > 0]
        raise PrerequisiteCycleError(f"Circular prerequisite dependency detected involving units: {cycle_nodes}")

    return normalized


def topological_sort(
    units: list[CurriculumUnit],
    prerequisite_graph: dict[str, list[str]],
    completed_or_mastered_codes: Optional[set[str]] = None,
) -> list[CurriculumUnit]:
    """
    Deterministic topological sort of curriculum units using Kahn's algorithm with priority-tiered tie-breaking.
    1. Deterministic priority queue: Nodes with in-degree 0 are sorted by (TIER_PRIORITY, order_index, code)
       ensuring essential units precede standard and deep units whenever multiple units are unblocked.
    2. Mastered nodes: Mastered prerequisites are considered already satisfied and do not contribute to in-degree.
    3. Oversized indivisible nodes: Retained in the graph and ordered topologically like any other node.
    4. Split-parent replacement: Normalized units contain only child sub-modules; parent nodes have already been decomposed.
    5. Cycle protection: Raises PrerequisiteCycleError if graph contains cycles.
    6. Missing prerequisites: If a unit references a code not in units and not in completed_or_mastered_codes, raises InvalidPrerequisiteReferenceError.
    """
    TIER_PRIORITY: dict[str, int] = {"essential": 1, "standard": 2, "deep": 3}
    mastered = completed_or_mastered_codes or set()
    unit_map = {u.code: u for u in units}
    known_codes = set(unit_map.keys()) | mastered

    in_degree = {u.code: 0 for u in units}
    adj: dict[str, list[str]] = {u.code: [] for u in units}

    for u in units:
        prereqs = prerequisite_graph.get(u.code, [])
        for p in prereqs:
            if p not in known_codes:
                raise InvalidPrerequisiteReferenceError(f"Unit '{u.code}' references unknown prerequisite '{p}'.")
            if p in unit_map:
                adj[p].append(u.code)
                in_degree[u.code] += 1

    # Deterministic priority queue: sort in-degree 0 candidates by tier priority, then order_index, then unit code
    queue = [u for u in units if in_degree[u.code] == 0]
    queue.sort(key=lambda u: (TIER_PRIORITY.get(u.tier, 99), u.order_index, u.code))

    ordered: list[CurriculumUnit] = []
    while queue:
        curr = queue.pop(0)
        ordered.append(curr)

        freed = []
        for neighbor_code in adj[curr.code]:
            in_degree[neighbor_code] -= 1
            if in_degree[neighbor_code] == 0:
                freed.append(unit_map[neighbor_code])

        if freed:
            queue.extend(freed)
            queue.sort(key=lambda u: (TIER_PRIORITY.get(u.tier, 99), u.order_index, u.code))

    if len(ordered) < len(units):
        cycle_codes = [u.code for u in units if in_degree[u.code] > 0]
        raise PrerequisiteCycleError(f"Topological sort failed. Circular dependency detected involving: {cycle_codes}")

    return ordered


def count_prerequisite_inversions(
    semester_plans: list[SemesterPlan],
    prerequisite_graph: dict[str, list[str]],
    verified_mastered_codes: set[str],
    parent_to_terminal_map: Optional[dict[str, str]] = None,
) -> int:
    """
    Counts prerequisite ordering violations across scheduled semester plans.
    An inversion occurs if:
    1. Unit U is scheduled in Semester S_u, but prerequisite P is scheduled in Semester S_p with S_p > S_u (Cross-semester inversion).
    2. Unit U and prerequisite P are in the same semester S, but P appears AFTER U in the unit sequence (Same-semester intra-sequence inversion).
    3. Unit U is scheduled, but prerequisite P is NEVER scheduled and NOT in verified_mastered_codes (Unfulfilled dependency violation).
    """
    terminal_map = parent_to_terminal_map or {}
    schedule_position: dict[str, tuple[int, int]] = {}
    for plan in semester_plans:
        for idx, u in enumerate(plan.units):
            schedule_position[u.code] = (plan.semester_number, idx)

    inversions = 0
    for plan in semester_plans:
        for idx, u in enumerate(plan.units):
            prereqs = prerequisite_graph.get(u.code, [])
            for raw_p in prereqs:
                p = terminal_map.get(raw_p, raw_p)
                if p in verified_mastered_codes:
                    continue
                if p not in schedule_position:
                    # Prerequisite was NEVER scheduled! Fatal prerequisite violation
                    inversions += 1
                else:
                    p_sem, p_idx = schedule_position[p]
                    u_sem, u_idx = plan.semester_number, idx
                    if p_sem > u_sem:
                        inversions += 1
                    elif p_sem == u_sem and p_idx >= u_idx:
                        inversions += 1

    return inversions


def generate_semester_rationale(
    program: Literal["BCA", "MCA"],
    semester_number: int,
    units: list[CurriculumUnit],
    total_hours: float,
    capacity_hours: float,
) -> str:
    """
    Deterministic synthesis rationale describing educational focus, load pacing, and exam readiness.
    """
    utilization_pct = (total_hours / capacity_hours * 100.0) if capacity_hours > 0 else 0.0
    buffer_hours = max(0.0, capacity_hours - total_hours)

    if not units:
        return f"{program} Semester {semester_number}: No units scheduled due to prerequisite blocks or degree completion."

    primary_focus = units[0].title
    secondary_focus = units[-1].title if len(units) > 1 else primary_focus

    load_profile = "Light Foundation Sprint" if utilization_pct < 60.0 else ("Balanced Mastery Cadence" if utilization_pct <= 85.0 else "Intensive Production Sprint")

    return (
        f"{program} Semester {semester_number} ({load_profile}): Focuses on {primary_focus} through {secondary_focus}. "
        f"Allocates {total_hours:.1f}h across {len(units)} units ({utilization_pct:.1f}% capacity utilization), "
        f"maintaining a {buffer_hours:.1f}h buffer for institutional examinations, lab practicals, and project review."
    )


def generate_adaptive_semester_roadmap(
    program_code: Literal["BCA", "MCA"],
    current_semester: Optional[int],
    weekly_hours: int,
    domain_units: list[CurriculumUnit],
    prerequisite_graph: dict[str, list[str]],
    topic_mastery: dict[str, TopicMasteryEvidence],  # Topic-specific evidence ONLY
    usable_weeks_per_semester: int = 18,
) -> RoadmapGenerationResult:
    """
    Deterministic, capacity-respecting semester roadmap generator using Priority-Tiered Topological Pacing.
    Enforces:
    1. Strict input validation without silent clamping.
    2. Absolute source data immutability via deep copy of caller curriculum units.
    3. Universal curriculum blueprint integrity decoupled from individual student capacity.
    4. Collision-safe prerequisite graph normalization without key overwrites.
    5. Topic-specific diagnostic mastery verification (score >= 85%, valid evidence).
    6. Strict 1-level atomic sub-module decomposition with parent-child ledger lineage.
    7. Oversized indivisible dependency node preservation.
    8. Post-split graph DAG re-validation via Kahn's algorithm.
    9. Deterministic Priority-Tiered Topological Pacing Allocation (essential > standard > deep).
    10. Bijective ledger and semester plan reconciliation.
    """
    # Step 1: Input Validation
    total_semesters, remaining_semesters = validate_input_parameters(
        program_code, current_semester, weekly_hours, usable_weeks_per_semester
    )
    sem_capacity_hours = float(usable_weeks_per_semester * weekly_hours)
    total_remaining_capacity = float(remaining_semesters * sem_capacity_hours)

    # Step 2: Source Immutability via Deep Copy
    working_units: list[CurriculumUnit] = copy.deepcopy(domain_units)

    # Step 3: Curriculum Structure, Identifier, and Numeric Integrity Validation
    validate_domain_units_integrity(working_units)

    # Step 4: Collision-Safe Prerequisite Graph Normalization & Validation
    valid_blueprint_codes = {u.code for u in working_units} | {sub.code for u in working_units for sub in u.sub_modules}
    local_prereq_graph = validate_and_normalize_prerequisite_graph(prerequisite_graph, valid_blueprint_codes)

    unit_ledger: dict[str, UnitStatusRecord] = {}
    completed_or_mastered_codes: set[str] = set()

    # Step 5: Evaluate Topic-Specific Diagnostic Mastery
    pending_units: list[CurriculumUnit] = []
    for u in working_units:
        evidence = topic_mastery.get(u.code)
        if evidence:
            clean_evidence_code = evidence.topic_code.strip()
            if clean_evidence_code != u.code:
                raise InvalidMasteryEvidenceError(f"Mismatched evidence: key '{u.code}' != topic '{clean_evidence_code}'.")
            if not (0.0 <= evidence.diagnostic_score <= 100.0):
                raise InvalidMasteryEvidenceError(f"Invalid score {evidence.diagnostic_score} for topic '{u.code}'. Must be 0-100.")
            if evidence.evidence_type not in ["diagnostic_quiz", "completed_checkpoint", "prior_exemption"]:
                raise InvalidMasteryEvidenceError(f"Invalid evidence_type '{evidence.evidence_type}' for topic '{u.code}'.")
            if not evidence.verified_at:
                raise InvalidMasteryEvidenceError(f"Mastery evidence for topic '{u.code}' lacks verification timestamp.")

            if evidence.is_mastered and evidence.diagnostic_score >= 85.0:
                unit_ledger[u.code] = UnitStatusRecord(
                    unit_code=u.code,
                    title=u.title,
                    hours=u.hours,
                    status="ALREADY_MASTERED",
                    assigned_semester=None,
                    scheduling_history=["VERIFIED_MASTERED"],
                    is_decomposed_parent=False,
                    parent_unit_code=None,
                    reason=f"Verified topic mastery via {evidence.evidence_type} (score: {evidence.diagnostic_score}%)."
                )
                completed_or_mastered_codes.add(u.code)
                continue

        pending_units.append(u)

    # Step 6: Handle Oversized Units with Strict Lineage and Hour Conservation
    normalized_units: list[CurriculumUnit] = []

    for u in pending_units:
        if u.hours > sem_capacity_hours:
            if u.sub_modules and len(u.sub_modules) > 0:
                # Register parent in ledger as structural decomposed parent
                unit_ledger[u.code] = UnitStatusRecord(
                    unit_code=u.code,
                    title=u.title,
                    hours=u.hours,
                    status="SPLIT_INTO_MODULES",
                    scheduling_history=["SPLIT_INTO_MODULES"],
                    is_decomposed_parent=True,
                    parent_unit_code=None,
                    reason=f"Unit requires {u.hours}h > {sem_capacity_hours}h capacity. Decomposed into {len(u.sub_modules)} atomic modules."
                )

                # Wire sub-modules and explicitly stamp parent_unit_code
                prev_sub_code = None
                for sub in u.sub_modules:
                    sub.parent_unit_code = u.code  # Lineage stamped on child CurriculumUnit
                    normalized_units.append(sub)
                    inherited_prereqs = list(local_prereq_graph.get(u.code, []))
                    if prev_sub_code:
                        inherited_prereqs.append(prev_sub_code)
                    local_prereq_graph[sub.code] = inherited_prereqs
                    prev_sub_code = sub.code

                    # Evaluate atomic sub-module relative to student's semester capacity
                    if sub.hours > sem_capacity_hours:
                        init_status = "UNSCHEDULED_EXCEEDS_SEMESTER_CAPACITY"
                        init_reason = f"Atomic sub-module requires {sub.hours}h > {sem_capacity_hours}h single semester capacity."
                    else:
                        init_status = "BLOCKED_BY_PREREQUISITE" if local_prereq_graph.get(sub.code) else "DEFERRED_CAPACITY"
                        init_reason = f"Atomic child sub-module of decomposed parent '{u.code}'."

                    unit_ledger[sub.code] = UnitStatusRecord(
                        unit_code=sub.code,
                        title=sub.title,
                        hours=sub.hours,
                        status=init_status,
                        scheduling_history=["INITIALIZED"],
                        is_decomposed_parent=False,
                        parent_unit_code=u.code,
                        reason=init_reason
                    )

                # Re-wire external dependents to terminal sub-module
                terminal_sub_code = u.sub_modules[-1].code
                for other_code, prereqs in local_prereq_graph.items():
                    if u.code in prereqs:
                        local_prereq_graph[other_code] = [terminal_sub_code if p == u.code else p for p in prereqs]

                # Remove parent code from local graph now that children represent it
                local_prereq_graph.pop(u.code, None)
            else:
                # Indivisible oversized unit: preserved as terminal unschedulable node
                normalized_units.append(u)
                unit_ledger[u.code] = UnitStatusRecord(
                    unit_code=u.code,
                    title=u.title,
                    hours=u.hours,
                    status="UNSCHEDULED_EXCEEDS_SEMESTER_CAPACITY",
                    scheduling_history=["OVERSIZED_INDIVISIBLE"],
                    is_decomposed_parent=False,
                    parent_unit_code=None,
                    reason=f"Unit requires {u.hours}h > {sem_capacity_hours}h capacity and has no sub-modules."
                )
        else:
            normalized_units.append(u)

    # Step 7: Post-Split Graph Re-validation
    active_valid_codes = {u.code for u in normalized_units} | completed_or_mastered_codes
    in_deg = {c: 0 for c in active_valid_codes}
    adj_map: dict[str, list[str]] = {c: [] for c in active_valid_codes}
    for c, prereqs in local_prereq_graph.items():
        if c in in_deg:
            for p in prereqs:
                if p in in_deg:
                    adj_map[p].append(c)
                    in_deg[c] += 1
    q = [c for c, d in in_deg.items() if d == 0]
    visited_post_count = 0
    while q:
        curr = q.pop(0)
        visited_post_count += 1
        for nbr in adj_map[curr]:
            in_deg[nbr] -= 1
            if in_deg[nbr] == 0:
                q.append(nbr)
    if visited_post_count < len(active_valid_codes):
        cycle_codes = [c for c, d in in_deg.items() if d > 0]
        raise PrerequisiteCycleError(f"Post-split circular dependency detected involving units: {cycle_codes}")

    # Step 8: Deterministic Topological Sort
    ordered_units = topological_sort(normalized_units, local_prereq_graph, completed_or_mastered_codes)

    # Step 9: Deterministic Priority-Tiered Topological Pacing Allocation across Semesters
    TIER_PRIORITY: dict[str, int] = {"essential": 1, "standard": 2, "deep": 3}
    semester_plans: list[SemesterPlan] = []
    active_pool: list[CurriculumUnit] = list(ordered_units)

    for sem_offset in range(remaining_semesters):
        target_sem_num = current_semester + sem_offset
        sem_units: list[CurriculumUnit] = []
        accumulated_hours = 0.0
        deferred_in_current_sem: set[str] = set()

        while True:
            # Find all candidates in active_pool whose prerequisites are fully satisfied
            # and that have not already been deferred in this semester or are oversized indivisible
            eligible_candidates: list[CurriculumUnit] = []
            for candidate in active_pool:
                if candidate.code in deferred_in_current_sem:
                    continue
                if candidate.hours > sem_capacity_hours:
                    # Oversized indivisible units can never fit in any single semester
                    continue
                prereqs = local_prereq_graph.get(candidate.code, [])
                if all(p in completed_or_mastered_codes for p in prereqs):
                    eligible_candidates.append(candidate)

            if not eligible_candidates:
                break

            # Sort eligible candidates deterministically by priority tier, then order_index, then code
            eligible_candidates.sort(
                key=lambda u: (TIER_PRIORITY.get(u.tier, 99), u.order_index, u.code)
            )

            # Try to schedule the highest-priority eligible candidate
            scheduled_any = False
            for candidate in eligible_candidates:
                if (accumulated_hours + candidate.hours) <= sem_capacity_hours:
                    sem_units.append(candidate)
                    accumulated_hours += candidate.hours
                    completed_or_mastered_codes.add(candidate.code)

                    history = unit_ledger.get(candidate.code, UnitStatusRecord(candidate.code, candidate.title, candidate.hours, "SCHEDULED")).scheduling_history
                    history.append(f"SCHEDULED_SEM_{target_sem_num}")
                    unit_ledger[candidate.code] = UnitStatusRecord(
                        unit_code=candidate.code,
                        title=candidate.title,
                        hours=candidate.hours,
                        status="SCHEDULED",
                        assigned_semester=target_sem_num,
                        scheduling_history=history,
                        is_decomposed_parent=False,
                        parent_unit_code=candidate.parent_unit_code,  # LINEAGE PRESERVED
                        reason=f"Scheduled in Semester {target_sem_num} ({accumulated_hours:.1f}/{sem_capacity_hours:.1f}h utilized)."
                    )
                    active_pool = [u for u in active_pool if u.code != candidate.code]
                    scheduled_any = True
                    break  # Break out to re-evaluate eligible candidates with newly unlocked units
                else:
                    # Exceeds remaining capacity of current semester; record deferral
                    deferred_in_current_sem.add(candidate.code)
                    defer_entry = f"DEFERRED_SEM_{target_sem_num}"
                    history = unit_ledger.get(candidate.code, UnitStatusRecord(candidate.code, candidate.title, candidate.hours, "DEFERRED_CAPACITY")).scheduling_history
                    history.append(defer_entry)
                    unit_ledger[candidate.code] = UnitStatusRecord(
                        unit_code=candidate.code,
                        title=candidate.title,
                        hours=candidate.hours,
                        status="DEFERRED_CAPACITY",
                        scheduling_history=history,
                        is_decomposed_parent=False,
                        parent_unit_code=candidate.parent_unit_code,  # LINEAGE PRESERVED
                        reason=f"Deferred from Semester {target_sem_num} ({accumulated_hours + candidate.hours:.1f}h > {sem_capacity_hours:.1f}h)."
                    )

            if not scheduled_any:
                break

        # Record blocking history for units that could not be considered due to unmet prerequisites
        for remaining in active_pool:
            if remaining.code not in deferred_in_current_sem and remaining.hours <= sem_capacity_hours:
                prereqs = local_prereq_graph.get(remaining.code, [])
                unmet_prereqs = [p for p in prereqs if p not in completed_or_mastered_codes]
                if len(unmet_prereqs) > 0:
                    block_entry = f"BLOCKED_SEM_{target_sem_num}_BY_{unmet_prereqs}"
                    history = unit_ledger.get(remaining.code, UnitStatusRecord(remaining.code, remaining.title, remaining.hours, "BLOCKED_BY_PREREQUISITE")).scheduling_history
                    history.append(block_entry)
                    unit_ledger[remaining.code] = UnitStatusRecord(
                        unit_code=remaining.code,
                        title=remaining.title,
                        hours=remaining.hours,
                        status="BLOCKED_BY_PREREQUISITE",
                        scheduling_history=history,
                        is_decomposed_parent=False,
                        parent_unit_code=remaining.parent_unit_code,  # LINEAGE PRESERVED
                        reason=f"Blocked in Semester {target_sem_num} due to unmet prerequisites: {unmet_prereqs}."
                    )

        rationale = generate_semester_rationale(
            program=program_code,
            semester_number=target_sem_num,
            units=sem_units,
            total_hours=accumulated_hours,
            capacity_hours=sem_capacity_hours
        )

        semester_plans.append(SemesterPlan(
            semester_number=target_sem_num,
            calendar_duration="6 Calendar Months",
            usable_study_weeks=usable_weeks_per_semester,
            capacity_hours=sem_capacity_hours,
            allocated_hours=round(accumulated_hours, 1),
            utilization_pct=round((accumulated_hours / sem_capacity_hours) * 100, 1) if sem_capacity_hours > 0 else 0.0,
            units=sem_units,
            rationale=rationale
        ))

    # Step 10: Final Terminal Status Assignment for Unscheduled Units
    for remaining in active_pool:
        # If it was already tagged as oversized indivisible, preserve that status
        if remaining.hours > sem_capacity_hours:
            continue

        prereqs = local_prereq_graph.get(remaining.code, [])
        unmet_prereqs = [p for p in prereqs if p not in completed_or_mastered_codes]

        history = unit_ledger.get(remaining.code, UnitStatusRecord(remaining.code, remaining.title, remaining.hours, "UNSCHEDULED_CAPACITY_DEFICIT")).scheduling_history
        if len(unmet_prereqs) > 0:
            status = "BLOCKED_BY_PREREQUISITE"
            history.append("FINAL_BLOCKED_BY_PREREQUISITE")
            reason = f"Unscheduled: Prerequisites not satisfied within runway: {unmet_prereqs}."
        else:
            status = "UNSCHEDULED_CAPACITY_DEFICIT"
            history.append("FINAL_CAPACITY_DEFICIT")
            reason = f"Unscheduled: Ready to learn, but available degree capacity ({total_remaining_capacity}h) was exhausted."

        unit_ledger[remaining.code] = UnitStatusRecord(
            unit_code=remaining.code,
            title=remaining.title,
            hours=remaining.hours,
            status=status,
            assigned_semester=None,
            scheduling_history=history,
            is_decomposed_parent=False,
            parent_unit_code=remaining.parent_unit_code,  # LINEAGE PRESERVED
            reason=reason
        )

    # Step 11: Execute Rigorous Ledger Reconciliation & Generate Audit Report
    audit_report = generate_roadmap_audit_report(
        domain_units=working_units,
        unit_ledger=unit_ledger,
        semester_plans=semester_plans,
        local_prereq_graph=local_prereq_graph,
        total_remaining_capacity=total_remaining_capacity,
        weekly_hours=weekly_hours
    )

    return RoadmapGenerationResult(
        semester_plans=semester_plans,
        unit_ledger=unit_ledger,
        audit_report=audit_report
    )


def generate_roadmap_audit_report(
    domain_units: list[CurriculumUnit],
    unit_ledger: dict[str, UnitStatusRecord],
    semester_plans: list[SemesterPlan],
    local_prereq_graph: dict[str, list[str]],
    total_remaining_capacity: float,
    weekly_hours: int,
) -> RoadmapAuditReport:
    """
    Exhaustive ledger reconciliation and mathematical audit engine.
    Asserts:
    1. Every original domain unit appears exactly once in accounting.
    2. Decomposed parent units are structural and never counted alongside children.
    3. Every active auditable unit has exactly ONE terminal status.
    4. Mastered, scheduled, and unscheduled hours form an exact partition of total curriculum hours.
    5. Unscheduled hours are partitioned into mutually exclusive shortfall categories.
    6. All semester capacity limits are respected.
    7. Orphaned, missing, or duplicated records raise LedgerReconciliationError.
    """
    # 1. Verify all original domain units exist in unit_ledger
    original_codes = [u.code for u in domain_units]
    for code in original_codes:
        if code not in unit_ledger:
            raise LedgerReconciliationError(f"Missing ledger record for original domain unit '{code}'.")

    # 2. Build the Auditable Accounting Set (Original unsplit units + Child sub-modules)
    auditable_records: list[UnitStatusRecord] = []
    parent_records: list[UnitStatusRecord] = []

    for record in unit_ledger.values():
        if record.is_decomposed_parent:
            if record.status != "SPLIT_INTO_MODULES":
                raise LedgerReconciliationError(f"Parent record '{record.unit_code}' has invalid status '{record.status}'.")
            parent_records.append(record)
        else:
            auditable_records.append(record)

    # Verify no duplicate unit codes in auditable records
    seen_auditable_codes = set()
    for r in auditable_records:
        if r.unit_code in seen_auditable_codes:
            raise LedgerReconciliationError(f"Duplicate auditable record found in ledger: '{r.unit_code}'.")
        seen_auditable_codes.add(r.unit_code)

    # 3. Verify Hour Conservation and Parent-Child Lineage
    for parent in parent_records:
        children = [r for r in auditable_records if r.parent_unit_code == parent.unit_code]
        if not children:
            raise LedgerReconciliationError(f"Orphaned parent record '{parent.unit_code}' has no children in ledger.")
        child_hours_sum = sum(c.hours for c in children)
        if abs(child_hours_sum - parent.hours) >= 1e-6:
            raise LedgerReconciliationError(
                f"Hour conservation failure for '{parent.unit_code}': parent={parent.hours}h != children={child_hours_sum}h."
            )

    # 4. Total Curriculum Hours from Original Domain Units
    total_curriculum_hours = sum(u.hours for u in domain_units)
    auditable_hours_sum = sum(r.hours for r in auditable_records)
    if abs(auditable_hours_sum - total_curriculum_hours) >= 1e-6:
        raise LedgerReconciliationError(
            f"Curriculum hour mismatch: Domain Blueprint={total_curriculum_hours}h != Auditable Ledger={auditable_hours_sum}h."
        )

    # 5. Partition Auditable Units into Mastered, Scheduled, and Unscheduled
    mastered_records = [r for r in auditable_records if r.status == "ALREADY_MASTERED"]
    scheduled_records = [r for r in auditable_records if r.status == "SCHEDULED"]

    unscheduled_records = [
        r for r in auditable_records 
        if r.status in ["UNSCHEDULED_EXCEEDS_SEMESTER_CAPACITY", "UNSCHEDULED_CAPACITY_DEFICIT", "BLOCKED_BY_PREREQUISITE"]
    ]

    total_classified = len(mastered_records) + len(scheduled_records) + len(unscheduled_records)
    if total_classified != len(auditable_records):
        unclassified = [r for r in auditable_records if r not in mastered_records + scheduled_records + unscheduled_records]
        raise LedgerReconciliationError(f"Unclassified or lingering transient units in ledger: {[r.unit_code for r in unclassified]}")

    mastered_hours = sum(r.hours for r in mastered_records)
    scheduled_hours = sum(r.hours for r in scheduled_records)
    unscheduled_curriculum_hours = sum(r.hours for r in unscheduled_records)

    # Exact Partition Assertion: Total Curriculum Hours == Mastered + Scheduled + Unscheduled
    if abs((mastered_hours + scheduled_hours + unscheduled_curriculum_hours) - total_curriculum_hours) >= 1e-6:
        raise LedgerReconciliationError("Partition failure: mastered + scheduled + unscheduled != total_curriculum_hours.")

    # 6. Disaggregate Unscheduled Hours into Mutually Exclusive Shortfall Categories
    oversized_records = [r for r in unscheduled_records if r.status == "UNSCHEDULED_EXCEEDS_SEMESTER_CAPACITY"]
    capacity_deficit_records = [r for r in unscheduled_records if r.status == "UNSCHEDULED_CAPACITY_DEFICIT"]
    blocked_records = [r for r in unscheduled_records if r.status == "BLOCKED_BY_PREREQUISITE"]

    if len(oversized_records) + len(capacity_deficit_records) + len(blocked_records) != len(unscheduled_records):
        raise LedgerReconciliationError("Shortfall partition failure: unscheduled records not disjointly partitioned.")

    oversized_unschedulable_hours = sum(r.hours for r in oversized_records)
    capacity_deficit_hours = sum(r.hours for r in capacity_deficit_records)
    prerequisite_blocked_hours = sum(r.hours for r in blocked_records)

    # Exact Shortfall Partition Assertion: Unscheduled == Oversized + Deficit + Blocked
    if abs((oversized_unschedulable_hours + capacity_deficit_hours + prerequisite_blocked_hours) - unscheduled_curriculum_hours) >= 1e-6:
        raise LedgerReconciliationError("Shortfall hours failure: oversized + deficit + blocked != unscheduled_curriculum_hours.")

    # 7. Comprehensive Semester Plan Verification & Bijective Mapping Check
    all_plan_unit_codes: list[str] = []

    for plan in semester_plans:
        # 7a. Verify per-semester hour summation: plan.allocated_hours == sum(u.hours)
        computed_plan_hours = sum(u.hours for u in plan.units)
        if abs(plan.allocated_hours - computed_plan_hours) >= 1e-6:
            raise LedgerReconciliationError(
                f"Semester {plan.semester_number} allocated_hours ({plan.allocated_hours}h) "
                f"does not match sum of its unit hours ({computed_plan_hours}h)."
            )

        # 7b. Verify utilization percentage calculation
        computed_utilization = (computed_plan_hours / plan.capacity_hours * 100.0) if plan.capacity_hours > 0 else 0.0
        if abs(plan.utilization_pct - round(computed_utilization, 1)) > 0.15:
            raise LedgerReconciliationError(
                f"Semester {plan.semester_number} utilization_pct ({plan.utilization_pct}%) "
                f"does not match computed utilization ({computed_utilization:.1f}%)."
            )

        for u in plan.units:
            # 7c. Ensure unit is not scheduled multiple times across plans
            if u.code in all_plan_unit_codes:
                raise LedgerReconciliationError(
                    f"Duplicate unit scheduling detected: Unit '{u.code}' is scheduled in multiple semester plans."
                )
            all_plan_unit_codes.append(u.code)

            # 7d. Verify unit presence in ledger
            if u.code not in unit_ledger:
                raise LedgerReconciliationError(
                    f"Unit '{u.code}' in Semester {plan.semester_number} plan does not exist in unit_ledger."
                )
            record = unit_ledger[u.code]

            # 7e. Verify unit status in ledger is SCHEDULED
            if record.status != "SCHEDULED":
                raise LedgerReconciliationError(
                    f"Unit '{u.code}' in Semester {plan.semester_number} plan has non-SCHEDULED status '{record.status}' in ledger."
                )

            # 7f. Verify assigned_semester matches plan semester number
            if record.assigned_semester != plan.semester_number:
                raise LedgerReconciliationError(
                    f"Unit '{u.code}' assigned_semester mismatch: ledger says {record.assigned_semester}, plan says {plan.semester_number}."
                )

            # 7g. Verify hours match between plan unit and ledger record
            if abs(record.hours - u.hours) >= 1e-6:
                raise LedgerReconciliationError(
                    f"Unit '{u.code}' hours mismatch: ledger says {record.hours}h, plan says {u.hours}h."
                )

    # 7h. Bijective correspondence assertion: scheduled ledger records == plan units
    scheduled_ledger_codes = {r.unit_code for r in scheduled_records}
    plan_unit_codes_set = set(all_plan_unit_codes)

    if plan_unit_codes_set != scheduled_ledger_codes:
        missing_from_plans = scheduled_ledger_codes - plan_unit_codes_set
        extra_in_plans = plan_unit_codes_set - scheduled_ledger_codes
        raise LedgerReconciliationError(
            f"Bijective reconciliation failure: scheduled in ledger but missing from plans: {missing_from_plans}; "
            f"in plans but not scheduled in ledger: {extra_in_plans}."
        )

    # 7i. Purity check: Verify NO non-scheduled units appear in any plan or have assigned_semester set
    for r in auditable_records:
        if r.status != "SCHEDULED":
            if r.unit_code in plan_unit_codes_set:
                raise LedgerReconciliationError(
                    f"Non-scheduled unit '{r.unit_code}' (status: '{r.status}') erroneously present in semester plans."
                )
            if r.assigned_semester is not None:
                raise LedgerReconciliationError(
                    f"Non-scheduled unit '{r.unit_code}' (status: '{r.status}') has non-None assigned_semester: {r.assigned_semester}."
                )

    # 7j. Global sum verification: total plan allocated hours == ledger scheduled hours
    plan_allocated_hours = sum(plan.allocated_hours for plan in semester_plans)
    if abs(plan_allocated_hours - scheduled_hours) >= 1e-6:
        raise LedgerReconciliationError(f"Semester plan hours ({plan_allocated_hours}h) != Ledger scheduled hours ({scheduled_hours}h).")

    # 8. Verify Capacity Non-Exceedance for Every Semester
    capacity_violations = 0
    for plan in semester_plans:
        if plan.allocated_hours > plan.capacity_hours:
            capacity_violations += 1

    # 9. Verify Prerequisite Inversions (Topological DAG Check)
    parent_to_terminal: dict[str, str] = {}
    for parent in parent_records:
        children = [r for r in auditable_records if r.parent_unit_code == parent.unit_code]
        if children:
            parent_to_terminal[parent.unit_code] = children[-1].unit_code

    prereq_inversions = count_prerequisite_inversions(
        semester_plans=semester_plans,
        prerequisite_graph=local_prereq_graph,
        verified_mastered_codes={r.unit_code for r in mastered_records},
        parent_to_terminal_map=parent_to_terminal
    )

    # 10. Determine Robust Completion Status and Shortfall Categories
    shortfall_categories: list[Literal["CAPACITY_DEFICIT", "PREREQUISITE_BLOCKED", "OVERSIZED_UNSCHEDULABLE"]] = []
    if capacity_deficit_hours > 0:
        shortfall_categories.append("CAPACITY_DEFICIT")
    if prerequisite_blocked_hours > 0:
        shortfall_categories.append("PREREQUISITE_BLOCKED")
    if oversized_unschedulable_hours > 0:
        shortfall_categories.append("OVERSIZED_UNSCHEDULABLE")

    if unscheduled_curriculum_hours == 0.0 and len(unscheduled_records) == 0:
        completion_status = "FULL"
        completion_pct = 100.0
    else:
        completion_status = "PARTIAL"
        completion_pct = round(((mastered_hours + scheduled_hours) / total_curriculum_hours) * 100, 2)

    # 11. Actionable Recommendations
    recommendations = []
    if "CAPACITY_DEFICIT" in shortfall_categories:
        extra_weekly = math.ceil(capacity_deficit_hours / (len(semester_plans) * 18)) if len(semester_plans) > 0 else 0
        recommendations.append(f"Capacity deficit of {capacity_deficit_hours:.1f}h. Consider increasing weekly study commitment by +{extra_weekly}h/wk.")
    if "OVERSIZED_UNSCHEDULABLE" in shortfall_categories:
        recommendations.append(f"{len(oversized_records)} oversized indivisible unit(s) exceed semester capacity. Increase weekly hours or subdivide topics.")
    if "PREREQUISITE_BLOCKED" in shortfall_categories:
        recommendations.append(f"{len(blocked_records)} downstream unit(s) were blocked by incomplete prerequisites within degree runway.")

    return RoadmapAuditReport(
        total_curriculum_units=len(auditable_records),
        total_curriculum_hours=total_curriculum_hours,
        mastered_units_count=len(mastered_records),
        mastered_hours_saved=mastered_hours,
        scheduled_units_count=len(scheduled_records),
        scheduled_hours=scheduled_hours,
        unscheduled_units_count=len(unscheduled_records),
        unscheduled_curriculum_hours=unscheduled_curriculum_hours,
        capacity_deficit_hours=capacity_deficit_hours,
        prerequisite_blocked_hours=prerequisite_blocked_hours,
        oversized_unschedulable_hours=oversized_unschedulable_hours,
        total_available_capacity=total_remaining_capacity,
        completion_status=completion_status,
        shortfall_categories=shortfall_categories,
        completion_percentage=completion_pct,
        prerequisite_inversions_count=prereq_inversions,
        capacity_violations_count=capacity_violations,
        validation_passed=(capacity_violations == 0 and prereq_inversions == 0),
        actionable_recommendations=recommendations
    )
