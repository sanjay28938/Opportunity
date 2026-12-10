from typing import Any, Union
import re
from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from sqlalchemy import desc, select
from sqlalchemy.orm import Session

from app.api.deps import get_db, require_head_admin, require_college_admin, require_admin
from app.models.user import User
from app.models.profile import Profile
from app.models.plan import Plan, PlanStep
from app.models.checkpoint import CheckpointAttempt
from app.schemas.college import (
    CollegeCreate,
    CollegeUpdate,
    CollegeStatusUpdate,
    CollegeCodeRegenerateResponse,
    CollegeResponse,
    PaginatedCollegeResponse,
    CollegeAdminCreate,
    CollegeAdminResponse,
    CollegeAdminItem,
    PaginatedCollegeAdminResponse,
    CollegeAdminResetPasswordResponse,
    CollegeAdminStatusUpdate,
    AuditLogResponse,
    PaginatedAuditLogResponse,
    CollegeAnalyticsResponse,
    CollegeWeakConceptsResponse,
    StudentEnrichedDetailResponse,
    HeadAdminOverviewResponse,
    HeadAdminHealthResponse,
    CollegeProgramSettingResponse,
    CollegeProgramSettingUpdate,
)
from app.services import college_service
from app.services.audit_service import log_event, list_audit_logs

router = APIRouter(tags=["colleges_admin"])


# =====================================================================
# HEAD ADMIN: COLLEGE PROGRAM SETTINGS (BCA / MCA ENGINE)
# =====================================================================

@router.get(
    "/admin/colleges/{college_id}/programs",
    response_model=list[CollegeProgramSettingResponse],
    status_code=status.HTTP_200_OK,
    summary="[Head Admin] Get multi-semester program settings (BCA, MCA) for a college",
)
def get_college_programs_api(
    college_id: int,
    current_user: User = Depends(require_head_admin),
    db: Session = Depends(get_db),
) -> list[CollegeProgramSettingResponse]:
    settings_list = college_service.get_college_program_settings(db, college_id)
    return [CollegeProgramSettingResponse(**s) for s in settings_list]


@router.put(
    "/admin/colleges/{college_id}/programs/{program_code}",
    response_model=CollegeProgramSettingResponse,
    status_code=status.HTTP_200_OK,
    summary="[Head Admin] Update multi-semester program settings (years to sets, tiers) for a college",
)
def update_college_program_api(
    college_id: int,
    program_code: str,
    payload: CollegeProgramSettingUpdate,
    current_user: User = Depends(require_head_admin),
    db: Session = Depends(get_db),
) -> CollegeProgramSettingResponse:
    updated = college_service.update_college_program_settings(
        db=db,
        college_id=college_id,
        program_code=program_code,
        years_to_sets=payload.years_to_sets,
        tiers_by_year=payload.tiers_by_year,
    )
    log_event(
        db,
        action="college_program_setting_update",
        actor_user=current_user,
        target_college_id=college_id,
        details={
            "program_code": program_code.upper(),
            "years_to_sets": payload.years_to_sets,
            "tiers_by_year": payload.tiers_by_year,
        },
    )
    return CollegeProgramSettingResponse(**updated)


# =====================================================================
# HEAD ADMIN: COLLEGES MANAGEMENT
# =====================================================================

@router.post(
    "/admin/colleges",
    response_model=CollegeResponse,
    status_code=status.HTTP_201_CREATED,

    summary="[Head Admin] Register a new college institution",
)
def create_new_college(
    payload: CollegeCreate,
    current_user: User = Depends(require_head_admin),
    db: Session = Depends(get_db),
) -> CollegeResponse:
    college = college_service.create_college(db, payload)
    log_event(
        db,
        action="college_create",
        actor_user=current_user,
        target_college_id=college.id,
        details={"name": college.name, "city": college.city, "college_code": college.college_code},
    )
    return CollegeResponse(
        id=college.id,
        name=college.name,
        city=college.city,
        college_code=college.college_code,
        status=college.status,
        created_at=college.created_at,
        student_count=0,
        admin_count=0,
    )


