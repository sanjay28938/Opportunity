from collections import defaultdict
from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import get_db, get_current_user
from app.models.user import User
from app.schemas.auth import (
    SignupRequest,
    LoginRequest,
    TokenResponse,
    UserResponse,
    ChangePasswordRequest,
)
from app.services import auth_service
from app.services.audit_service import log_event

router = APIRouter(prefix="/auth", tags=["auth"])

# In-memory tracking of failed login timestamps: email -> list[datetime]
# Max 5 failed attempts per email within a 5-minute sliding window
_login_failures: dict[str, list[datetime]] = defaultdict(list)
MAX_LOGIN_FAILURES = 5
LOGIN_LOCKOUT_SECONDS = 300


def _check_and_record_login_failure(email: str, success: bool) -> None:
    now = datetime.now(timezone.utc)
    email_key = email.lower().strip()
    # Filter attempts within lockout window
    recent_attempts = [
        t for t in _login_failures[email_key]
        if (now - t).total_seconds() < LOGIN_LOCKOUT_SECONDS
    ]
    _login_failures[email_key] = recent_attempts

    if success:
        _login_failures.pop(email_key, None)
        return

    _login_failures[email_key].append(now)


@router.post(
    "/signup",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Register a new student account",
)
def signup(payload: SignupRequest, db: Session = Depends(get_db)) -> UserResponse:
    existing_user = auth_service.get_user_by_email(db, payload.email)
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="A user with this email address already exists",
        )

    user = auth_service.create_user(db, payload)
    return user


@router.post(
    "/login",
    response_model=TokenResponse,
    status_code=status.HTTP_200_OK,
    summary="Authenticate and receive JWT token",
)
def login(payload: LoginRequest, db: Session = Depends(get_db)) -> TokenResponse:
    email_key = payload.email.lower().strip()
    now = datetime.now(timezone.utc)
    recent_attempts = [
        t for t in _login_failures[email_key]
        if (now - t).total_seconds() < LOGIN_LOCKOUT_SECONDS
    ]
    _login_failures[email_key] = recent_attempts

    if len(recent_attempts) >= MAX_LOGIN_FAILURES:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Too many failed login attempts. Please wait 5 minutes before trying again.",
        )

    user = auth_service.authenticate_user(db, payload)
    if not user:
        _check_and_record_login_failure(payload.email, success=False)
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    _check_and_record_login_failure(payload.email, success=True)

    # Log admin logins in audit trail
    if user.role in ("head_admin", "college_admin"):
        log_event(
            db=db,
            action="admin_login",
            actor_user=user,
            target_college_id=user.college_id,
            details={"email": user.email, "role": user.role},
        )

    access_token = auth_service.create_access_token(subject=user.id)
    return TokenResponse(
        access_token=access_token,
        token_type="bearer",
        role=user.role,
        must_change_password=user.must_change_password,
        college_id=user.college_id,
    )


@router.post(
    "/change-password",
    status_code=status.HTTP_200_OK,
    summary="Change account password (required for temporary admin passwords)",
)
def change_password(
    payload: ChangePasswordRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict[str, str]:
    auth_service.change_user_password(
        db=db,
        user=current_user,
        current_password=payload.current_password,
        new_password=payload.new_password,
    )

    if current_user.role in ("head_admin", "college_admin"):
        log_event(
            db=db,
            action="password_change",
            actor_user=current_user,
            target_college_id=current_user.college_id,
            details={"email": current_user.email, "role": current_user.role},
        )

    return {"status": "ok", "message": "Password updated successfully."}


@router.get(
    "/me",
    response_model=UserResponse,
    status_code=status.HTTP_200_OK,
    summary="Get current authenticated user profile",
)
def get_me(current_user: User = Depends(get_current_user)) -> UserResponse:
    return current_user


@router.delete(
    "/me",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete current user account, profile, plans, and steps in one transaction",
)
def delete_me(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> None:
    auth_service.delete_user(db, current_user)

