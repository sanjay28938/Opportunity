import logging
from fastapi import APIRouter, Body, Depends, HTTPException, Request, status
from fastapi.security import HTTPAuthorizationCredentials
from sqlalchemy.orm import Session

from app.api.deps import get_db, get_current_user, security
from app.models.user import User
from app.config import TEST_ENVIRONMENTS, settings
from app.schemas.auth import (
    SignupRequest,
    LoginRequest,
    TokenResponse,
    UserResponse,
    ChangePasswordRequest,
    ChangePasswordResponse,
    LogoutRequest,
    RefreshRequest,
    PasswordResetRequest,
    PasswordResetConfirmRequest,
    PasswordResetResponse,
)
from app.services import auth_service, email_service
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
logger = logging.getLogger("opportunity.auth_api")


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
            detail="Registration could not be completed. Please verify your details and try again.",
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
    # Batch F (D5): every login starts a new refresh-token family.
    refresh_token = auth_service.create_refresh_token(db, user.id)
    return TokenResponse(
        access_token=access_token,
        token_type="bearer",
        role=user.role,
        must_change_password=user.must_change_password,
        college_id=user.college_id,
        admission_status=getattr(user, "admission_status", "APPROVED"),
        university_registration_number=getattr(user, "university_registration_number", None),
        refresh_token=refresh_token,
        expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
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
    # Batch F (D5): password change revoked all prior refresh families
    # (inside change_user_password via invalidate_user_tokens); issue a
    # fresh family for the continuing session.
    fresh_refresh = auth_service.create_refresh_token(db, current_user.id)
    return ChangePasswordResponse(
        status="ok",
        message="Password updated successfully.",
        access_token=fresh_token,
        token_type="bearer",
        refresh_token=fresh_refresh,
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
    if payload and payload.refresh_token:
        # Batch F (D5): kill the whole refresh family for this session.
        auth_service.revoke_refresh_family(db, payload.refresh_token)
    if payload and payload.all_sessions:
        auth_service.invalidate_user_tokens(db, current_user.id)
    return {"status": "ok", "message": "Logged out successfully."}


@router.post(
    "/refresh",
    response_model=TokenResponse,
    status_code=status.HTTP_200_OK,
    summary="Rotate a refresh token and receive a fresh access token (Batch F, D5)",
)
def refresh_access_token(payload: RefreshRequest, db: Session = Depends(get_db)) -> TokenResponse:
    rotated = auth_service.rotate_refresh_token(db, payload.refresh_token)
    if rotated is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired refresh token.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token, refresh_token, user = rotated
    return TokenResponse(
        access_token=access_token,
        token_type="bearer",
        role=user.role,
        must_change_password=user.must_change_password,
        college_id=user.college_id,
        admission_status=getattr(user, "admission_status", "APPROVED"),
        university_registration_number=getattr(user, "university_registration_number", None),
        refresh_token=refresh_token,
        expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
    )


_PASSWORD_RESET_GENERIC_DETAIL = "If an account exists for that email, password reset instructions have been issued."


@router.post(
    "/password-reset/request",
    response_model=PasswordResetResponse,
    status_code=status.HTTP_200_OK,
    summary="Request a password reset token (enumeration-safe, Batch F D12)",
)
def password_reset_request(
    request: Request, payload: PasswordResetRequest, db: Session = Depends(get_db)
) -> PasswordResetResponse:
    client_ip = extract_client_ip(request)
    throttle_key = "password-reset:" + normalize_email_identifier(payload.email)
    try:
        throttled = is_login_throttled(client_ip, throttle_key)
    except ThrottleUnavailableError:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Password reset is temporarily unavailable. Please try again shortly.",
            headers={"Retry-After": "60"},
        ) from None
    if throttled:
        # Enumeration-safe: identical response, no token created.
        return PasswordResetResponse(detail=_PASSWORD_RESET_GENERIC_DETAIL)
    record_login_attempt(client_ip, throttle_key, success=False)
    raw_token = auth_service.request_password_reset(db, payload.email)
    if raw_token:
        try:
            email_service.send_password_reset_email(
                to_email=payload.email,
                raw_token=raw_token,
                expires_minutes=settings.PASSWORD_RESET_TOKEN_EXPIRE_MINUTES,
            )
        except email_service.EmailDeliveryError as exc:
            # Never expose delivery failure or token details to caller (anti-enumeration).
            logger.warning(
                "Password reset email delivery failed (%s); returning generic anti-enumeration response.",
                exc,
            )
    expose_token = email_service.is_token_response_echo_allowed()
    return PasswordResetResponse(
        detail=_PASSWORD_RESET_GENERIC_DETAIL,
        reset_token=raw_token if expose_token else None,
    )


@router.post(
    "/password-reset/confirm",
    status_code=status.HTTP_200_OK,
    summary="Consume a password reset token and set a new password (Batch F D12)",
)
def password_reset_confirm(
    request: Request, payload: PasswordResetConfirmRequest, db: Session = Depends(get_db)
) -> dict[str, str]:
    client_ip = extract_client_ip(request)
    throttle_key = "password-reset-confirm:anonymous"
    try:
        throttled = is_login_throttled(client_ip, throttle_key)
    except ThrottleUnavailableError:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Password reset is temporarily unavailable. Please try again shortly.",
            headers={"Retry-After": "60"},
        ) from None
    if throttled:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Too many attempts. Please try again shortly.",
            headers={"Retry-After": str(LOGIN_LOCKOUT_SECONDS)},
        )
    if not auth_service.confirm_password_reset(db, payload.token, payload.new_password):
        record_login_attempt(client_ip, throttle_key, success=False)
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid or expired password reset token.",
        )
    return {"status": "ok", "message": "Password updated successfully. Please sign in again."}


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