@router.get(
    "/admin/colleges",
    response_model=Union[PaginatedCollegeResponse, list[CollegeResponse]],
    status_code=status.HTTP_200_OK,
    summary="[Head Admin] List all registered colleges (paginated or full list)",
)
def list_all_colleges(
    page: int | None = Query(None, ge=1, description="Page number for pagination"),
    page_size: int = Query(20, ge=1, le=100, description="Items per page"),
    search: str | None = Query(None, description="Search term across name, city, code"),
    status: str | None = Query(None, description="Filter by status (active/inactive)"),
    current_user: User = Depends(require_head_admin),
    db: Session = Depends(get_db),
) -> Any:
    if page is not None:
        items, total = college_service.list_colleges_paginated(
            db, page=page, page_size=page_size, search=search, status_filter=status
        )
        return PaginatedCollegeResponse(
            items=[CollegeResponse(**c) for c in items],
            total=total,
            page=page,
            page_size=page_size,
        )
    return college_service.list_colleges(db)


@router.patch(
    "/admin/colleges/{college_id}",
    response_model=CollegeResponse,
    status_code=status.HTTP_200_OK,
    summary="[Head Admin] Edit an existing college institution's name or city",
)
def edit_college(
    college_id: int,
    payload: CollegeUpdate,
    current_user: User = Depends(require_head_admin),
    db: Session = Depends(get_db),
) -> CollegeResponse:
    college = college_service.edit_college(db, college_id, payload)
    log_event(
        db,
        action="college_edit",
        actor_user=current_user,
        target_college_id=college.id,
        details={"name": college.name, "city": college.city},
    )
    return CollegeResponse(
        id=college.id,
        name=college.name,
        city=college.city,
        college_code=college.college_code,
        status=college.status,
        created_at=college.created_at,
    )


@router.patch(
    "/admin/colleges/{college_id}/status",
    response_model=CollegeResponse,
    status_code=status.HTTP_200_OK,
    summary="[Head Admin] Deactivate or reactivate a college institution",
)
def toggle_college_status(
    college_id: int,
    payload: CollegeStatusUpdate,
    current_user: User = Depends(require_head_admin),
    db: Session = Depends(get_db),
) -> CollegeResponse:
    college = college_service.toggle_college_status(db, college_id, payload.status)
    action = "college_reactivate" if payload.status == "active" else "college_deactivate"
    log_event(
        db,
        action=action,
        actor_user=current_user,
        target_college_id=college.id,
        details={"status": payload.status, "name": college.name},
    )
    return CollegeResponse(
        id=college.id,
        name=college.name,
        city=college.city,
        college_code=college.college_code,
        status=college.status,
        created_at=college.created_at,
    )


@router.post(
    "/admin/colleges/{college_id}/regenerate-code",
    response_model=CollegeCodeRegenerateResponse,
    status_code=status.HTTP_200_OK,
    summary="[Head Admin] Regenerate the college invite code",
)
def regenerate_college_code(
    college_id: int,
    current_user: User = Depends(require_head_admin),
    db: Session = Depends(get_db),
) -> CollegeCodeRegenerateResponse:
    college, new_code = college_service.regenerate_college_code(db, college_id)
    log_event(
        db,
        action="college_code_regenerate",
        actor_user=current_user,
        target_college_id=college.id,
        details={"new_code": new_code, "name": college.name},
    )
    return CollegeCodeRegenerateResponse(
        college_id=college.id,
        college_code=new_code,
        message=f"Invite code successfully regenerated for '{college.name}'.",
    )


# =====================================================================
# HEAD ADMIN: COLLEGE ADMINS MANAGEMENT
# =====================================================================

