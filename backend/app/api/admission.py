from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, get_db, require_head_admin, require_student
from app.models.user import User
from app.schemas.admission import (
    AdmissionApproveRequest,
    AdmissionReasonRequest,
    CollegeAccessOverviewResponse,
    CollegeDomainAccessItem,
    CollegeDomainToggleRequest,
    CollegeLearningSetItem,
    CollegeSetReleaseUpdateRequest,
    PaginatedStudentApplicationsResponse,
    StudentAdmissionStatusResponse,
    StudentApplicationItem,
    StudentCollegeAccessResponse,
    StudentCollegeTransferRequest,
)
from app.services import admission_service

router = APIRouter(tags=["admission_and_college_access"])


# ---------------------------------------------------------------------------
# STUDENT ADMISSION STATUS & COLLEGE ACCESS
# ---------------------------------------------------------------------------

@router.get(
    "/admission/status",
    response_model=StudentAdmissionStatusResponse,
    status_code=status.HTTP_200_OK,
    summary="Get current user's admission approval status and verified college mapping",
)
def get_my_admission_status(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> StudentAdmissionStatusResponse:
    return StudentAdmissionStatusResponse(**admission_service.get_student_admission_status(db, current_user))


@router.get(
    "/admission/college-access",
    response_model=StudentCollegeAccessResponse,
    status_code=status.HTTP_200_OK,
    summary="Get enabled domains and unlocked/locked learning sets for the student's verified college",
)
def get_my_college_access(
    current_user: User = Depends(require_student),
    db: Session = Depends(get_db),
) -> StudentCollegeAccessResponse:
    return StudentCollegeAccessResponse(**admission_service.get_student_college_access(db, current_user))


# ---------------------------------------------------------------------------
# HEAD ADMIN: STUDENT ADMISSIONS REVIEW & COLLEGE TRANSFERS
# ---------------------------------------------------------------------------

@router.get(
    "/admin/admissions",
    response_model=PaginatedStudentApplicationsResponse,
    status_code=status.HTTP_200_OK,
    summary="[Head Admin] List and search student admission applications",
)
def list_admissions_api(
    status_filter: str | None = Query(None, alias="status"),
    search: str | None = Query(None),
    page: int = Query(1, ge=1),
    page_size: int = Query(25, ge=1, le=100),
    current_user: User = Depends(require_head_admin),
    db: Session = Depends(get_db),
) -> PaginatedStudentApplicationsResponse:
    data = admission_service.list_student_applications(
        db,
        status_filter=status_filter,
        search=search,
        page=page,
        page_size=page_size,
    )
    return PaginatedStudentApplicationsResponse(**data)


@router.post(
    "/admin/admissions/{application_id}/approve",
    response_model=StudentApplicationItem,
    status_code=status.HTTP_200_OK,
    summary="[Head Admin] Verify campus code and approve a student admission application",
)
def approve_admission_api(
    application_id: int,
    payload: AdmissionApproveRequest | None = None,
    current_user: User = Depends(require_head_admin),
    db: Session = Depends(get_db),
) -> StudentApplicationItem:
    return StudentApplicationItem(
        **admission_service.approve_student_application(
            db,
            application_id=application_id,
            admin_user=current_user,
            note=payload.note if payload else None,
        )
    )


@router.post(
    "/admin/admissions/{application_id}/reject",
    response_model=StudentApplicationItem,
    status_code=status.HTTP_200_OK,
    summary="[Head Admin] Reject a pending or active student application",
)
def reject_admission_api(
    application_id: int,
    payload: AdmissionReasonRequest | None = None,
    current_user: User = Depends(require_head_admin),
    db: Session = Depends(get_db),
) -> StudentApplicationItem:
    return StudentApplicationItem(
        **admission_service.reject_student_application(
            db,
            application_id=application_id,
            admin_user=current_user,
            reason=payload.reason if payload else None,
        )
    )


@router.post(
    "/admin/admissions/{application_id}/suspend",
    response_model=StudentApplicationItem,
    status_code=status.HTTP_200_OK,
    summary="[Head Admin] Suspend/revoke an approved student's platform access",
)
def suspend_admission_api(
    application_id: int,
    payload: AdmissionReasonRequest | None = None,
    current_user: User = Depends(require_head_admin),
    db: Session = Depends(get_db),
) -> StudentApplicationItem:
    return StudentApplicationItem(
        **admission_service.suspend_student_application(
            db,
            application_id=application_id,
            admin_user=current_user,
            reason=payload.reason if payload else None,
        )
    )


@router.post(
    "/admin/admissions/{application_id}/reactivate",
    response_model=StudentApplicationItem,
    status_code=status.HTTP_200_OK,
    summary="[Head Admin] Re-approve a rejected or suspended student application",
)
def reactivate_admission_api(
    application_id: int,
    payload: AdmissionApproveRequest | None = None,
    current_user: User = Depends(require_head_admin),
    db: Session = Depends(get_db),
) -> StudentApplicationItem:
    return StudentApplicationItem(
        **admission_service.reactivate_student_application(
            db,
            application_id=application_id,
            admin_user=current_user,
            note=payload.note if payload else None,
        )
    )


@router.post(
    "/admin/students/{student_id}/transfer-college",
    status_code=status.HTTP_200_OK,
    summary="[Head Admin] Transfer a student to another verified active college with audit logging",
)
def transfer_student_college_api(
    student_id: int,
    payload: StudentCollegeTransferRequest,
    current_user: User = Depends(require_head_admin),
    db: Session = Depends(get_db),
):
    return admission_service.transfer_student_college(
        db,
        student_user_id=student_id,
        admin_user=current_user,
        target_college_id=payload.target_college_id,
        college_code=payload.college_code,
        reason=payload.reason,
    )


# ---------------------------------------------------------------------------
# HEAD ADMIN: PER-COLLEGE DOMAIN ENABLEMENT & LEARNING SET RELEASES
# ---------------------------------------------------------------------------

@router.get(
    "/admin/colleges/{college_id}/access",
    response_model=CollegeAccessOverviewResponse,
    status_code=status.HTTP_200_OK,
    summary="[Head Admin] Inspect domains, learning set releases, and access history for a college",
)
def get_college_access_overview_api(
    college_id: int,
    current_user: User = Depends(require_head_admin),
    db: Session = Depends(get_db),
) -> CollegeAccessOverviewResponse:
    return CollegeAccessOverviewResponse(**admission_service.get_college_access_overview(db, college_id))


@router.put(
    "/admin/colleges/{college_id}/domains/{domain_id}",
    response_model=CollegeDomainAccessItem,
    status_code=status.HTTP_200_OK,
    summary="[Head Admin] Enable or disable a learning domain for a selected college",
)
def set_college_domain_access_api(
    college_id: int,
    domain_id: int,
    payload: CollegeDomainToggleRequest,
    current_user: User = Depends(require_head_admin),
    db: Session = Depends(get_db),
) -> CollegeDomainAccessItem:
    return CollegeDomainAccessItem(
        **admission_service.set_college_domain_access(
            db,
            college_id=college_id,
            domain_id=domain_id,
            is_enabled=payload.is_enabled,
            admin_user=current_user,
        )
    )


@router.put(
    "/admin/colleges/{college_id}/domains/{domain_id}/sets/{set_number}",
    response_model=CollegeLearningSetItem,
    status_code=status.HTTP_200_OK,
    summary="[Head Admin] Unlock, lock, or schedule a learning set release for a selected college",
)
def update_college_set_release_api(
    college_id: int,
    domain_id: int,
    set_number: int,
    payload: CollegeSetReleaseUpdateRequest,
    current_user: User = Depends(require_head_admin),
    db: Session = Depends(get_db),
) -> CollegeLearningSetItem:
    return CollegeLearningSetItem(
        **admission_service.update_college_set_release(
            db,
            college_id=college_id,
            domain_id=domain_id,
            set_number=set_number,
            status_val=payload.status,
            scheduled_release_at=payload.scheduled_release_at,
            admin_user=current_user,
        )
    )


@router.post(
    "/admin/colleges/{college_id}/domains/{domain_id}/release-next-set",
    response_model=CollegeLearningSetItem,
    status_code=status.HTTP_200_OK,
    summary="[Head Admin] Release the next locked learning set for a selected college and domain",
)
def release_next_set_for_college_api(
    college_id: int,
    domain_id: int,
    current_user: User = Depends(require_head_admin),
    db: Session = Depends(get_db),
) -> CollegeLearningSetItem:
    return CollegeLearningSetItem(
        **admission_service.release_next_set_for_college(
            db,
            college_id=college_id,
            domain_id=domain_id,
            admin_user=current_user,
        )
    )
