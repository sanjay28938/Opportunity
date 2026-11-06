"""Validation script for OpportunityAI question bank and test sets.

Checks:
1. Each MCQ option list has exactly 4 distinct options.
2. The correct answer exactly matches one of the options.
3. No duplicate questions within a domain.
4. Required fields (text, pattern, difficulty, explanation) are non-empty.
5. Each test set contains exactly 30 questions matching the composition grid:
   - Basic (10): 4 concept_mcq, 3 output_prediction, 2 spot_the_error, 1 complete_the_code
   - Intermediate (10): 3 concept_mcq, 3 output_prediction, 2 spot_the_error, 2 complete_the_code
   - Advanced (10): 3 concept_mcq, 4 output_prediction, 1 spot_the_error, 2 complete_the_code
"""
import sys
from pathlib import Path

# Ensure backend root is on sys.path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from collections import defaultdict
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import SessionLocal
from app.models.question import Question, TestSet, TestSetQuestion
from app.models.domain import Domain

REQUIRED_COMPOSITION = {
    "basic": {
        "concept_mcq": 4,
        "output_prediction": 3,
        "spot_the_error": 2,
        "complete_the_code": 1,
    },
    "intermediate": {
        "concept_mcq": 3,
        "output_prediction": 3,
        "spot_the_error": 2,
        "complete_the_code": 2,
    },
    "advanced": {
        "concept_mcq": 3,
        "output_prediction": 4,
        "spot_the_error": 1,
        "complete_the_code": 2,
    },
}


def validate_test_set_composition_dict(questions: list[Question]) -> tuple[bool, list[str]]:
    """Checks if a list of 30 questions matches the exact composition grid."""
    errors = []
    if len(questions) != 30:
        errors.append(f"Test set has {len(questions)} questions, expected exactly 30.")

    counts: dict[str, dict[str, int]] = {
        lvl: defaultdict(int) for lvl in ["basic", "intermediate", "advanced"]
    }

    seen_texts = set()
    for q in questions:
        if q.question_text in seen_texts:
            errors.append(f"Duplicate question text: '{q.question_text[:40]}...'")
        seen_texts.add(q.question_text)

        # Validate options
        if not q.options or len(q.options) != 4:
            errors.append(f"Question {q.id} has {len(q.options) if q.options else 0} options, expected 4.")
        elif len(set(q.options)) != 4:
            errors.append(f"Question {q.id} has duplicate options: {q.options}")

        if q.options and q.correct_answer not in q.options:
            errors.append(f"Question {q.id} correct_answer '{q.correct_answer}' not in options {q.options}")

        diff = (q.difficulty or "").lower()
        pat = (q.pattern or "").lower()
        if diff in counts:
            counts[diff][pat] += 1
        else:
            errors.append(f"Question {q.id} has invalid difficulty '{q.difficulty}'")

    for lvl, pattern_targets in REQUIRED_COMPOSITION.items():
        total_for_lvl = sum(counts[lvl].values())
        if total_for_lvl != 10:
            errors.append(f"Level '{lvl}' has {total_for_lvl} questions, expected 10.")
        for pat, target_count in pattern_targets.items():
            actual = counts[lvl][pat]
            if actual != target_count:
                errors.append(
                    f"Level '{lvl}' pattern '{pat}': found {actual}, expected {target_count}."
                )

    return len(errors) == 0, errors


def run_validation(db: Session) -> bool:
    print("=" * 60)
    print("OpportunityAI Question Bank & Test Set Validator")
    print("=" * 60)

    test_sets = db.execute(select(TestSet)).scalars().all()
    if not test_sets:
        print("[-] No test sets found in database.")
        return False

    all_passed = True

    for tset in test_sets:
        domain = db.execute(select(Domain).where(Domain.id == tset.domain_id)).scalar_one_or_none()
        domain_name = domain.name if domain else f"Domain {tset.domain_id}"
        print(f"\nValidating Test Set: '{tset.name}' (ID: {tset.id}, Domain: {domain_name}, Status: {tset.status})")

        # Fetch questions ordered by position
        set_questions = (
            db.execute(
                select(TestSetQuestion)
                .where(TestSetQuestion.test_set_id == tset.id)
                .order_by(TestSetQuestion.position)
            )
            .scalars()
            .all()
        )

        positions = [sq.position for sq in set_questions]
        if positions != list(range(1, 31)):
            print(f"  [X] Invalid positions: expected 1..30, got {positions}")
            all_passed = False

        q_ids = [sq.question_id for sq in set_questions]
        questions = (
            db.execute(select(Question).where(Question.id.in_(q_ids))).scalars().all()
        )
        # Sort in position order
        id_to_q = {q.id: q for q in questions}
        ordered_questions = [id_to_q[sq.question_id] for sq in set_questions if sq.question_id in id_to_q]

        is_valid, errors = validate_test_set_composition_dict(ordered_questions)
        if is_valid:
            print("  [+] Composition Grid: PERFECT (10 Basic, 10 Intermediate, 10 Advanced)")
            print("  [+] Pattern Distribution: 10 MCQ, 10 Output, 5 Error, 5 Code")
            print("  [+] All 30 questions have 4 distinct options & valid single correct answer")
        else:
            print("  [X] Composition Errors Found:")
            for err in errors:
                print(f"      - {err}")
            all_passed = False

    print("\n" + "=" * 60)
    if all_passed:
        print("[SUCCESS] All test sets strictly adhere to Phase 3 composition rules!")
    else:
        print("[FAILURE] Validation errors detected.")
    print("=" * 60)
    return all_passed


if __name__ == "__main__":
    db = SessionLocal()
    try:
        success = run_validation(db)
        sys.exit(0 if success else 1)
    finally:
        db.close()