@router.get(
    "/admin/colleges/admins",
    response_model=PaginatedCollegeAdminResponse,
    status_code=status.HTTP_200_OK,
    summary="[Head Admin] List all college administrators with pagination and search",
)
def list_all_admins(
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(20, ge=1, le=100, description="Items per page"),
    college_id: int | None = Query(None, description="Filter by college ID"),
    search: str | None = Query(None, description="Search term across full_name or email"),
    current_user: User = Depends(require_head_admin),
    db: Session = Depends(get_db),
) -> PaginatedCollegeAdminResponse:
    items, total = college_service.list_all_college_admins_paginated(
        db, page=page, page_size=page_size, college_id=college_id, search=search
    )
    return PaginatedCollegeAdminResponse(
        items=[CollegeAdminItem(**a) for a in items],
        total=total,
        page=page,
        page_size=page_size,
    )


@router.post(
    "/admin/colleges/{college_id}/admins",
    response_model=CollegeAdminResponse,
    status_code=status.HTTP_201_CREATED,
    summary="[Head Admin] Provision a college admin with a one-time temporary password",
)
def create_admin_for_college(
    college_id: int,
    payload: CollegeAdminCreate,
    current_user: User = Depends(require_head_admin),
    db: Session = Depends(get_db),
) -> CollegeAdminResponse:
    admin_user, temp_password = college_service.create_college_admin(db, college_id, payload)
    log_event(
        db,
        action="college_admin_create",
        actor_user=current_user,
        target_user_id=admin_user.id,
        target_college_id=college_id,
        details={"admin_email": admin_user.email, "admin_name": admin_user.full_name},
    )
    return CollegeAdminResponse(
        id=admin_user.id,
        email=admin_user.email,
        full_name=admin_user.full_name,
        college_id=college_id,
        role=admin_user.role,
        is_active=admin_user.is_active,
        temporary_password=temp_password,
        must_change_password=admin_user.must_change_password,
        created_at=admin_user.created_at,
    )


@router.get(
    "/admin/colleges/{college_id}/admins",
    response_model=list[CollegeAdminResponse],
    status_code=status.HTTP_200_OK,
    summary="[Head Admin] List all admins for a specific college",
)
def list_admins_for_college(
    college_id: int,
    current_user: User = Depends(require_head_admin),
    db: Session = Depends(get_db),
) -> list[CollegeAdminResponse]:
    admins = college_service.list_college_admins(db, college_id)
    return [
        CollegeAdminResponse(
            id=a.id,
            email=a.email,
            full_name=a.full_name,
            college_id=a.college_id or college_id,
            role=a.role,
            is_active=a.is_active,
            temporary_password=None,
            must_change_password=a.must_change_password,
            created_at=a.created_at,
        )
        for a in admins
    ]


@router.post(
    "/admin/colleges/admins/{admin_id}/reset-password",
    response_model=CollegeAdminResetPasswordResponse,
    status_code=status.HTTP_200_OK,
    summary="[Head Admin] Reset college admin password and return one-time temporary password",
)
def reset_admin_password(
    admin_id: int,
    current_user: User = Depends(require_head_admin),
    db: Session = Depends(get_db),
) -> CollegeAdminResetPasswordResponse:
    admin, temp_pass = college_service.reset_college_admin_password(db, admin_id)
    log_event(
        db,
        action="college_admin_reset_password",
        actor_user=current_user,
        target_user_id=admin.id,
        target_college_id=admin.college_id,
        details={"admin_email": admin.email},
    )
    return CollegeAdminResetPasswordResponse(
        admin_id=admin.id,
        email=admin.email,
        temporary_password=temp_pass,
        must_change_password=True,
        message="Temporary password successfully generated. Provide this one-time password to the administrator.",
    )


