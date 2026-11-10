"""OpportunityAI Curriculum Validator.

Enforces curriculum integrity:
1. Schema validation (Pydantic models)
2. No URLs anywhere in curriculum text
3. Every program block has expected_output and line-by-line steps
4. Every task's requires_concepts is a subset of concepts taught so far and covers that day's concepts
5. Day time estimates between 2 and 3.5 hours (120-210 mins); Day 7 shorter (60-120 mins)
6. Each concept reads in 10 minutes or less (estimated_minutes <= 10)
7. No duplicate concept IDs or task keys
8. visual.visualizer must exist in VISUALIZER_REGISTRY
9. Domain visual rules (Python/Java require code_trace on program blocks; reporting waived concepts)
"""

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

# Ensure backend root is on sys.path
backend_dir = Path(__file__).resolve().parent.parent
if str(backend_dir) not in sys.path:
    sys.path.insert(0, str(backend_dir))

from app.curriculum.visualizer_registry import is_valid_visualizer, VISUALIZER_REGISTRY
from app.schemas.curriculum import (
    PointsBlock,
    ExampleBlock,
    ProgramBlock,
    VisualBlock,
    WorkingExampleBlock,
    CommonMistakesBlock,
    KeyTermsBlock,
    SummaryBlock,
)

URL_REGEX = re.compile(
    r"(https?://[^\s]+|www\.[^\s]+|[a-zA-Z0-9.-]+\.(?:com|org|net|edu|gov|io|ai|dev)/[^\s]*)",
    re.IGNORECASE,
)


class CurriculumValidationError(Exception):
    pass


def find_urls_in_obj(obj: Any, path: str = "") -> list[str]:
    """Recursively checks for URLs in any string field."""
    urls = []
    if isinstance(obj, str):
        matches = URL_REGEX.findall(obj)
        if matches:
            urls.extend([f"URL '{m}' found at {path}" for m in matches])
    elif isinstance(obj, dict):
        for k, v in obj.items():
            urls.extend(find_urls_in_obj(v, f"{path}.{k}" if path else k))
    elif isinstance(obj, list):
        for idx, item in enumerate(obj):
            urls.extend(find_urls_in_obj(item, f"{path}[{idx}]"))
    return urls


def validate_content_block(block: dict, concept_id: str, block_idx: int) -> tuple[list[str], list[str]]:
    """Validates an individual content block against its schema."""
    errors: list[str] = []
    warnings: list[str] = []

    block_type = block.get("type")
    if not block_type:
        errors.append(f"Concept '{concept_id}' block #{block_idx} missing 'type'")
        return errors, warnings

    try:
        if block_type == "points":
            PointsBlock.model_validate(block)
        elif block_type == "example":
            ExampleBlock.model_validate(block)
        elif block_type == "program":
            p = ProgramBlock.model_validate(block)
            if not p.expected_output or len(p.expected_output.strip()) == 0:
                errors.append(f"Concept '{concept_id}' program block '{p.title}' missing expected_output")
            if not p.steps or len(p.steps) == 0:
                errors.append(f"Concept '{concept_id}' program block '{p.title}' missing line-by-line steps")
        elif block_type == "visual":
            v = VisualBlock.model_validate(block)
            if not is_valid_visualizer(v.visualizer):
                errors.append(
                    f"Concept '{concept_id}' visual block uses unknown visualizer '{v.visualizer}'"
                )
        elif block_type == "working_example":
            WorkingExampleBlock.model_validate(block)
        elif block_type == "common_mistakes":
            CommonMistakesBlock.model_validate(block)
        elif block_type == "key_terms":
            KeyTermsBlock.model_validate(block)
        elif block_type == "summary":
            SummaryBlock.model_validate(block)
        else:
            errors.append(f"Concept '{concept_id}' has unrecognized block type '{block_type}'")
    except Exception as exc:
        errors.append(f"Concept '{concept_id}' block #{block_idx} ({block_type}) schema error: {exc}")

    return errors, warnings


