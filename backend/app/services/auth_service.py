from datetime import datetime, timedelta, timezone
import hashlib
import logging
import secrets
import uuid
import bcrypt
import jwt
from sqlalchemy.orm import Session
from sqlalchemy import delete, select, func

from app.config import settings
from app.models.auth_security import (
    PasswordResetToken,
    RefreshToken,
    RevokedToken,
    UserTokenState,
)

logger = logging.getLogger("opportunity.auth_service")
from app.models.user import User
from app.schemas.auth import SignupRequest, LoginRequest, validate_password_policy
from app.services.rate_limit_service import normalize_email_identifier

# Precomputed valid bcrypt hash used to equalize authentication timing when user does not exist
_DUMMY_BCRYPT_HASH = bcrypt.hashpw(b"opportunity_ai_dummy_timing_pad", bcrypt.gensalt()).decode("utf-8")


def hash_password(plain_password: str) -> str:
    """Hashes a plaintext password using bcrypt with auto-generated salt (max 72 bytes)."""
    salt = bcrypt.gensalt()
    # bcrypt truncates at 72 bytes; slicing bytes prevents library errors on multi-byte chars
    pw_bytes = plain_password.encode("utf-8")[:72]
    hashed = bcrypt.hashpw(pw_bytes, salt)
    return hashed.decode("utf-8")


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verifies a plaintext password against its bcrypt hash."""
    pw_bytes = plain_password.encode("utf-8")[:72]
    return bcrypt.checkpw(
        pw_bytes,
        hashed_password.encode("utf-8"),
    )



def create_access_token(
    subject: str | int,
    expires_delta: timedelta | None = None,
    token_version: int = 1,
    jti: str | None = None,
) -> str:
    """Creates a signed JWT access token with jti and token_version for revocation enforcement."""
    now = datetime.now(timezone.utc)
    expire = now + (
        expires_delta or timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    )
    to_encode = {
        "sub": str(subject),
        "jti": jti or uuid.uuid4().hex,
        "tv": int(token_version),
        "typ": "access",
        "exp": expire,
        "iat": now,
    }
    return jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)


def decode_access_token(token: str) -> dict | None:
    """Decodes and validates a JWT access token, enforcing signature and required security claims."""
    try:
        payload = jwt.decode(
            token,
            settings.SECRET_KEY,
            algorithms=[settings.ALGORITHM],
            options={"require": ["sub", "exp", "iat", "jti", "tv"]},
        )
    except (jwt.PyJWTError, ValueError):
        return None

    if payload.get("typ") not in (None, "access"):
        return None
    jti = payload.get("jti")
    tv = payload.get("tv")
    if not isinstance(jti, str) or not jti.strip():
        return None
    if isinstance(tv, bool) or not isinstance(tv, int) or tv < 1:
        return None
    return payload


def get_user_token_version(db: Session, user_id: int) -> int:
    """Returns the user's current active JWT version (defaults to 1 before any password reset/invalidation)."""
    stmt = select(UserTokenState.token_version).where(UserTokenState.user_id == user_id)
    version = db.execute(stmt).scalar_one_or_none()
    return int(version) if version is not None else 1


def invalidate_user_tokens(db: Session, user_id: int, commit: bool = True) -> int:
    """Increments the user's token version so all previously issued JWTs immediately fail verification."""
    stmt = select(UserTokenState).where(UserTokenState.user_id == user_id)
    state = db.execute(stmt).scalar_one_or_none()
    now = datetime.now(timezone.utc)
    if state is None:
        state = UserTokenState(user_id=user_id, token_version=2, updated_at=now)
        db.add(state)
    else:
        state.token_version = int(state.token_version) + 1
        state.updated_at = now
    # Batch F (D5): token-version invalidation also kills every refresh
    # family so rotated-out sessions cannot resurrect access tokens.
    revoke_user_refresh_tokens(db, user_id, commit=False)
    if commit:
        db.commit()
        db.refresh(state)
    else:
        db.flush()
    return int(state.token_version)


def is_token_revoked(db: Session, jti: str) -> bool:
    """Checks whether a token JTI has been explicitly revoked (e.g., via /auth/logout)."""
    if not jti:
        return True
    stmt = select(RevokedToken.id).where(RevokedToken.jti == jti)
    return db.execute(stmt).scalar_one_or_none() is not None


