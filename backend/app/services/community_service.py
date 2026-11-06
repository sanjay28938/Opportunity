from datetime import datetime, timezone
from sqlalchemy import desc, select
from sqlalchemy.orm import Session

from app.models.community_problem import CommunityProblem
from app.models.community_solution import ProblemSolution
from app.models.user import User
from app.schemas.community import (
    AuthorInfo,
    CommunityProblemCreate,
    CommunityProblemDetailResponse,
    CommunityProblemResponse,
    ProblemSolutionCreate,
    ProblemSolutionResponse,
)


def _format_author(user: User) -> AuthorInfo:
    return AuthorInfo(
        id=user.id,
        full_name=user.full_name,
        email=user.email,
        role=user.role,
    )


def _resolve_college_id(user: User, explicit_college_id: int | None = None) -> int:
    if user.role == "head_admin" and explicit_college_id:
        return explicit_college_id
    if user.college_id:
        return user.college_id
    if user.role == "head_admin":
        return explicit_college_id or 1
    raise ValueError("You must be registered with a college to access the campus problem solving hub.")


def list_problems(
    db: Session,
    user: User,
    domain: str | None = None,
    status_filter: str | None = None,
    college_id: int | None = None,
) -> list[CommunityProblemResponse]:
    target_college_id = _resolve_college_id(user, explicit_college_id=college_id)

    stmt = (
        select(CommunityProblem)
        .where(CommunityProblem.college_id == target_college_id)
        .order_by(desc(CommunityProblem.created_at))
    )

    if domain and domain.lower() != "all":
        stmt = stmt.where(CommunityProblem.domain == domain)

    if status_filter and status_filter.lower() != "all":
        stmt = stmt.where(CommunityProblem.status == status_filter.lower())

    problems = db.scalars(stmt).all()

    result: list[CommunityProblemResponse] = []
    for p in problems:
        has_acc = any(s.is_accepted for s in p.solutions)
        result.append(
            CommunityProblemResponse(
                id=p.id,
                college_id=p.college_id,
                user_id=p.user_id,
                author=_format_author(p.author),
                title=p.title,
                description=p.description,
                code_snippet=p.code_snippet,
                domain=p.domain,
                status=p.status,
                solution_count=len(p.solutions),
                has_accepted_solution=has_acc,
                created_at=p.created_at,
            )
        )
    return result


def create_problem(
    db: Session,
    user: User,
    payload: CommunityProblemCreate,
) -> CommunityProblemResponse:
    target_college_id = _resolve_college_id(user)

    problem = CommunityProblem(
        college_id=target_college_id,
        user_id=user.id,
        title=payload.title.strip(),
        description=payload.description.strip(),
        code_snippet=payload.code_snippet.strip() if payload.code_snippet else None,
        domain=payload.domain.strip() if payload.domain else "General",
        status="open",
        created_at=datetime.now(timezone.utc),
    )
    db.add(problem)
    db.commit()
    db.refresh(problem)

    return CommunityProblemResponse(
        id=problem.id,
        college_id=problem.college_id,
        user_id=problem.user_id,
        author=_format_author(user),
        title=problem.title,
        description=problem.description,
        code_snippet=problem.code_snippet,
        domain=problem.domain,
        status=problem.status,
        solution_count=0,
        has_accepted_solution=False,
        created_at=problem.created_at,
    )


def get_problem(
    db: Session,
    user: User,
    problem_id: int,
) -> CommunityProblemDetailResponse:
    stmt = select(CommunityProblem).where(CommunityProblem.id == problem_id)
    problem = db.scalar(stmt)
    if not problem:
        raise ValueError("Problem not found.")

    if user.role != "head_admin" and problem.college_id != user.college_id:
        raise ValueError("Unauthorized: This problem belongs to another institution.")

    has_acc = any(s.is_accepted for s in problem.solutions)
    solutions_res = [
        ProblemSolutionResponse(
            id=s.id,
            problem_id=s.problem_id,
            user_id=s.user_id,
            author=_format_author(s.author),
            solution_text=s.solution_text,
            code_snippet=s.code_snippet,
            is_accepted=s.is_accepted,
            created_at=s.created_at,
        )
        for s in problem.solutions
    ]

    return CommunityProblemDetailResponse(
        id=problem.id,
        college_id=problem.college_id,
        user_id=problem.user_id,
        author=_format_author(problem.author),
        title=problem.title,
        description=problem.description,
        code_snippet=problem.code_snippet,
        domain=problem.domain,
        status=problem.status,
        has_accepted_solution=has_acc,
        created_at=problem.created_at,
        solutions=solutions_res,
    )


def create_solution(
    db: Session,
    user: User,
    problem_id: int,
    payload: ProblemSolutionCreate,
) -> ProblemSolutionResponse:
    stmt = select(CommunityProblem).where(CommunityProblem.id == problem_id)
    problem = db.scalar(stmt)
    if not problem:
        raise ValueError("Problem not found.")

    if user.role != "head_admin" and problem.college_id != user.college_id:
        raise ValueError("Unauthorized: This problem belongs to another institution.")

    solution = ProblemSolution(
        problem_id=problem.id,
        user_id=user.id,
        solution_text=payload.solution_text.strip(),
        code_snippet=payload.code_snippet.strip() if payload.code_snippet else None,
        is_accepted=False,
        created_at=datetime.now(timezone.utc),
    )
    db.add(solution)
    db.commit()
    db.refresh(solution)

    return ProblemSolutionResponse(
        id=solution.id,
        problem_id=solution.problem_id,
        user_id=solution.user_id,
        author=_format_author(user),
        solution_text=solution.solution_text,
        code_snippet=solution.code_snippet,
        is_accepted=solution.is_accepted,
        created_at=solution.created_at,
    )


def accept_solution(
    db: Session,
    user: User,
    solution_id: int,
) -> ProblemSolutionResponse:
    stmt = select(ProblemSolution).where(ProblemSolution.id == solution_id)
    solution = db.scalar(stmt)
    if not solution:
        raise ValueError("Solution not found.")

    problem = solution.problem
    is_author = problem.user_id == user.id
    is_college_admin = user.role in ("college_admin", "head_admin") and (
        user.role == "head_admin" or user.college_id == problem.college_id
    )

    if not (is_author or is_college_admin):
        raise ValueError("Only the original problem author or college faculty/admin can accept solutions.")

    solution.is_accepted = True
    problem.status = "resolved"
    db.commit()
    db.refresh(solution)

    return ProblemSolutionResponse(
        id=solution.id,
        problem_id=solution.problem_id,
        user_id=solution.user_id,
        author=_format_author(solution.author),
        solution_text=solution.solution_text,
        code_snippet=solution.code_snippet,
        is_accepted=solution.is_accepted,
        created_at=solution.created_at,
    )
