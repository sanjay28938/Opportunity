from fastapi import APIRouter, Body, Depends, HTTPException, Request, status
from fastapi.security import HTTPAuthorizationCredentials
from sqlalchemy.orm import Session

from app.api.deps import get_db, get_current_user, security
from app.models.user import User
from app.schemas.auth import (
    SignupRequest,
    LoginRequest,
    TokenResponse,
    UserResponse,
    ChangePasswordRequest,
    ChangePasswordResponse,
    LogoutRequest,
)
from app.services import auth_service
from app.services.audit_service import log_event
from app.services.rate_limit_service import (
    LOGIN_LOCKOUT_SECONDS,
    MAX_LOGIN_FAILURES_PER_IP,
    MAX_LOGIN_FAILURES_PER_PAIR,
    ThrottleUnavailableError,
    begin_login_attempt,
    complete_login_attempt,
    extract_client_ip,
    is_login_throttled,
    normalize_email_identifier,
    record_login_attempt,
)

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post(
    "/signup",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Register a new student account",
)
def signup(payload: SignupRequest, db: Session = Depends(get_db)) -> UserResponse:
    existing_user = auth_service.get_user_by_email(db, normalize_email_identifier(payload.email))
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
def login(request: Request, payload: LoginRequest, db: Session = Depends(get_db)) -> TokenResponse:
    client_ip = extract_client_ip(request)
    email_key = normalize_email_identifier(payload.email)

    try:
        allowed, attempt_ts = begin_login_attempt(client_ip, email_key)
    except ThrottleUnavailableError:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Authentication throttling service is temporarily unavailable. Please try again shortly.",
            headers={"Retry-After": "60"},
        )

    if not allowed:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Too many failed login attempts. Please wait 5 minutes before trying again.",
            headers={"Retry-After": str(LOGIN_LOCKOUT_SECONDS)},
        )

    user = auth_service.authenticate_user(db, payload)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    complete_login_attempt(client_ip, email_key, attempt_ts=attempt_ts, success=True)

    # Log admin logins in audit trail
    if user.role in ("head_admin", "college_admin"):
        log_event(
            db=db,
            action="admin_login",
            actor_user=user,
            target_college_id=user.college_id,
            details={"email": user.email, "role": user.role},
        )

    token_version = auth_service.get_user_token_version(db, user.id)
    access_token = auth_service.create_access_token(
        subject=user.id,
        token_version=token_version,
    )
    return TokenResponse(
        access_token=access_token,
        token_type="bearer",
        role=user.role,
        must_change_password=user.must_change_password,
        college_id=user.college_id,
    )


@router.post(
    "/change-password",
    response_model=ChangePasswordResponse,
    status_code=status.HTTP_200_OK,
    summary="Change account password (required for temporary admin passwords)",
)
def change_password(
    payload: ChangePasswordRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ChangePasswordResponse:
    new_version = auth_service.change_user_password(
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

    fresh_token = auth_service.create_access_token(
        subject=current_user.id,
        token_version=new_version,
    )
    return ChangePasswordResponse(
        status="ok",
        message="Password updated successfully.",
        access_token=fresh_token,
        token_type="bearer",
    )


@router.post(
    "/logout",
    status_code=status.HTTP_200_OK,
    summary="Revoke the current authentication token on the server",
)
def logout(
    payload: LogoutRequest | None = Body(default=None),
    credentials: HTTPAuthorizationCredentials = Depends(security),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict[str, str]:
    token_payload = auth_service.decode_access_token(credentials.credentials)
    if token_payload:
        auth_service.revoke_access_token(db, token_payload, current_user.id)
    if payload and payload.all_sessions:
        auth_service.invalidate_user_tokens(db, current_user.id)
    return {"status": "ok", "message": "Logged out successfully."}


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