@router.patch(
    "/admin/colleges/admins/{admin_id}/status",
    response_model=CollegeAdminItem,
    status_code=status.HTTP_200_OK,
    summary="[Head Admin] Deactivate or reactivate a college administrator account",
)
def toggle_admin_status(
    admin_id: int,
    payload: CollegeAdminStatusUpdate,
    current_user: User = Depends(require_head_admin),
    db: Session = Depends(get_db),
) -> CollegeAdminItem:
    admin = college_service.toggle_college_admin_status(db, admin_id, payload.is_active)
    action = "college_admin_reactivate" if payload.is_active else "college_admin_deactivate"
    log_event(
        db,
        action=action,
        actor_user=current_user,
        target_user_id=admin.id,
        target_college_id=admin.college_id,
        details={"admin_email": admin.email, "is_active": payload.is_active},
    )
    return CollegeAdminItem(
        id=admin.id,
        email=admin.email,
        full_name=admin.full_name,
        college_id=admin.college_id,
        college_name=admin.college.name if admin.college else None,
        role=admin.role,
        is_active=admin.is_active,
        must_change_password=admin.must_change_password,
        created_at=admin.created_at,
    )


# =====================================================================
# HEAD ADMIN: AUDIT LOG VIEWER
# =====================================================================

@router.get(
    "/admin/audit-logs",
    response_model=PaginatedAuditLogResponse,
    status_code=status.HTTP_200_OK,
    summary="[Head Admin] View platform administrative audit log entries",
)
def get_audit_logs(
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(25, ge=1, le=100, description="Items per page"),
    action: str | None = Query(None, description="Filter by action name"),
    college_id: int | None = Query(None, description="Filter by target college ID"),
    search: str | None = Query(None, description="Search term across actor email or action"),
    current_user: User = Depends(require_head_admin),
    db: Session = Depends(get_db),
) -> PaginatedAuditLogResponse:
    records, total = list_audit_logs(
        db,
        page=page,
        page_size=page_size,
        action=action,
        college_id=college_id,
        search=search,
    )
    return PaginatedAuditLogResponse(
        items=[
            AuditLogResponse(
                id=r.id,
                actor_user_id=r.actor_user_id,
                actor_email=r.actor_email,
                actor_role=r.actor_role,
                action=r.action,
                target_user_id=r.target_user_id,
                target_college_id=r.target_college_id,
                details_json=r.details_json,
                created_at=r.created_at,
            )
            for r in records
        ],
        total=total,
        page=page,
        page_size=page_size,
    )


# =====================================================================
# COLLEGE ADMIN ENDPOINTS (Strict College-Level Isolation)
# =====================================================================

@router.get(
    "/college-admin/my-college",
    status_code=status.HTTP_200_OK,
    summary="[College Admin] View details and student roster for own college only",
)
def get_my_college(
    current_user: User = Depends(require_college_admin),
    db: Session = Depends(get_db),
):
    if not current_user.college_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="You are not associated with any college.",
        )

    college = college_service.get_college_by_id(db, current_user.college_id)
    if not college:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Assigned college record not found.",
        )

    students = college_service.list_college_students(db, current_user.college_id)
    return {
        "college": {
            "id": college.id,
            "name": college.name,
            "city": college.city,
            "college_code": college.college_code,
            "status": college.status,
            "created_at": college.created_at,
        },
        "student_count": len(students),
        "students": [
            {
                "id": s.id,
                "email": s.email,
                "full_name": s.full_name,
                "created_at": s.created_at,
            }
            for s in students
        ],
    }


@router.get(
    "/college-admin/analytics",
    response_model=CollegeAnalyticsResponse,
    status_code=status.HTTP_200_OK,
    summary="[College Admin] Get full cohort placement analytics, domain breakdown, milestone funnel, and student PRI",
)
def get_college_analytics(
    current_user: User = Depends(require_college_admin),
    db: Session = Depends(get_db),
) -> CollegeAnalyticsResponse:
    if not current_user.college_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="You are not associated with any college.",
        )
    return college_service.get_college_tpo_analytics(db, current_user.college_id)


@router.get(
    "/college-admin/students/{student_id}",
    response_model=StudentEnrichedDetailResponse,
    status_code=status.HTTP_200_OK,
    summary="[Admin] View single student details (writes audit entry, enforces isolation, returns score & notification history)",
)
def get_student_detail(
    student_id: int,
    current_user: User = Depends(require_admin),
    db: Session = Depends(get_db),
) -> StudentEnrichedDetailResponse:
    return college_service.get_enriched_student_detail(db, student_id, current_user)