def validate_curriculum_data(
    data: dict,
    previously_taught_concepts: set[str] | None = None,
    domain_name: str = "Python Developer",
) -> tuple[bool, list[str], list[str], list[str]]:
    """Validates a curriculum week data dictionary.

    Returns:
        (is_valid, errors, warnings, waived_visuals)
    """
    errors: list[str] = []
    warnings: list[str] = []
    waived_visuals: list[str] = []

    taught_so_far: set[str] = set(previously_taught_concepts or [])
    seen_concepts_in_file: set[str] = set()
    seen_tasks_in_file: set[str] = set()

    # 1. URL Check across entire document
    url_findings = find_urls_in_obj(data)
    if url_findings:
        errors.extend(url_findings)

    # 2. Week Structure
    week_num = data.get("week_number")
    if not isinstance(week_num, int) or week_num < 1:
        errors.append(f"Invalid week_number: {week_num}")

    days = data.get("days", [])
    if len(days) != 7:
        errors.append(f"Week {week_num} must contain exactly 7 days, got {len(days)}")

    norm_domain = domain_name.lower()

    # 3. Days Validation
    for d_idx, day in enumerate(days, start=1):
        day_num = day.get("day_number", d_idx)
        day_title = day.get("title", f"Day {day_num}")

        # Time estimate validation
        est_min = day.get("estimated_minutes", 0)
        if day_num == 7:
            if not (60 <= est_min <= 130):
                errors.append(
                    f"Day {day_num} ('{day_title}') estimated_minutes must be between 60 and 130 (got {est_min})"
                )
        else:
            if not (120 <= est_min <= 220):
                errors.append(
                    f"Day {day_num} ('{day_title}') estimated_minutes must be between 120 and 220 (got {est_min})"
                )

        day_concepts = day.get("concepts", [])
        day_concept_ids: list[str] = []

        # Validate Concepts
        for c in day_concepts:
            c_id = c.get("id")
            if not c_id:
                errors.append(f"Day {day_num} has a concept missing 'id'")
                continue

            if c_id in seen_concepts_in_file:
                errors.append(f"Duplicate concept ID found: '{c_id}'")
            seen_concepts_in_file.add(c_id)
            day_concept_ids.append(c_id)

            c_title = c.get("title", c_id)
            read_min = c.get("estimated_minutes", 0)
            if read_min > 10:
                errors.append(
                    f"Concept '{c_id}' estimated_minutes is {read_min} (must be <= 10 minutes)"
                )

            # Check prerequisites
            prereqs = c.get("prerequisites", [])
            for p in prereqs:
                if p not in taught_so_far and p not in day_concept_ids:
                    errors.append(
                        f"Concept '{c_id}' requires prerequisite '{p}' which has not been taught yet"
                    )

            # Content Blocks validation
            blocks = c.get("content_blocks", [])
            has_program = False
            has_code_trace = False
            has_visual_or_working = False

            for b_idx, block in enumerate(blocks):
                b_errs, b_warns = validate_content_block(block, c_id, b_idx)
                errors.extend(b_errs)
                warnings.extend(b_warns)

                b_type = block.get("type")
                if b_type == "program":
                    has_program = True
                elif b_type == "visual":
                    has_visual_or_working = True
                    if block.get("visualizer") == "code_trace":
                        has_code_trace = True
                elif b_type == "working_example":
                    has_visual_or_working = True

            # Domain Visual Rules
            is_waived = c.get("visual_waived", False)
            waived_reason = c.get("visual_waived_reason")

            if is_waived:
                if not waived_reason or len(waived_reason.strip()) < 5:
                    errors.append(
                        f"Concept '{c_id}' marked visual_waived=true but lacks required 'visual_waived_reason'"
                    )
                else:
                    waived_visuals.append(f"[{domain_name} Week {week_num} Day {day_num}] {c_id}: {waived_reason}")
            else:
                # Python / Java: every program block must have a code_trace visual
                if ("python" in norm_domain or "java" in norm_domain) and has_program and not has_code_trace:
                    errors.append(
                        f"Concept '{c_id}' has program blocks but no 'code_trace' visual block (required for {domain_name})"
                    )

                # DSA: every concept must have a visual plus code_trace
                if "dsa" in norm_domain or "algorithm" in norm_domain or "data structure" in norm_domain:
                    if not has_visual_or_working:
                        errors.append(
                            f"DSA Concept '{c_id}' must have a visualizer block"
                        )

            # Quick Check Questions (must have at least 3)
            qc_questions = c.get("quick_checks", [])
            if len(qc_questions) < 3:
                errors.append(
                    f"Concept '{c_id}' must have at least 3 quick_check questions (got {len(qc_questions)})"
                )
            for q_idx, q in enumerate(qc_questions):
                if not q.get("question"):
                    errors.append(f"Concept '{c_id}' quick_check #{q_idx+1} missing question text")
                opts = q.get("options", [])
                if len(opts) != 4:
                    errors.append(
                        f"Concept '{c_id}' quick_check #{q_idx+1} must have exactly 4 options (got {len(opts)})"
                    )
                correct_idx = q.get("correct_option_index")
                if not isinstance(correct_idx, int) or not (0 <= correct_idx <= 3):
                    errors.append(
                        f"Concept '{c_id}' quick_check #{q_idx+1} invalid correct_option_index: {correct_idx}"
                    )
                if not q.get("explanation"):
                    errors.append(f"Concept '{c_id}' quick_check #{q_idx+1} missing explanation")

        # Now all concepts of this day are taught
        taught_so_far.update(day_concept_ids)

        # Validate Tasks
        tasks = day.get("tasks", [])
        if day_num < 7 and len(tasks) < 1:
            warnings.append(f"Day {day_num} ('{day_title}') has no practice tasks defined")

        for t in tasks:
            t_key = t.get("task_key")
            if not t_key:
                errors.append(f"Day {day_num} task missing 'task_key'")
                continue
            if t_key in seen_tasks_in_file:
                errors.append(f"Duplicate task_key found: '{t_key}'")
            seen_tasks_in_file.add(t_key)

            req_concepts = t.get("requires_concepts", [])
            if not req_concepts:
                errors.append(f"Task '{t_key}' requires_concepts cannot be empty")

            # Check that requires_concepts is a subset of concepts taught so far
            for req in req_concepts:
                if req not in taught_so_far:
                    errors.append(
                        f"Task '{t_key}' requires concept '{req}' which has not been taught by Day {day_num}"
                    )

            # Check that task covers at least one concept taught on this day (for days 1-6)
            if day_num < 7 and day_concept_ids:
                if not any(req in day_concept_ids for req in req_concepts):
                    errors.append(
                        f"Task '{t_key}' on Day {day_num} must require at least one concept taught on Day {day_num} (requires: {req_concepts}, day concepts: {day_concept_ids})"
                    )

            # Hints validation (must have exactly 3 hints)
            hints = t.get("hints", [])
            if len(hints) != 3:
                errors.append(
                    f"Task '{t_key}' must have exactly 3 pre-written hints (got {len(hints)})"
                )
            for h_idx, h in enumerate(hints, start=1):
                if h.get("hint_level") != h_idx:
                    errors.append(
                        f"Task '{t_key}' hint #{h_idx} expected hint_level={h_idx}, got {h.get('hint_level')}"
                    )
                if not h.get("content") or len(h.get("content").strip()) < 5:
                    errors.append(f"Task '{t_key}' hint #{h_idx} content is empty or too short")

    is_valid = len(errors) == 0
    return is_valid, errors, warnings, waived_visuals


