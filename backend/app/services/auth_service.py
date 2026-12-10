from datetime import datetime, timedelta, timezone
import uuid
import bcrypt
import jwt
from sqlalchemy.orm import Session
from sqlalchemy import delete, select, func

from app.config import settings
from app.models.auth_security import RevokedToken, UserTokenState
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
    """Creates a new student user after validating mandatory consent and college invite code."""
    # 1. Mandatory student consent check
    if not signup_data.consent_given:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Academic data sharing consent is mandatory to register as a student.",
        )

    # 2. Mandatory college invite code validation
    code = signup_data.college_code.strip().upper()
    stmt = select(College).where(func.upper(College.college_code) == code, College.status == "active")
    college = db.execute(stmt).scalar_one_or_none()
    if not college:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid or inactive college invite code '{signup_data.college_code}'. Please obtain a valid code from your college.",
        )

    normalized_email = normalize_email_identifier(signup_data.email)
    user = User(
        email=normalized_email,
        full_name=signup_data.full_name.strip(),
        hashed_password=hash_password(signup_data.password),
        role="student",
        college_id=college.id,
        consent_given=True,
        consent_timestamp=datetime.now(timezone.utc),
        must_change_password=False,
    )
    db.add(user)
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

