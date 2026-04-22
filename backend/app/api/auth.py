"""
Authentication API endpoints for admin login
"""
from fastapi import APIRouter, Depends, HTTPException, status, Header
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from datetime import timedelta
from typing import Optional

from backend.app.models.auth import AdminLogin, Token, AdminProfile, AdminCreate
from backend.app.services.auth_service import AuthService, ACCESS_TOKEN_EXPIRE_MINUTES

router = APIRouter()
security = HTTPBearer()


async def get_current_admin(credentials: HTTPAuthorizationCredentials = Depends(security)) -> dict:
    """Dependency to get current authenticated admin"""
    token = credentials.credentials
    token_data = AuthService.verify_token(token)
    
    if token_data is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    admin = AuthService.get_admin(token_data["username"])
    if admin is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Admin not found",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    return admin


@router.post("/auth/login", response_model=Token)
async def login(admin_login: AdminLogin):
    """
    Admin login endpoint
    
    Default credentials:
    - Username: admin
    - Password: Admin@123
    """
    admin = AuthService.authenticate_admin(admin_login.username, admin_login.password)
    
    if not admin:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = AuthService.create_access_token(
        data={"sub": admin["username"]},
        expires_delta=access_token_expires
    )
    
    return Token(
        access_token=access_token,
        token_type="bearer",
        expires_in=ACCESS_TOKEN_EXPIRE_MINUTES * 60,  # seconds
        admin_username=admin["username"],
        admin_email=admin.get("email")
    )


@router.post("/auth/register", response_model=dict)
async def register_admin(
    admin_create: AdminCreate,
    current_admin: dict = Depends(get_current_admin)
):
    """
    Register a new admin (requires existing admin authentication)
    """
    try:
        new_admin = AuthService.create_admin(
            username=admin_create.username,
            email=admin_create.email,
            password=admin_create.password,
            full_name=admin_create.full_name
        )
        
        return {
            "message": "Admin created successfully",
            "username": new_admin["username"],
            "email": new_admin["email"]
        }
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.get("/auth/profile", response_model=AdminProfile)
async def get_profile(current_admin: dict = Depends(get_current_admin)):
    """Get current admin profile"""
    profile = AuthService.get_admin_profile(current_admin["username"])
    
    if not profile:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Profile not found"
        )
    
    return AdminProfile(**profile)


@router.post("/auth/verify")
async def verify_token_endpoint(current_admin: dict = Depends(get_current_admin)):
    """Verify if token is valid"""
    return {
        "valid": True,
        "username": current_admin["username"],
        "message": "Token is valid"
    }


@router.post("/auth/logout")
async def logout(current_admin: dict = Depends(get_current_admin)):
    """Logout endpoint (client should discard token)"""
    return {
        "message": "Logged out successfully",
        "username": current_admin["username"]
    }
