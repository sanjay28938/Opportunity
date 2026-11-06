from datetime import datetime, timedelta, timezone
import bcrypt
import jwt
from sqlalchemy.orm import Session
from sqlalchemy import select, func

from app.config import settings
from app.models.user import User
from app.schemas.auth import SignupRequest, LoginRequest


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



def create_access_token(subject: str | int, expires_delta: timedelta | None = None) -> str:
    """Creates a signed JWT access token for authentication."""
    expire = datetime.now(timezone.utc) + (
        expires_delta or timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    )
    to_encode = {
        "sub": str(subject),
        "exp": expire,
        "iat": datetime.now(timezone.utc),
    }
    return jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)


def decode_access_token(token: str) -> dict | None:
    """Decodes and validates a JWT access token, returning its payload."""
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        return payload
    except (jwt.PyJWTError, ValueError):
        return None


def get_user_by_email(db: Session, email: str) -> User | None:
    """Retrieves a user by email address."""
    statement = select(User).where(User.email == email.lower().strip())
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

    normalized_email = signup_data.email.lower().strip()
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
) -> None:
    """Verifies existing credentials, updates password hash, and clears must_change_password flag."""
    if not verify_password(current_password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Current password is incorrect.",
        )
    if len(new_password) < 8:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="New password must be at least 8 characters long.",
        )
    user.hashed_password = hash_password(new_password)
    user.must_change_password = False
    db.commit()
    db.refresh(user)


def authenticate_user(db: Session, login_data: LoginRequest) -> User | None:
    """Authenticates credentials, returning the user on success or None on failure."""
    user = get_user_by_email(db, login_data.email)
    if not user:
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

