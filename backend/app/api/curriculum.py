import logging
from typing import Any
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.api.deps import get_db, get_current_user
from app.config import settings
from app.models.user import User
from app.models.profile import Profile
from app.models.domain import Domain
from app.services.profile_service import is_domain_in_authoring
from app.services.error_utils import safe_http_exception, safe_validation_detail

logger = logging.getLogger("opportunity.curriculum")
from app.schemas.curriculum import (
    CurriculumWeekResponse,
    CurriculumDayResponse,
    ConceptResponse,
    QuickCheckSubmitAnswer,
    QuickCheckQuestionGradedResult,
    TaskHintResponse,
    TaskUnlockHintRequest,
    TaskAttemptSubmitRequest,
    TaskAttemptResponse,
    CodeRunRequest,
    CodeRunResult,
    TaskGradeRequest,
    TaskGradeResult,
    StudentReflectionCreate,
    StudentReflectionResponse,
    StudentPilotFeedbackCreate,
    StudentPilotFeedbackResponse,
    TodaysDrillResponse,
    StudentPathResponse,
    SemesterRolloverResponse,
)
from app.services import admission_service, curriculum_service

logger = logging.getLogger("opportunity.api.curriculum")

router = APIRouter(prefix="/curriculum", tags=["curriculum"])


def _enforce_student_domain_and_set_access(
    db: Session,
    current_user: User,
    domain_id: int,
    *,
    week_number: int | None = None,
    set_number: int | None = None,
) -> None:
    """Enforce per-college domain enablement and learning set unlock status for students."""
    if current_user.role != "student":
        return

    domain_ok, domain_reason = admission_service.is_domain_enabled_for_college(
        db, current_user.college_id, domain_id
    )
    if not domain_ok:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=domain_reason or "This learning domain is disabled for your college.",
        )

    target_set = set_number
    if target_set is None and week_number is not None:
        target_set = admission_service.map_week_number_to_set_number(
            db,
            user_id=current_user.id,
            domain_id=domain_id,
            week_number=week_number,
        )
    if target_set is not None:
        set_ok, set_reason = admission_service.is_set_unlocked_for_student(
            db,
            user_id=current_user.id,
            college_id=current_user.college_id,
            domain_id=domain_id,
            set_number=target_set,
        )
        if not set_ok:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=set_reason or f"Learning Set {target_set} is locked for your college.",
            )


def _enforce_access_for_day_id(db: Session, current_user: User, day_id: int) -> None:
    if current_user.role != "student":
        return
    from app.models.curriculum import CurriculumDay, CurriculumWeek

    row = (
        db.query(CurriculumWeek.domain_id, CurriculumWeek.week_number)
        .join(CurriculumDay, CurriculumDay.week_id == CurriculumWeek.id)
        .filter(CurriculumDay.id == day_id)
        .first()
    )
    if row:
        _enforce_student_domain_and_set_access(db, current_user, row[0], week_number=row[1])


def _enforce_access_for_concept_id(db: Session, current_user: User, concept_id: str) -> None:
    if current_user.role != "student":
        return
    from app.models.curriculum import Concept, CurriculumDay, CurriculumWeek

    row = (
        db.query(CurriculumWeek.domain_id, CurriculumWeek.week_number)
        .join(CurriculumDay, CurriculumDay.week_id == CurriculumWeek.id)
        .join(Concept, Concept.day_id == CurriculumDay.id)
        .filter(Concept.id == concept_id)
        .first()
    )
    if row:
        _enforce_student_domain_and_set_access(db, current_user, row[0], week_number=row[1])


def _enforce_access_for_task_id(db: Session, current_user: User, task_id: int) -> None:
    if current_user.role != "student":
        return
    from app.models.curriculum import CurriculumDay, CurriculumWeek, DayTask

    row = (
        db.query(CurriculumWeek.domain_id, CurriculumWeek.week_number)
        .join(CurriculumDay, CurriculumDay.week_id == CurriculumWeek.id)
        .join(DayTask, DayTask.day_id == CurriculumDay.id)
        .filter(DayTask.id == task_id)
        .first()
    )
    if row:
        _enforce_student_domain_and_set_access(db, current_user, row[0], week_number=row[1])


@router.get(
    "/path",
    response_model=StudentPathResponse,
    status_code=status.HTTP_200_OK,
    summary="Get multi-semester path and sets for the current student",
)
def get_student_curriculum_path(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> StudentPathResponse:
    if current_user.role == "student":
        prof = db.query(Profile).filter(Profile.user_id == current_user.id).first()
        if prof and prof.domain_id:
            _enforce_student_domain_and_set_access(db, current_user, prof.domain_id)
    path_summary = curriculum_service.get_student_path_summary(
        db=db,
        user_id=current_user.id,
    )
    if not path_summary:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Student curriculum path not found. Please complete profile onboarding.",
        )
    return StudentPathResponse(**path_summary)


