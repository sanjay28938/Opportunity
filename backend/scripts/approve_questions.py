"""Script to review and approve questions in the OpportunityAI question bank.

Usage:
    python scripts/approve_questions.py --all
    python scripts/approve_questions.py --domain <domain_id>
    python scripts/approve_questions.py --set <test_set_id>
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from sqlalchemy import select, update
from app.database import SessionLocal
from app.models.question import Question, TestSet, TestSetQuestion


def approve_questions(
    domain_id: int | None = None,
    test_set_id: int | None = None,
    approve_all: bool = False,
    reviewer_note: str = "Approved by Domain SME Reviewer",
) -> int:
    print("=" * 60)
    print("OpportunityAI Question Approval Tool")
    print("=" * 60)
    print("[WARNING] The question bank must be reviewed by a qualified domain expert")
    print("          before real students use it. Sample questions are unverified drafts.")
    print("-" * 60)

    db = SessionLocal()
    try:
        stmt = update(Question).where(Question.status == "draft")

        if test_set_id:
            set_q_ids = db.execute(
                select(TestSetQuestion.question_id).where(TestSetQuestion.test_set_id == test_set_id)
            ).scalars().all()
            if not set_q_ids:
                print(f"[-] No questions found for test set {test_set_id}.")
                return 0
            stmt = stmt.where(Question.id.in_(set_q_ids))
            print(f"Targeting Test Set ID: {test_set_id}")
        elif domain_id:
            stmt = stmt.where(Question.domain_id == domain_id)
            print(f"Targeting Domain ID: {domain_id}")
        elif approve_all:
            print("Targeting: ALL draft questions across all domains")
        else:
            print("[-] Specify --all, --domain <id>, or --set <id>.")
            return 0

        stmt = stmt.values(status="approved", reviewer_note=reviewer_note)
        result = db.execute(stmt)
        db.commit()

        count = result.rowcount
        print(f"[+] Successfully approved {count} draft questions.")
        return count
    finally:
        db.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Approve draft questions in the OpportunityAI bank.")
    parser.add_argument("--all", action="store_true", help="Approve all draft questions")
    parser.add_argument("--domain", type=int, help="Approve questions for specific domain ID")
    parser.add_argument("--set", type=int, help="Approve questions in specific test set ID")
    parser.add_argument("--note", type=str, default="Approved by SME Reviewer", help="Reviewer note")

    args = parser.parse_args()
    if not (args.all or args.domain or args.set):
        parser.print_help()
        sys.exit(1)

    approved = approve_questions(
        domain_id=args.domain,
        test_set_id=args.set,
        approve_all=args.all,
        reviewer_note=args.note,
    )
    sys.exit(0 if approved > 0 else 1)
