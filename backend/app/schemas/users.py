"""
User & Auth Schemas
---------------------
Pydantic models for /api/v1/users and /api/v1/auth endpoints.
"""

from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, Field, EmailStr


# ── Auth Schemas ──────────────────────────────────────────────────────────────

class LoginRequest(BaseModel):
    username: str = Field(..., min_length=1)
    password: str = Field(..., min_length=1)


class AdminLoginRequest(BaseModel):
    username: str = Field(..., min_length=1)
    password: str = Field(..., min_length=6)


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in: int = 3600  # seconds


# ── User Schemas ──────────────────────────────────────────────────────────────

class UserCreate(BaseModel):
    """Register a new user."""
    username: str = Field(..., min_length=3, max_length=50)
    email: Optional[str] = None
    password: str = Field(..., min_length=6)
    full_name: Optional[str] = None
    phone: Optional[str] = None
    location_lat: Optional[float] = None
    location_lon: Optional[float] = None


class UserUpdate(BaseModel):
    """Update user profile."""
    full_name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    location_lat: Optional[float] = None
    location_lon: Optional[float] = None
    notification_preferences: Optional[dict] = None


class UserResponse(BaseModel):
    """Public user profile (no password)."""
    user_id: str
    username: str
    email: Optional[str] = None
    full_name: Optional[str] = None
    phone: Optional[str] = None
    location_lat: Optional[float] = None
    location_lon: Optional[float] = None
    created_at: Optional[datetime] = None
    is_active: bool = True


class UserListResponse(BaseModel):
    users: List[UserResponse]
    total: int


# ── Emergency Contact Schemas ─────────────────────────────────────────────────

class EmergencyContactCreate(BaseModel):
    name: str = Field(..., min_length=1)
    phone: str = Field(..., min_length=7)
    relationship: Optional[str] = None
    email: Optional[str] = None
    is_primary: bool = False


class EmergencyContactResponse(EmergencyContactCreate):
    contact_id: str
    created_at: Optional[datetime] = None


# ── Notification Schemas ──────────────────────────────────────────────────────

class NotificationPreferencesUpdate(BaseModel):
    email_alerts: bool = True
    sms_alerts: bool = False
    in_app_alerts: bool = True
    alert_threshold: str = Field(default="high", pattern="^(low|medium|high|critical)$")
    disaster_types: List[str] = Field(default=["flood", "hurricane", "earthquake", "fire"])
