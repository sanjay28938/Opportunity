from datetime import datetime
import unicodedata
from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator

_COMMON_WEAK_PASSWORDS = frozenset(
    {
        "password",
        "password1",
        "password123",
        "12345678",
        "123456789",
        "qwerty123",
        "changeme",
        "letmein1",
        "admin123",
        "welcome1",
    }
)


def validate_password_policy(password: str) -> str:
    """Enforces NFKC-normalized weak/whitespace checks and explicit 72-byte UTF-8 bcrypt bound without silent truncation."""
    if not isinstance(password, str):
        raise ValueError("Password must be a valid string.")
    nfkc = unicodedata.normalize("NFKC", password)
    if not nfkc.strip():
        raise ValueError("Password cannot be empty or whitespace only.")
    if len(password) < 8:
        raise ValueError("Password must be at least 8 characters long.")
    if len(password) > 100 or len(password.encode("utf-8")) > 72:
        raise ValueError("Password cannot exceed 72 UTF-8 bytes.")
    if nfkc.strip().lower() in _COMMON_WEAK_PASSWORDS:
        raise ValueError("Password is too common. Please choose a stronger password.")
    return password


class SignupRequest(BaseModel):
    email: EmailStr = Field(..., max_length=255, description="Valid student email address")
    password: str = Field(
        ...,
        min_length=8,
        max_length=100,
        description="Password must be between 8 and 100 characters",
    )

    @field_validator("password")
    @classmethod
    def check_password_policy(cls, v: str) -> str:
        return validate_password_policy(v)
    full_name: str = Field(
        ...,
        min_length=2,
        max_length=100,
        description="Full name of the student",
    )
    university_registration_number: str = Field(
        ...,
        min_length=2,
        max_length=64,
        description="University registration number issued by institution",
    )
    college_code: str = Field(
        ...,
        min_length=2,
        max_length=30,
        description="College invite code (e.g. CAMPUS-2026)",
    )
    consent_given: bool = Field(
        ...,
        description="Consent allowing college and platform admin to view academic progress",
    )

    @field_validator("university_registration_number")
    @classmethod
    def check_reg_number(cls, v: str) -> str:
        from app.services.admission_service import normalize_registration_number

        return normalize_registration_number(v)


class LoginRequest(BaseModel):
    email: EmailStr = Field(..., max_length=255)
    password: str = Field(..., min_length=1, max_length=100)


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    role: str
    must_change_password: bool = False
    college_id: int | None = None
    admission_status: str = "APPROVED"
    university_registration_number: str | None = None
    # Batch F (D5): opaque rotating refresh token (raw value returned once;
    # only its SHA-256 hash is stored server-side) + access-token lifetime.
    refresh_token: str | None = None
    expires_in: int | None = None


class UserResponse(BaseModel):
    id: int
    email: EmailStr
    full_name: str
    role: str
    university_registration_number: str | None = None
    admission_status: str = "APPROVED"
    college_id: int | None = None
    college_name: str | None = None
    consent_given: bool = False
    must_change_password: bool = False
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class ChangePasswordRequest(BaseModel):
    current_password: str = Field(..., min_length=1, max_length=100)
    new_password: str = Field(..., min_length=8, max_length=100)

    @field_validator("new_password")
    @classmethod
    def check_new_password_policy(cls, v: str) -> str:
        return validate_password_policy(v)


class ChangePasswordResponse(BaseModel):
    status: str
    message: str
    access_token: str
    token_type: str = "bearer"
    refresh_token: str | None = None


class LogoutRequest(BaseModel):
    all_sessions: bool = False
    # Batch F (D5): when supplied, the whole refresh-token family for the
    # current login session is revoked server-side.
    refresh_token: str | None = None
    model_config = ConfigDict(extra="forbid")


class RefreshRequest(BaseModel):
    refresh_token: str


class PasswordResetRequest(BaseModel):
    email: str


class PasswordResetConfirmRequest(BaseModel):
    token: str
    new_password: str


class PasswordResetResponse(BaseModel):
    detail: str
    # Only populated in test environments or when the explicit dev opt-in is
    # enabled (PASSWORD_RESET_EXPOSE_TOKEN_IN_DEV); always None in staging/
    # production profiles (delivery channel is out-of-band).
    reset_token: str | None = None


