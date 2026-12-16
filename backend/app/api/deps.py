from fastapi import Depends, HTTPException, Request, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session

from app.config import settings
from app.database import get_db
from app.models.user import User
from app.services.auth_service import (
    decode_access_token,
    get_user_by_id,
    get_user_token_version,
    is_token_revoked,
)
from app.services import plan_service

security = HTTPBearer(auto_error=False)


def get_current_user(
    request: Request,
    credentials: HTTPAuthorizationCredentials | None = Depends(security),
    db: Session = Depends(get_db),
) -> User:
    """Dependency that authenticates the Bearer token and returns the current user."""
    if not credentials:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required",
            headers={"WWW-Authenticate": "Bearer"},
        )

    token = credentials.credentials
    payload = decode_access_token(token)
    if not payload or "sub" not in payload:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
            headers={"WWW-Authenticate": "Bearer"},
        )

    try:
        user_id = int(payload["sub"])
    except (ValueError, TypeError):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Malformed token claims",
            headers={"WWW-Authenticate": "Bearer"},
        )

    if is_token_revoked(db, str(payload.get("jti") or "")):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token has been revoked",
            headers={"WWW-Authenticate": "Bearer"},
        )

    user = get_user_by_id(db, user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User no longer exists",
            headers={"WWW-Authenticate": "Bearer"},
        )

    current_tv = get_user_token_version(db, user.id)
    if payload.get("tv") != current_tv:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token has been invalidated",
            headers={"WWW-Authenticate": "Bearer"},
        )

    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Account is deactivated. Please contact your administrator.",
        )

    # Forced password change gate
    if user.must_change_password:
        path = request.url.path
        if not (path.endswith("/auth/change-password") or path.endswith("/auth/me") or path.endswith("/auth/logout")):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Password change required before accessing other resources.",
            )

    # Student admission approval gate: unapproved/rejected/suspended students
    # may only inspect their own admission status or perform basic account actions.
    if user.role == "student" and getattr(user, "admission_status", "APPROVED") != "APPROVED":
        path = request.url.path
        allowed_pending = (
            path.endswith("/auth/me")
            or path.endswith("/auth/logout")
            or path.endswith("/auth/refresh")
            or path.endswith("/auth/change-password")
            or path.endswith("/admission/status")
        )
        if not allowed_pending:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=(
                    f"Account admission status is '{user.admission_status}'. "
                    "Head Admin approval is required before accessing onboarding, diagnostics, or learning resources."
                ),
            )

    return user


def check_plan_generation_rate_limit(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> User:
    """Dependency enforcing daily plan generation quota per user."""
    today_count = plan_service.count_today_plans_for_user(db, current_user.id)
    if today_count >= settings.MAX_PLANS_PER_USER_PER_DAY:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail=f"Daily plan generation limit reached ({settings.MAX_PLANS_PER_USER_PER_DAY} plans per day). Please try again tomorrow.",
        )
    return current_user


def require_role(allowed_roles: list[str]):
    """Returns a dependency ensuring current_user belongs to one of allowed_roles."""
    def role_dependency(current_user: User = Depends(get_current_user)) -> User:
        if current_user.role not in allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Access forbidden: requires role in {allowed_roles}, but current role is '{current_user.role}'.",
            )
        return current_user
    return role_dependency


require_student = require_role(["student"])
require_college_admin = require_role(["college_admin"])
require_head_admin = require_role(["head_admin"])
require_admin = require_role(["college_admin", "head_admin"])
require_hr = require_role(["hr", "head_admin"])
require_hr_or_admin = require_role(["hr", "head_admin", "college_admin"])


