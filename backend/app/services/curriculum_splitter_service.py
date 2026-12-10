"""Curriculum Splitter Service for BCA and MCA Multi-Semester Engine.

Deterministic, plain-code splitting engine. No AI calls.
Splits curriculum units into semester-based sets (26 weeks each) based on
Program, Year of Study, and optional College-specific configurations.
"""

from datetime import datetime, timezone
from typing import Any, Iterable
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.college import College
from app.models.curriculum_engine import (
    CollegeProgramSetting,
    CurriculumUnit,
    Program,
    StudentPath,
    StudentPathSet,
)

TIER_MAP = {
    "core": "essential",
    "essential": "essential",
    "extended": "standard",
    "standard": "standard",
    "advanced": "deep",
    "deep": "deep",
}

# Standard defaults if no college-specific override is set:
# BCA Year 1: 4 sets, all tiers (essential, standard, deep)
# BCA Year 2: 3 sets, essential + standard
# BCA Year 3: 2 sets, essential only
# MCA Year 1: 3 sets, essential + standard
# MCA Year 2: 2 sets, essential only
DEFAULT_PROGRAM_SETTINGS: dict[str, dict[str, dict[str, Any]]] = {
    "BCA": {
        "1": {"set_count": 4, "tiers": ["essential", "standard", "deep"]},
        "2": {"set_count": 3, "tiers": ["essential", "standard"]},
        "3": {"set_count": 2, "tiers": ["essential"]},
    },
    "MCA": {
        "1": {"set_count": 3, "tiers": ["essential", "standard"]},
        "2": {"set_count": 2, "tiers": ["essential"]},
    },
}


def normalize_tier(tier_str: str) -> str:
    """Normalize tier name to essential, standard, or deep."""
    cleaned = (tier_str or "").strip().lower()
    return TIER_MAP.get(cleaned, cleaned)


def get_program_year_settings(
    db: Session,
    college_id: int | None,
    program_code: str,
    year_of_study: int,
) -> tuple[int, list[str]]:
    """Resolve set_count and allowed_tiers for a student based on college, program, and year."""
    p_code = (program_code or "").strip().upper()
    yr_str = str(year_of_study)

    # 1. Check CollegeProgramSetting if college_id is provided
    if college_id is not None:
        program = db.execute(
            select(Program).where(Program.code == p_code)
        ).scalar_one_or_none()

        if program:
            setting = db.execute(
                select(CollegeProgramSetting).where(
                    CollegeProgramSetting.college_id == college_id,
                    CollegeProgramSetting.program_id == program.id,
                )
            ).scalar_one_or_none()

            if setting:
                years_to_sets = setting.years_to_sets or {}
                tiers_by_year = setting.tiers_by_year or {}
                if yr_str in years_to_sets:
                    set_count = int(years_to_sets[yr_str])
                    tiers = [normalize_tier(t) for t in tiers_by_year.get(yr_str, ["essential"])]
                    return set_count, tiers

    # 2. Use standard defaults for BCA / MCA
    program_defaults = DEFAULT_PROGRAM_SETTINGS.get(p_code)
    if program_defaults and yr_str in program_defaults:
        cfg = program_defaults[yr_str]
        return cfg["set_count"], list(cfg["tiers"])

    # 3. Fallback: check legacy colleges.years_to_sets column if available
    if college_id is not None:
        college = db.execute(
            select(College).where(College.id == college_id)
        ).scalar_one_or_none()
        if college and college.years_to_sets and isinstance(college.years_to_sets, dict):
            if yr_str in college.years_to_sets:
                set_count = int(college.years_to_sets[yr_str])
                default_tiers = (
                    DEFAULT_PROGRAM_SETTINGS.get(p_code, {})
                    .get(yr_str, {})
                    .get("tiers", ["essential"])
                )
                return set_count, default_tiers

    # 4. Safe universal fallback
    return 2, ["essential"]


def _get_unit_prop(u: Any, prop: str, default: Any = None) -> Any:
    """Helper to extract property from CurriculumUnit object or dictionary."""
    if isinstance(u, dict):
        return u.get(prop, default)
    return getattr(u, prop, default)