def revoke_access_token(db: Session, payload: dict, user_id: int) -> None:
    """Persists a revoked JWT identifier for its remaining lifetime and prunes stale entries."""
    jti = str(payload.get("jti") or "").strip()
    if not jti:
        return

    now = datetime.now(timezone.utc)
    exp_raw = payload.get("exp")
    if isinstance(exp_raw, (int, float)) and not isinstance(exp_raw, bool):
        expires_at = datetime.fromtimestamp(float(exp_raw), tz=timezone.utc)
    else:
        expires_at = now + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)

    db.execute(
        delete(RevokedToken)
        .where(
            RevokedToken.user_id == user_id,
            RevokedToken.expires_at < now,
        )
        .execution_options(synchronize_session=False)
    )

    existing = db.execute(
        select(RevokedToken.id).where(RevokedToken.jti == jti)
    ).scalar_one_or_none()
    if existing is None:
        db.add(
            RevokedToken(
                jti=jti,
                user_id=user_id,
                expires_at=expires_at,
                revoked_at=now,
            )
        )
    db.commit()


# ---------------------------------------------------------------------------
# Batch F (D5/D12): opaque rotating refresh tokens + password-reset tokens.
# Raw token values exist only in the API response that creates them; the DB
# stores SHA-256 hashes exclusively.
# ---------------------------------------------------------------------------

def _hash_opaque_token(raw_token: str) -> str:
    return hashlib.sha256(raw_token.encode("utf-8")).hexdigest()


def _as_utc(value: datetime) -> datetime:
    return value if value.tzinfo is not None else value.replace(tzinfo=timezone.utc)


def _new_refresh_record(db: Session, user_id: int, family_id: str) -> tuple[str, RefreshToken]:
    raw_token = secrets.token_urlsafe(48)
    record = RefreshToken(
        user_id=user_id,
        family_id=family_id,
        token_hash=_hash_opaque_token(raw_token),
        expires_at=datetime.now(timezone.utc) + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS),
    )
    db.add(record)
    db.flush()
    return raw_token, record


def create_refresh_token(db: Session, user_id: int, family_id: str | None = None) -> str:
    """Creates a new refresh-token family (or extends one) and returns the raw token."""
    raw_token, _record = _new_refresh_record(db, user_id, family_id or uuid.uuid4().hex)
    db.commit()
    return raw_token


def _revoke_family_rows(db: Session, family_id: str, now: datetime) -> None:
    rows = db.execute(
        select(RefreshToken).where(RefreshToken.family_id == family_id)
    ).scalars().all()
    for row in rows:
        if row.revoked_at is None:
            row.revoked_at = now


def revoke_user_refresh_tokens(db: Session, user_id: int, commit: bool = True) -> None:
    """Revokes every live refresh token for a user (all devices/families)."""
    now = datetime.now(timezone.utc)
    rows = db.execute(
        select(RefreshToken).where(
            RefreshToken.user_id == user_id,
            RefreshToken.revoked_at.is_(None),
        )
    ).scalars().all()
    for row in rows:
        row.revoked_at = now
    if commit:
        db.commit()
    else:
        db.flush()


def revoke_refresh_family(db: Session, raw_token: str, commit: bool = True) -> None:
    """Revokes the whole token family a raw refresh token belongs to (logout)."""
    if not raw_token:
        return
    record = db.execute(
        select(RefreshToken).where(RefreshToken.token_hash == _hash_opaque_token(raw_token))
    ).scalar_one_or_none()
    if record is None:
        return
    _revoke_family_rows(db, record.family_id, datetime.now(timezone.utc))
    if commit:
        db.commit()
    else:
        db.flush()


def rotate_refresh_token(db: Session, raw_token: str) -> tuple[str, str, User] | None:
    """Rotates a refresh token. Returns (new_access, new_refresh, user) or None.

    Replay detection: presenting an already-rotated token (revoked WITH a
    replacement) is treated as theft — the entire family is revoked.
    Presenting a merely revoked/expired/unknown token is a plain failure.
    """
    if not raw_token:
        return None
    record = db.execute(
        select(RefreshToken).where(RefreshToken.token_hash == _hash_opaque_token(raw_token))
    ).scalar_one_or_none()
    if record is None:
        return None
    now = datetime.now(timezone.utc)
    if record.revoked_at is not None:
        if record.replaced_by_id is not None:
            logger.warning("Refresh-token replay detected; revoking family for user_id=%s", record.user_id)
            _revoke_family_rows(db, record.family_id, now)
            db.commit()
        return None
    if _as_utc(record.expires_at) <= now:
        return None
    user = get_user_by_id(db, record.user_id)
    if user is None or not user.is_active:
        return None
    new_raw, new_record = _new_refresh_record(db, user.id, record.family_id)
    record.revoked_at = now
    record.replaced_by_id = new_record.id
    access_token = create_access_token(
        subject=user.id,
        token_version=get_user_token_version(db, user.id),
    )
    db.commit()
    return access_token, new_raw, user