@router.get(
    "/sets/{set_number}",
    status_code=status.HTTP_200_OK,
    summary="Access a specific learning set (enforces college domain & set release lock)",
)
def get_student_learning_set(
    set_number: int,
    domain_id: int | None = Query(None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    target_domain_id = domain_id
    if not target_domain_id:
        profile = db.query(Profile).filter(Profile.user_id == current_user.id).first()
        target_domain_id = profile.domain_id if (profile and profile.domain_id) else 2
    _enforce_student_domain_and_set_access(
        db, current_user, target_domain_id, set_number=set_number
    )
    path_summary = curriculum_service.get_student_path_summary(db=db, user_id=current_user.id)
    matching_set = None
    if path_summary:
        for s in path_summary.get("sets", []):
            if s.get("set_number") == set_number:
                matching_set = s
                break
    return {
        "domain_id": target_domain_id,
        "set_number": set_number,
        "status": "unlocked",
        "units": matching_set.get("units", []) if matching_set else [],
    }


@router.post(
    "/path/rollover",
    response_model=SemesterRolloverResponse,
    status_code=status.HTTP_200_OK,
    summary="Evaluate active semester set completion and roll over to next semester set",
)
def trigger_semester_rollover(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> SemesterRolloverResponse:
    res = curriculum_service.evaluate_semester_rollover(db=db, student_id=current_user.id)
    return SemesterRolloverResponse(**res)


def _raise_if_domain_in_authoring(db: Session, target_domain_id: int) -> None:
    from app.services.domain_registry import DomainStatus, get_domain_registry_entry

    entry = get_domain_registry_entry(target_domain_id)
    if entry and entry.status == DomainStatus.AUTHORING_ONLY:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="The Forward Deployed Engineer curriculum is currently in authoring. Your profile is preserved. Please switch to an active track from your dashboard.",
        )

    domain_obj = db.get(Domain, target_domain_id)
    if domain_obj and is_domain_in_authoring(domain_obj.name):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="The Forward Deployed Engineer curriculum is currently in authoring. Your profile is preserved. Please switch to an active track from your dashboard.",
        )


@router.get(
    "/weeks",
    response_model=list[CurriculumWeekResponse],
    status_code=status.HTTP_200_OK,
    summary="List curriculum weeks and day unlock statuses for current student",
)
def list_curriculum_weeks(
    domain_id: int | None = Query(None, description="Optional domain ID; defaults to student enrolled domain"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[CurriculumWeekResponse]:
    target_domain_id = domain_id
    if not target_domain_id:
        profile = db.query(Profile).filter(Profile.user_id == current_user.id).first()
        if profile and profile.domain_id:
            target_domain_id = profile.domain_id
        else:
            # Fallback to domain 2 (Python Developer) or first domain if not enrolled
            target_domain_id = 2

    _raise_if_domain_in_authoring(db, target_domain_id)
    _enforce_student_domain_and_set_access(db, current_user, target_domain_id)

    return curriculum_service.get_curriculum_weeks_for_student(
        db=db,
        user_id=current_user.id,
        domain_id=target_domain_id,
        allow_draft=settings.ALLOW_DRAFT_CONTENT,
    )


@router.post(
    "/days/{day_id}/pilot-feedback",
    response_model=StudentPilotFeedbackResponse,
    status_code=status.HTTP_200_OK,
    summary="Record student daily feedback across the 9 dimensions for the 14-day pilot",
)
@router.post(
    "/pilot-feedback/{day_id}",
    response_model=StudentPilotFeedbackResponse,
    status_code=status.HTTP_200_OK,
    include_in_schema=False,
)
def submit_pilot_feedback(
    day_id: int,
    payload: StudentPilotFeedbackCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> StudentPilotFeedbackResponse:
    try:
        return curriculum_service.save_student_pilot_feedback(
            db=db,
            user_id=current_user.id,
            day_id=day_id,
            payload=payload,
        )
    except ValueError as exc:
        raise safe_http_exception(
            status.HTTP_404_NOT_FOUND,
            "Curriculum item not found.",
            exc,
            logger=logger,
            context="curriculum",
        ) from exc


@router.get(
    "/days/{day_id}/pilot-feedback",
    response_model=StudentPilotFeedbackResponse | None,
    status_code=status.HTTP_200_OK,
    summary="Get current student's pilot feedback for a specific day",
)
@router.get(
    "/pilot-feedback/{day_id}",
    response_model=StudentPilotFeedbackResponse | None,
    status_code=status.HTTP_200_OK,
    include_in_schema=False,
)
def get_pilot_feedback(
    day_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> StudentPilotFeedbackResponse | None:
    feedback = curriculum_service.get_student_pilot_feedback(
        db=db,
        user_id=current_user.id,
        day_id=day_id,
    )
    if not feedback:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Feedback not found for this day")
    return feedback


@router.get(
    "/days/{week_number}/{day_number}",
    response_model=CurriculumDayResponse,
    status_code=status.HTTP_200_OK,
    summary="Get detailed curriculum day lesson with concepts, visualizer configs, and tasks",
)
def get_curriculum_day(
    week_number: int,
    day_number: int,
    domain_id: int | None = Query(None, description="Optional domain ID; defaults to student enrolled domain"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> CurriculumDayResponse:
    target_domain_id = domain_id
    if not target_domain_id:
        profile = db.query(Profile).filter(Profile.user_id == current_user.id).first()
        target_domain_id = profile.domain_id if (profile and profile.domain_id) else 2

    _raise_if_domain_in_authoring(db, target_domain_id)
    _enforce_student_domain_and_set_access(
        db, current_user, target_domain_id, week_number=week_number
    )

    day_detail = curriculum_service.get_curriculum_day_detail(
        db=db,
        user_id=current_user.id,
        domain_id=target_domain_id,
        week_number=week_number,
        day_number=day_number,
        allow_draft=settings.ALLOW_DRAFT_CONTENT,
    )
    if not day_detail:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Curriculum day (Week {week_number}, Day {day_number}) not found for domain {target_domain_id}.",
        )
    return day_detail


@router.post(
    "/concepts/{concept_id}/complete",
    status_code=status.HTTP_200_OK,
    summary="Mark concept lessons and visualizers completed",
)
def mark_concept_completed(
    concept_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    _enforce_access_for_concept_id(db, current_user, concept_id)
    try:
        prog = curriculum_service.complete_concept_for_student(
            db=db,
            user_id=current_user.id,
            concept_id=concept_id,
        )
        return {
            "concept_id": prog.concept_id,
            "status": prog.status,
            "completed_at": prog.completed_at.isoformat() if prog.completed_at else None,
        }
    except curriculum_service.CompletionEvidenceRequiredError as exc:
        # M-SEC-03 (Batch F): fail closed with an actionable conflict, not 404.
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Concept requires passing quick-check evidence before it can be marked completed.",
        ) from exc
    except ValueError as exc:
        raise safe_http_exception(
            status.HTTP_404_NOT_FOUND,
            "Curriculum item not found.",
            exc,
            logger=logger,
            context="curriculum",
        ) from exc


@router.post(
    "/quick-checks/{question_id}/answer",
    response_model=QuickCheckQuestionGradedResult,
    status_code=status.HTTP_200_OK,
    summary="Server-side grade a quick check question and reveal correct answer with explanation",
)
def grade_quick_check(
    question_id: int,
    payload: QuickCheckSubmitAnswer,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> QuickCheckQuestionGradedResult:
    if current_user.role == "student":
        from app.models.curriculum import QuickCheckQuestion

        q_obj = db.get(QuickCheckQuestion, question_id)
        if q_obj:
            _enforce_access_for_concept_id(db, current_user, q_obj.concept_id)
    try:
        return curriculum_service.grade_quick_check_answer(
            db=db,
            user_id=current_user.id,
            question_id=question_id,
            selected_option_index=payload.selected_option_index,
        )
    except ValueError as exc:
        raise safe_http_exception(
            status.HTTP_404_NOT_FOUND,
            "Curriculum item not found.",
            exc,
            logger=logger,
            context="curriculum",
        ) from exc


@router.post(
    "/tasks/{task_id}/hints/{hint_level}",
    response_model=TaskHintResponse,
    status_code=status.HTTP_200_OK,
    summary="Unlock progressive hint level (1, 2, or 3) for a day task",
)
def unlock_task_hint(
    task_id: int,
    hint_level: int,
    payload: TaskUnlockHintRequest | None = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> TaskHintResponse:
    if hint_level not in (1, 2, 3):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Hint level must be 1, 2, or 3.",
        )
    try:
        attempt_text = payload.attempt_text if payload else None
        return curriculum_service.unlock_task_hint(
            db=db,
            user_id=current_user.id,
            task_id=task_id,
            target_hint_level=hint_level,
            attempt_text=attempt_text,
        )
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=safe_validation_detail(
                exc,
                fallback="Invalid hint unlock request.",
                logger=logger,
                context="curriculum.unlock_task_hint",
            ),
        ) from exc


@router.post(
    "/tasks/{task_id}/attempt",
    response_model=TaskAttemptResponse,
    status_code=status.HTTP_200_OK,
    summary="Submit student drill attempt and reveal reference solution",
)
def submit_task_attempt(
    task_id: int,
    payload: TaskAttemptSubmitRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> TaskAttemptResponse:
    _enforce_access_for_task_id(db, current_user, task_id)
    try:
        return curriculum_service.submit_task_attempt(
            db=db,
            user_id=current_user.id,
            task_id=task_id,
            attempt_text=payload.attempt_text,
        )
    except ValueError as exc:
        raise safe_http_exception(
            status.HTTP_404_NOT_FOUND,
            "Curriculum item not found.",
            exc,
            logger=logger,
            context="curriculum",
        ) from exc


@router.post(
    "/tasks/{task_id}/run",
    response_model=CodeRunResult,
    status_code=status.HTTP_200_OK,
    summary="Execute student code in a live sandbox without submitting",
)
def run_task_code(
    task_id: int,
    payload: CodeRunRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> CodeRunResult:
    _enforce_access_for_task_id(db, current_user, task_id)
    try:
        return curriculum_service.run_task_code_in_sandbox(
            db=db,
            user_id=current_user.id,
            task_id=task_id,
            code=payload.code,
            language=payload.language,
            stdin_input=payload.stdin_input,
        )
    except ValueError as exc:
        raise safe_http_exception(
            status.HTTP_404_NOT_FOUND,
            "Curriculum item not found.",
            exc,
            logger=logger,
            context="curriculum",
        ) from exc


@router.post(
    "/tasks/{task_id}/grade",
    response_model=TaskGradeResult,
    status_code=status.HTTP_200_OK,
    summary="Grade student code in sandbox against task criteria and record score",
)
def grade_task_code(
    task_id: int,
    payload: TaskGradeRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> TaskGradeResult:
    _enforce_access_for_task_id(db, current_user, task_id)
    try:
        return curriculum_service.grade_task_code_submission(
            db=db,
            user_id=current_user.id,
            task_id=task_id,
            code=payload.code,
            language=payload.language,
            confidence=payload.confidence,
        )
    except ValueError as exc:
        raise safe_http_exception(
            status.HTTP_404_NOT_FOUND,
            "Curriculum item not found.",
            exc,
            logger=logger,
            context="curriculum",
        ) from exc


@router.get(
    "/calibration/longitudinal",
    status_code=status.HTTP_200_OK,
    summary="Get longitudinal calibration metrics (requires at least 5 distinct evaluated tasks)",
)
def get_longitudinal_calibration(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    from app.services.understanding_service import compute_longitudinal_calibration
    return compute_longitudinal_calibration(db=db, user_id=current_user.id)



@router.post(
    "/days/{day_id}/reflection",
    response_model=StudentReflectionResponse,
    status_code=status.HTTP_200_OK,
    summary="Record student end-of-day reflection and advance day status",
)
def record_day_reflection(
    day_id: int,
    payload: StudentReflectionCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> StudentReflectionResponse:
    _enforce_access_for_day_id(db, current_user, day_id)
    try:
        return curriculum_service.save_student_reflection(
            db=db,
            user_id=current_user.id,
            day_id=day_id,
            what_learned=payload.what_learned,
            what_confused=payload.what_confused,
        )
    except ValueError as exc:
        raise safe_http_exception(
            status.HTTP_404_NOT_FOUND,
            "Curriculum item not found.",
            exc,
            logger=logger,
            context="curriculum",
        ) from exc


@router.get(
    "/today",
    response_model=TodaysDrillResponse,
    status_code=status.HTTP_200_OK,
    summary="Get Today's Drill dashboard summary for current student",
)
def get_todays_drill(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> TodaysDrillResponse:
    return curriculum_service.get_todays_drill_summary(
        db=db,
        user_id=current_user.id,
    )


@router.get(
    "/visualizers",
    status_code=status.HTTP_200_OK,
    summary="List registered visualizers and metadata",
)
def list_curriculum_visualizers(
    pack: str | None = Query(None, description="Optional pack filter (e.g. 'A')"),
    current_user: User = Depends(get_current_user),
) -> dict[str, Any]:
    from app.curriculum.visualizer_registry import list_visualizers
    return list_visualizers(pack=pack)


@router.get(
    "/visualizers/{visualizer_id}",
    status_code=status.HTTP_200_OK,
    summary="Get metadata for a specific visualizer",
)
def get_curriculum_visualizer(
    visualizer_id: str,
    current_user: User = Depends(get_current_user),
) -> dict[str, Any]:
    from app.curriculum.visualizer_registry import get_visualizer_metadata
    meta = get_visualizer_metadata(visualizer_id)
    if not meta:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Visualizer '{visualizer_id}' is not registered.",
        )
    return {"id": visualizer_id, **meta}