def split_units_into_sets(
    units: list[Any],
    set_count: int,
    allowed_tiers: list[str] | None = None,
    mastered_unit_codes: Iterable[str] | None = None,
) -> list[dict[str, Any]]:
    """Deterministically partition curriculum units across sets.

    Constraints:
    - Never split a unit.
    - Guarantee no empty sets when unit count >= set_count.
    - If unit count < set_count, place 1 unit per set until units run out.
    - Skip mastered units.
    - Filter by allowed tiers.
    - Target hours per set = total_hours / set_count.
    - Snap split boundaries to nearest target multiple.
    - If a candidate boundary ends right after a project unit (is_project=True)
      and is within 15 hours of the target multiple, strongly prefer it.
    - weekly_hours = round(set_hours / 26.0, 2).
    """
    if set_count <= 0:
        return []

    # Prepare normalized filter sets
    norm_tiers = (
        {normalize_tier(t) for t in allowed_tiers}
        if allowed_tiers is not None
        else {"essential", "standard", "deep"}
    )
    mastered_set = (
        {str(c).strip().upper() for c in mastered_unit_codes}
        if mastered_unit_codes
        else set()
    )

    # Filter units
    filtered_units: list[Any] = []
    for u in units:
        code = str(_get_unit_prop(u, "code", "")).strip().upper()
        tier = normalize_tier(str(_get_unit_prop(u, "tier", "essential")))

        if tier not in norm_tiers:
            continue
        if code in mastered_set:
            continue
        filtered_units.append(u)

    n_units = len(filtered_units)

    # Edge Case 1: No units after filtering
    if n_units == 0:
        return [
            {
                "set_number": i + 1,
                "units": [],
                "unit_ids": [],
                "unit_codes": [],
                "hours": 0.0,
                "weekly_hours": 0.0,
            }
            for i in range(set_count)
        ]

    # Edge Case 2: Fewer units than sets
    if n_units <= set_count:
        result = []
        for i in range(set_count):
            if i < n_units:
                u = filtered_units[i]
                u_hours = float(_get_unit_prop(u, "hours", 0.0))
                u_id = _get_unit_prop(u, "id", None)
                u_code = _get_unit_prop(u, "code", "")
                result.append(
                    {
                        "set_number": i + 1,
                        "units": [u],
                        "unit_ids": [u_id] if u_id is not None else [],
                        "unit_codes": [u_code] if u_code else [],
                        "hours": round(u_hours, 2),
                        "weekly_hours": round(u_hours / 26.0, 2),
                    }
                )
            else:
                result.append(
                    {
                        "set_number": i + 1,
                        "units": [],
                        "unit_ids": [],
                        "unit_codes": [],
                        "hours": 0.0,
                        "weekly_hours": 0.0,
                    }
                )
        return result

    # Standard Case: n_units > set_count
    total_hours = sum(float(_get_unit_prop(u, "hours", 0.0)) for u in filtered_units)
    target_per_set = total_hours / set_count

    # Precalculate cumulative hours: cum_hours[j] = sum of units[0 ... j-1]
    cum_hours = [0.0] * (n_units + 1)
    for idx, u in enumerate(filtered_units):
        cum_hours[idx + 1] = cum_hours[idx] + float(_get_unit_prop(u, "hours", 0.0))

    # Determine cut points c_1, c_2, ..., c_{set_count - 1}
    # where set k consists of filtered_units[c_{k-1} : c_k] with c_0 = 0 and c_S = n_units
    cut_points = [0]
    last_cut = 0

    for k in range(1, set_count):
        target_cum = k * target_per_set

        # Candidate indices j must leave at least 1 unit for each remaining set
        # c_{k-1} + 1 <= j <= n_units - (set_count - k)
        min_j = last_cut + 1
        max_j = n_units - (set_count - k)

        candidates = list(range(min_j, max_j + 1))

        # Check for project unit boundaries within 15 hours of target_cum
        # A split at candidate j means unit j-1 is the last unit of this set
        project_candidates = []
        for j in candidates:
            prev_unit = filtered_units[j - 1]
            is_proj = bool(_get_unit_prop(prev_unit, "is_project", False))
            dist = abs(cum_hours[j] - target_cum)
            if is_proj and dist <= 15.0:
                project_candidates.append((dist, j))

        if project_candidates:
            # Pick project boundary closest to target
            project_candidates.sort(key=lambda x: x[0])
            best_j = project_candidates[0][1]
        else:
            # Pick non-project boundary closest to target
            all_candidates = [(abs(cum_hours[j] - target_cum), j) for j in candidates]
            all_candidates.sort(key=lambda x: x[0])
            best_j = all_candidates[0][1]

        cut_points.append(best_j)
        last_cut = best_j

    cut_points.append(n_units)

    # Build result sets
    sets_result = []
    for i in range(set_count):
        start_idx = cut_points[i]
        end_idx = cut_points[i + 1]
        set_slice = filtered_units[start_idx:end_idx]
        set_hours = sum(float(_get_unit_prop(u, "hours", 0.0)) for u in set_slice)
        weekly_hours = round(set_hours / 26.0, 2)

        set_ids = [
            _get_unit_prop(u, "id", None)
            for u in set_slice
            if _get_unit_prop(u, "id", None) is not None
        ]
        set_codes = [_get_unit_prop(u, "code", "") for u in set_slice]

        sets_result.append(
            {
                "set_number": i + 1,
                "units": set_slice,
                "unit_ids": set_ids,
                "unit_codes": set_codes,
                "hours": round(set_hours, 2),
                "weekly_hours": weekly_hours,
            }
        )

    return sets_result


