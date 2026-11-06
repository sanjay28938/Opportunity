"""Script to generate AI draft diagnostic questions matching the composition schema.

Saves questions as status='draft' with reviewer_note='NEEDS HUMAN REVIEW'.
Supports AI_MOCK_MODE and rate limiting.
"""
import argparse
import sys
import time
from pathlib import Path
from pydantic import BaseModel, Field

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from sqlalchemy import select
from app.config import settings
from app.database import SessionLocal
from app.models.domain import Domain, Skill
from app.models.question import Question


class AIDraftQuestionSchema(BaseModel):
    pattern: str = Field(..., description="concept_mcq, output_prediction, spot_the_error, or complete_the_code")
    difficulty: str = Field(..., description="basic, intermediate, or advanced")
    question_text: str = Field(..., min_length=15, description="Unambiguous technical question statement")
    options: list[str] = Field(..., min_length=4, max_length=4, description="Exactly 4 distinct choices")
    correct_answer: str = Field(..., description="Exact match with one of the options")
    explanation: str = Field(..., min_length=10, description="Clear technical rationale")


MOCK_GENERATED_TEMPLATES = {
    "concept_mcq": {
        "text": "What is the primary role of this domain component in high-concurrency systems?",
        "options": ["Thread synchronization", "Process isolation", "Disk compression", "Garbage purging"],
        "correct": "Thread synchronization",
        "explanation": "Coordinates shared state across multiple concurrent threads."
    },
    "output_prediction": {
        "text": "What value is produced by evaluating the following expression in standard runtime?\n\nx = [1, 2, 3]; print(x[-1])",
        "options": ["3", "1", "2", "IndexError"],
        "correct": "3",
        "explanation": "Negative index -1 accesses the final item in the sequence."
    },
    "spot_the_error": {
        "text": "What error occurs when accessing an uninitialized pointer/reference in this snippet?",
        "options": ["Null reference dereference", "Stack overflow", "Type mismatch", "No error"],
        "correct": "Null reference dereference",
        "explanation": "Dereferencing a null reference raises a runtime null error."
    },
    "complete_the_code": {
        "text": "Complete the statement to handle input exceptions safely:\n\ntry:\n    val = int(input())\n______ ValueError:\n    val = 0",
        "options": ["except", "catch", "rescue", "handle"],
        "correct": "except",
        "explanation": "The 'except' clause catches the specified exception type."
    },
}


def generate_draft_question(
    domain_id: int,
    skill_id: int,
    difficulty: str,
    pattern: str,
    use_mock: bool = False,
) -> AIDraftQuestionSchema:
    if use_mock or settings.AI_MOCK_MODE or not settings.GEMINI_API_KEY:
        tmpl = MOCK_GENERATED_TEMPLATES.get(pattern, MOCK_GENERATED_TEMPLATES["concept_mcq"])
        return AIDraftQuestionSchema(
            pattern=pattern,
            difficulty=difficulty,
            question_text=tmpl["text"],
            options=tmpl["options"],
            correct_answer=tmpl["correct"],
            explanation=tmpl["explanation"],
        )

    # Real AI generation via Gemini
    from app.ai.gemini_client import GeminiClient
    client = GeminiClient(api_key=settings.GEMINI_API_KEY, model_name=settings.GEMINI_MODEL)

    prompt = f"""Generate a high-quality technical assessment question for a Computer Science college domain readiness platform.
Domain ID: {domain_id}
Skill ID: {skill_id}
Difficulty: {difficulty}
Pattern: {pattern}

Rules:
1. Pattern must be strictly one of: 'concept_mcq', 'output_prediction', 'spot_the_error', 'complete_the_code'.
2. Provide exactly 4 distinct multiple-choice options.
3. The correct_answer must exactly match one of the 4 options.
4. Provide a clear, concise technical explanation.
"""
    result = client.generate_structured(prompt=prompt, response_schema=AIDraftQuestionSchema)
    return result


def main():
    parser = argparse.ArgumentParser(description="Generate AI draft questions for OpportunityAI.")
    parser.add_argument("--domain", type=int, required=True, help="Target Domain ID")
    parser.add_argument("--skill", type=int, help="Target Skill ID (optional)")
    parser.add_argument("--difficulty", choices=["basic", "intermediate", "advanced"], default="intermediate")
    parser.add_argument("--pattern", choices=["concept_mcq", "output_prediction", "spot_the_error", "complete_the_code"], default="concept_mcq")
    parser.add_argument("--count", type=int, default=1, help="Number of questions to generate")
    parser.add_argument("--mock", action="store_true", help="Force mock generation")

    args = parser.parse_args()
    db = SessionLocal()
    try:
        domain = db.execute(select(Domain).where(Domain.id == args.domain)).scalar_one_or_none()
        if not domain:
            print(f"[-] Domain ID {args.domain} does not exist.")
            sys.exit(1)

        skill_id = args.skill
        if not skill_id:
            skills = db.execute(select(Skill).where(Skill.domain_id == args.domain)).scalars().all()
            skill_id = skills[0].id if skills else 1

        print(f"Generating {args.count} draft question(s) for domain '{domain.name}' [{args.difficulty} | {args.pattern}]...")

        for i in range(args.count):
            draft = generate_draft_question(
                domain_id=args.domain,
                skill_id=skill_id,
                difficulty=args.difficulty,
                pattern=args.pattern,
                use_mock=args.mock,
            )

            q = Question(
                domain_id=args.domain,
                skill_id=skill_id,
                pattern=draft.pattern,
                difficulty=draft.difficulty,
                question_text=draft.question_text,
                options=draft.options,
                correct_answer=draft.correct_answer,
                explanation=draft.explanation,
                status="draft",
                reviewer_note="AI Generated Draft - NEEDS HUMAN REVIEW",
            )
            db.add(q)
            db.commit()
            print(f"  [+] Created draft question ID {q.id}: {q.question_text[:50]}...")
            if i < args.count - 1 and not args.mock and not settings.AI_MOCK_MODE:
                time.sleep(2.0)  # Gentle rate limiting

        print("[SUCCESS] Draft questions saved successfully.")
    finally:
        db.close()


if __name__ == "__main__":
    main()
