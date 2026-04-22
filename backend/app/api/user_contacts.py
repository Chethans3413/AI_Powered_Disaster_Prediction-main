"""
User Contacts API endpoints
"""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, EmailStr
from typing import Optional, List
import logging

from backend.app.services.user_contacts_service import user_contacts_service

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/users", tags=["users"])


# ==================== REQUEST/RESPONSE MODELS ====================

class UserRegistrationRequest(BaseModel):
    name: str
    email: Optional[EmailStr] = None
    phone: Optional[str] = None
    enable_email: bool = True
    enable_sms: bool = True
    severity_threshold: str = "moderate"  # low, moderate, high, critical


class UserUpdateRequest(BaseModel):
    name: Optional[str] = None
    email: Optional[EmailStr] = None
    phone: Optional[str] = None
    enable_email: Optional[bool] = None
    enable_sms: Optional[bool] = None
    severity_threshold: Optional[str] = None


# ==================== API ENDPOINTS ====================

@router.post("/register")
async def register_user(request: UserRegistrationRequest):
    """
    Register user for disaster notifications
    
    This endpoint allows users to register their contact information
    to receive disaster alerts via email and/or SMS.
    
    Example:
    ```json
    {
        "name": "John Doe",
        "email": "john@example.com",
        "phone": "+919876543210",
        "enable_email": true,
        "enable_sms": true,
        "severity_threshold": "moderate"
    }
    ```
    """
    try:
        result = user_contacts_service.register_user(request.dict())
        
        if not result["success"]:
            raise HTTPException(status_code=500, detail=result.get("error"))
        
        return result
        
    except Exception as e:
        logger.error(f"Error registering user: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{user_id}")
async def get_user(user_id: str):
    """Get user contact information"""
    try:
        user = user_contacts_service.get_user(user_id)
        
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        
        return user
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting user: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/")
async def get_all_users(active_only: bool = True):
    """
    Get all registered users
    
    Query Parameters:
    - active_only: Only return users with notifications enabled (default: true)
    """
    try:
        users = user_contacts_service.get_all_users(active_only=active_only)
        
        return {
            "count": len(users),
            "users": users
        }
        
    except Exception as e:
        logger.error(f"Error getting users: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.put("/{user_id}")
async def update_user(user_id: str, request: UserUpdateRequest):
    """Update user contact information"""
    try:
        user = user_contacts_service.get_user(user_id)
        
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        
        # Merge with existing data
        updated_data = {**user, **request.dict(exclude_unset=True)}
        result = user_contacts_service.register_user(updated_data)
        
        return result
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error updating user: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/{user_id}")
async def delete_user(user_id: str):
    """Delete user contact"""
    try:
        success = user_contacts_service.delete_user(user_id)
        
        if not success:
            raise HTTPException(status_code=404, detail="User not found")
        
        return {
            "success": True,
            "message": "User deleted successfully",
            "user_id": user_id
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting user: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/stats/overview")
async def get_user_stats():
    """Get statistics about registered users"""
    try:
        stats = user_contacts_service.get_stats()
        return stats
        
    except Exception as e:
        logger.error(f"Error getting stats: {e}")
        raise HTTPException(status_code=500, detail=str(e))