def generate_student_path(
    db: Session,
    student_id: int,
    domain_id: int,
    program_code: str,
    year_of_study: int,
    college_id: int | None = None,
    mastered_unit_codes: Iterable[str] | None = None,
) -> StudentPath:
    """Create or update a student's multi-semester learning path."""
    p_code = (program_code or "").strip().upper()
    program = db.execute(
        select(Program).where(Program.code == p_code)
    ).scalar_one_or_none()

    if not program:
        raise ValueError(f"Program '{program_code}' is not recognized.")

    set_count, tiers = get_program_year_settings(db, college_id, p_code, year_of_study)

    # Fetch domain units in curriculum order
    units = db.execute(
        select(CurriculumUnit)
        .where(CurriculumUnit.domain_id == domain_id)
        .order_by(CurriculumUnit.order_index)
    ).scalars().all()

    # Sort explicitly by order_index
    units = sorted(units, key=lambda u: u.order_index)

    sets_data = split_units_into_sets(
        units=units,
        set_count=set_count,
        allowed_tiers=tiers,
        mastered_unit_codes=mastered_unit_codes,
    )

    # Archive any other active paths for this student in different domains
    other_active_paths = db.execute(
        select(StudentPath).where(
            StudentPath.student_id == student_id,
            StudentPath.domain_id != domain_id,
            StudentPath.status == "active",
        )
    ).scalars().all()
    for o_path in other_active_paths:
        o_path.status = "archived"
        o_path.updated_at = datetime.now(timezone.utc)

    # Check for existing active path in this domain
    existing_path = db.execute(
        select(StudentPath).where(
            StudentPath.student_id == student_id,
            StudentPath.domain_id == domain_id,
            StudentPath.status == "active",
        )
    ).scalar_one_or_none()


    if existing_path:
        existing_path.program_id = program.id
        existing_path.year_at_start = year_of_study
        existing_path.set_count = set_count
        existing_path.tiers = tiers
        path = existing_path

        # Clear old sets and regenerate
        for old_set in path.path_sets:
            db.delete(old_set)
        db.flush()
    else:
        path = StudentPath(
            student_id=student_id,
            domain_id=domain_id,
            program_id=program.id,
            year_at_start=year_of_study,
            set_count=set_count,
            tiers=tiers,
            status="active",
        )
        db.add(path)
        db.flush()

    for s_info in sets_data:
        s_obj = StudentPathSet(
            path_id=path.id,
            set_number=s_info["set_number"],
            unit_ids=s_info["unit_ids"],
            hours=s_info["hours"],
            weekly_hours=s_info["weekly_hours"],
            status="unlocked" if s_info["set_number"] == 1 else "locked",
        )
        db.add(s_obj)

    db.commit()
    db.refresh(path)
    return path
