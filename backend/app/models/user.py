"""
User data models for storing contact information and preferences
"""
from typing import Optional
from pydantic import BaseModel, EmailStr, Field
from datetime import datetime


class UserProfile(BaseModel):
    """User profile with contact information"""
    user_id: str
    name: str
    email: EmailStr
    phone: str
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    

class NotificationPreferences(BaseModel):
    """User notification preferences"""
    user_id: str
    enabled: bool = True
    email_alerts: bool = True
    sms_alerts: bool = False
    push_notifications: bool = True
    severity_threshold: str = "medium"  # low, medium, high, critical
    quiet_hours_enabled: bool = False
    quiet_hours_start: str = "22:00"
    quiet_hours_end: str = "07:00"
    updated_at: datetime = Field(default_factory=datetime.utcnow)


class UserData(BaseModel):
    """Complete user data including profile and preferences"""
    profile: UserProfile
    preferences: NotificationPreferences


class UserProfileCreate(BaseModel):
    """Request model for creating user profile"""
    name: str = Field(..., min_length=1, max_length=100)
    email: EmailStr
    phone: str = Field(..., pattern=r'^\+?[1-9]\d{1,14}$')  # E.164 format


class UserProfileUpdate(BaseModel):
    """Request model for updating user profile"""
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    email: Optional[EmailStr] = None
    phone: Optional[str] = Field(None, pattern=r'^\+?[1-9]\d{1,14}$')


class NotificationPreferencesUpdate(BaseModel):
    """Request model for updating notification preferences"""
    enabled: Optional[bool] = None
    email_alerts: Optional[bool] = None
    sms_alerts: Optional[bool] = None
    push_notifications: Optional[bool] = None
    severity_threshold: Optional[str] = Field(None, pattern=r'^(low|medium|high|critical)$')
    quiet_hours_enabled: Optional[bool] = None
    quiet_hours_start: Optional[str] = Field(None, pattern=r'^\d{2}:\d{2}$')
    quiet_hours_end: Optional[str] = Field(None, pattern=r'^\d{2}:\d{2}$')