@router.get(
    "/college-admin/analytics/weak-concepts",
    response_model=CollegeWeakConceptsResponse,
    status_code=status.HTTP_200_OK,
    summary="[College Admin] Get top weak concepts across domain checkpoints for this college",
)
def get_college_weak_concepts(
    current_user: User = Depends(require_admin),
    db: Session = Depends(get_db),
) -> CollegeWeakConceptsResponse:
    if current_user.role == "college_admin":
        if not current_user.college_id:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="You are not associated with any college.")
        target_id = current_user.college_id
    elif current_user.role == "head_admin":
        # Default or query
        target_id = current_user.college_id or 1
    else:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access restricted to College Administrators.")
    return college_service.get_college_weak_concepts(db, target_id)


@router.get(
    "/college-admin/export/students.csv",
    status_code=status.HTTP_200_OK,
    summary="[College Admin] Export student roster to CSV with audit logging",
)
def export_college_students_csv(
    current_user: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    if current_user.role != "college_admin" or not current_user.college_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access restricted: only college administrators can export this roster.",
        )
    csv_content = college_service.generate_college_students_csv(db, current_user.college_id, current_user)
    college = college_service.get_college_by_id(db, current_user.college_id)
    raw_code = college.college_code if college else "college"
    safe_code = re.sub(r"[^A-Za-z0-9_-]", "_", raw_code) or "college"
    return Response(
        content=csv_content,
        media_type="text/csv; charset=utf-8",
        headers={"Content-Disposition": f'attachment; filename="{safe_code}_students.csv"'},
    )


# =====================================================================
# HEAD ADMIN: DASHBOARD OVERVIEW, HEALTH & CROSS-COLLEGE EXPORT
# =====================================================================

@router.get(
    "/admin/dashboard/overview",
    response_model=HeadAdminOverviewResponse,
    status_code=status.HTTP_200_OK,
    summary="[Head Admin] Overview of all colleges, active cohorts, average scores, and pending requests",
)
def get_head_admin_overview(
    current_user: User = Depends(require_head_admin),
    db: Session = Depends(get_db),
) -> HeadAdminOverviewResponse:
    return college_service.get_head_admin_overview(db)


@router.get(
    "/admin/dashboard/health",
    response_model=HeadAdminHealthResponse,
    status_code=status.HTTP_200_OK,
    summary="[Head Admin] System health metrics (question bank, active test sets, AI plan telemetry, audit logs)",
)
def get_head_admin_system_health(
    current_user: User = Depends(require_head_admin),
    db: Session = Depends(get_db),
) -> HeadAdminHealthResponse:
    return college_service.get_head_admin_system_health(db)


@router.get(
    "/admin/colleges/{college_id}/dashboard-view",
    response_model=CollegeAnalyticsResponse,
    status_code=status.HTTP_200_OK,
    summary="[Head Admin] Read-only inspection of a specific college's analytics dashboard with audit logging",
)
def inspect_college_dashboard(
    college_id: int,
    current_user: User = Depends(require_head_admin),
    db: Session = Depends(get_db),
) -> CollegeAnalyticsResponse:
    # Audit head admin inspecting this college
    log_event(
        db,
        action="head_admin_inspect_college",
        actor_user=current_user,
        target_college_id=college_id,
        details={"inspected_college_id": college_id},
    )
    return college_service.get_college_tpo_analytics(db, college_id)


@router.get(
    "/admin/export/all-colleges.csv",
    status_code=status.HTTP_200_OK,
    summary="[Head Admin] Export all students across all colleges to CSV with audit logging",
)
def export_all_colleges_csv(
    current_user: User = Depends(require_head_admin),
    db: Session = Depends(get_db),
):
    csv_content = college_service.generate_all_colleges_students_csv(db, current_user)
    return Response(
        content=csv_content,
        media_type="text/csv; charset=utf-8",
        headers={"Content-Disposition": 'attachment; filename="all_colleges_students.csv"'},
    )