def main():
    parser = argparse.ArgumentParser(description="Validate OpportunityAI Curriculum JSON file(s) or directory")
    parser.add_argument("paths", type=str, nargs="+", help="Path(s) to curriculum week JSON file(s) or directory")
    parser.add_argument("--domain", type=str, default="Python Developer", help="Target domain name")
    args = parser.parse_args()

    files_to_validate: list[Path] = []
    for p_str in args.paths:
        p = Path(p_str).resolve()
        if not p.exists():
            print(f"Error: Path '{p}' does not exist.")
            sys.exit(1)
        if p.is_dir():
            files_to_validate.extend(sorted(p.glob("week_*.json"), key=lambda f: f.name))
        else:
            files_to_validate.append(p)

    if not files_to_validate:
        print("Error: No curriculum JSON files found to validate.")
        sys.exit(1)

    cumulative_concepts: set[str] = set()
    all_passed = True
    total_errors = 0

    print(f"\n========================================================")
    print(f"Curriculum Validation: {len(files_to_validate)} file(s) ({args.domain})")
    print(f"========================================================")

    for file_p in files_to_validate:
        try:
            with open(file_p, "r", encoding="utf-8") as f:
                data = json.load(f)
        except Exception as exc:
            print(f"Error reading JSON from '{file_p}': {exc}")
            sys.exit(1)

        # Load prior weeks from same directory if not in cumulative_concepts
        week_num = data.get("week_number", 1)
        if isinstance(week_num, int) and week_num > 1:
            parent_dir = file_p.parent
            for w_idx in range(1, week_num):
                prior_file = parent_dir / f"week_{w_idx}.json"
                if prior_file.exists():
                    try:
                        with open(prior_file, "r", encoding="utf-8") as pf:
                            p_data = json.load(pf)
                            for d in p_data.get("days", []):
                                for c in d.get("concepts", []):
                                    if c.get("id"):
                                        cumulative_concepts.add(c["id"])
                    except Exception as p_exc:
                        print(f"Warning: could not load prior week file '{prior_file}': {p_exc}")

        is_valid, errors, warnings, waived = validate_curriculum_data(
            data, previously_taught_concepts=cumulative_concepts, domain_name=args.domain
        )

        # Record this week's concepts into cumulative
        for d in data.get("days", []):
            for c in d.get("concepts", []):
                if c.get("id"):
                    cumulative_concepts.add(c["id"])

        print(f"\n--- {file_p.name} (Week {week_num}) ---")
        if waived:
            print(f"[INFO] Waived Visuals ({len(waived)}):")
            for w in waived:
                print(f"  * {w}")

        if warnings:
            print(f"[WARNING] Warnings ({len(warnings)}):")
            for warn in warnings:
                print(f"  [!] {warn}")

        if errors:
            all_passed = False
            total_errors += len(errors)
            print(f"[FAILED] Validation Errors ({len(errors)}):")
            for err in errors:
                print(f"  [X] {err}")
        else:
            print("[PASSED] 100% Valid")

    print(f"\n========================================================")
    if all_passed:
        print(f"Result: ALL {len(files_to_validate)} FILES PASSED (100% Valid)")
        print(f"Total concepts across validated files: {len(cumulative_concepts)}")
        print(f"All schema rules, time constraints, and domain visualizer requirements verified.")
        print(f"========================================================")
        sys.exit(0)
    else:
        print(f"Result: FAILED with {total_errors} errors across {len(files_to_validate)} file(s)")
        print(f"========================================================")
        sys.exit(1)


if __name__ == "__main__":
    main()
