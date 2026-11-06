from datetime import datetime
from pydantic import BaseModel, ConfigDict, EmailStr, Field


class SignupRequest(BaseModel):
    email: EmailStr = Field(..., max_length=255, description="Valid student email address")
    password: str = Field(
        ...,
        min_length=8,
        max_length=100,
        description="Password must be between 8 and 100 characters",
    )
    full_name: str = Field(
        ...,
        min_length=2,
        max_length=100,
        description="Full name of the student",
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


class LoginRequest(BaseModel):
    email: EmailStr = Field(..., max_length=255)
    password: str = Field(..., min_length=1, max_length=100)


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    role: str
    must_change_password: bool = False
    college_id: int | None = None


class UserResponse(BaseModel):
    id: int
    email: EmailStr
    full_name: str
    role: str
    college_id: int | None = None
    college_name: str | None = None
    consent_given: bool = False
    must_change_password: bool = False
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class ChangePasswordRequest(BaseModel):
    current_password: str = Field(..., min_length=1, max_length=100)
    new_password: str = Field(..., min_length=8, max_length=100)