def request_password_reset(db: Session, email: str) -> str | None:
    """Creates a single-use reset token for an existing active user.

    Returns the raw token, or None for unknown/inactive emails and when the
    hourly creation cap is hit. Callers must respond identically in all
    cases (enumeration-safe). At most 3 tokens per user per hour.
    """
    user = get_user_by_email(db, normalize_email_identifier(email))
    if user is None or not user.is_active:
        # Timing pad so unknown-email responses resemble known-email ones.
        hashlib.sha256(secrets.token_bytes(32)).hexdigest()
        return None
    now = datetime.now(timezone.utc)
    cutoff = now - timedelta(hours=1)
    recent = db.execute(
        select(PasswordResetToken.created_at)
        .where(PasswordResetToken.user_id == user.id)
        .order_by(PasswordResetToken.created_at.desc())
        .limit(10)
    ).scalars().all()
    if sum(1 for created in recent if _as_utc(created) > cutoff) >= 3:
        return None
    raw_token = secrets.token_urlsafe(48)
    db.add(
        PasswordResetToken(
            user_id=user.id,
            token_hash=_hash_opaque_token(raw_token),
            expires_at=now + timedelta(minutes=settings.PASSWORD_RESET_TOKEN_EXPIRE_MINUTES),
        )
    )
    db.commit()
    return raw_token


def confirm_password_reset(db: Session, raw_token: str, new_password: str) -> bool:
    """Consumes a reset token and sets a new password. Returns False for
    unknown/used/expired tokens (callers answer generically). On success all
    sessions are invalidated (token_version bump + refresh families revoked).
    """
    record = db.execute(
        select(PasswordResetToken).where(
            PasswordResetToken.token_hash == _hash_opaque_token(raw_token or "")
        )
    ).scalar_one_or_none()
    now = datetime.now(timezone.utc)
    if record is None or record.used_at is not None or _as_utc(record.expires_at) <= now:
        return False
    user = get_user_by_id(db, record.user_id)
    if user is None or not user.is_active:
        return False
    try:
        validate_password_policy(new_password)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc
    user.hashed_password = hash_password(new_password)
    user.must_change_password = False
    record.used_at = now
    invalidate_user_tokens(db, user.id, commit=False)
    db.commit()
    return True


def get_user_by_email(db: Session, email: str) -> User | None:
    """Retrieves a user by normalized email address."""
    statement = select(User).where(User.email == normalize_email_identifier(email))
    return db.execute(statement).scalar_one_or_none()


def get_user_by_id(db: Session, user_id: int) -> User | None:
    """Retrieves a user by primary key ID."""
    statement = select(User).where(User.id == user_id)
    return db.execute(statement).scalar_one_or_none()


from fastapi import HTTPException, status
from app.models.college import College


def create_user(db: Session, signup_data: SignupRequest) -> User:
    """Creates a new student account in PENDING_APPROVAL state for Head Admin review."""
    from app.models.admission import ADMISSION_STATUS_PENDING
    from app.services import admission_service

    # 1. Mandatory student consent check
    if not signup_data.consent_given:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Academic data sharing consent is mandatory to register as a student.",
        )

    code_upper = signup_data.college_code.strip().upper()
    if len(code_upper) < 2:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Please provide a valid college or campus code.",
        )

    reg_no = admission_service.normalize_registration_number(
        signup_data.university_registration_number
    )
    normalized_email = normalize_email_identifier(signup_data.email)
    user = User(
        email=normalized_email,
        full_name=signup_data.full_name.strip(),
        hashed_password=hash_password(signup_data.password),
        role="student",
        university_registration_number=reg_no,
        admission_status=ADMISSION_STATUS_PENDING,
        college_id=None,
        consent_given=True,
        consent_timestamp=datetime.now(timezone.utc),
        must_change_password=False,
    )
    db.add(user)
    db.flush()

    admission_service.create_application_for_signup(
        db,
        user=user,
        submitted_college_code=code_upper,
        university_registration_number=reg_no,
        commit=False,
    )
    db.commit()
    db.refresh(user)
    return user


def change_user_password(
    db: Session, user: User, current_password: str, new_password: str
) -> int:
    """Verifies existing credentials, updates password hash, clears flag, and invalidates prior tokens."""
    if not verify_password(current_password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Current password is incorrect.",
        )
    try:
        validate_password_policy(new_password)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc
    user.hashed_password = hash_password(new_password)
    user.must_change_password = False
    new_version = invalidate_user_tokens(db, user.id, commit=False)
    db.commit()
    db.refresh(user)
    return new_version


def authenticate_user(db: Session, login_data: LoginRequest) -> User | None:
    """Authenticates credentials in near-constant time, returning User or None."""
    user = get_user_by_email(db, login_data.email)
    if not user:
        # Equalize bcrypt work to resist timing-based email enumeration
        verify_password(login_data.password, _DUMMY_BCRYPT_HASH)
        return None
    if not verify_password(login_data.password, user.hashed_password):
        return None
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Account is deactivated. Please contact your administrator.",
        )
    return user


def delete_user(db: Session, user: User) -> None:
    """Permanently deletes a user and cascades deletion to profile, plans, and steps."""
    db.delete(user)
    db.commit()

