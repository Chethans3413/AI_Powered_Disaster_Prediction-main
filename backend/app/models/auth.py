"""
Authentication models and schemas for admin login
"""
from pydantic import BaseModel, EmailStr, validator
from typing import Optional
from datetime import datetime
import re


class AdminLogin(BaseModel):
    """Admin login request model"""
    username: str
    password: str

    @validator('username')
    def username_must_not_be_empty(cls, v):
        if not v or not v.strip():
            raise ValueError('Username cannot be empty')
        return v.strip()


class AdminCreate(BaseModel):
    """Admin creation model"""
    username: str
    email: EmailStr
    password: str
    full_name: Optional[str] = None

    @validator('password')
    def password_strength(cls, v):
        if len(v) < 8:
            raise ValueError('Password must be at least 8 characters long')
        if not re.search(r'[A-Z]', v):
            raise ValueError('Password must contain at least one uppercase letter')
        if not re.search(r'[a-z]', v):
            raise ValueError('Password must contain at least one lowercase letter')
        if not re.search(r'[0-9]', v):
            raise ValueError('Password must contain at least one digit')
        return v


class Token(BaseModel):
    """JWT token response model"""
    access_token: str
    token_type: str = "bearer"
    expires_in: int
    admin_username: str
    admin_email: Optional[str] = None


class TokenData(BaseModel):
    """Token data for validation"""
    username: Optional[str] = None
    exp: Optional[datetime] = None


class AdminProfile(BaseModel):
    """Admin profile response"""
    username: str
    email: EmailStr
    full_name: Optional[str] = None
    created_at: datetime
    last_login: Optional[datetime] = None
    is_active: bool = True
