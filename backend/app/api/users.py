"""
User Management API endpoints
Handles user profiles and notification preferences
"""
from fastapi import APIRouter, HTTPException, status
from typing import List
import logging

from backend.app.models.user import (
    UserData,
    UserProfileCreate,
    UserProfileUpdate,
    NotificationPreferencesUpdate
)
from backend.app.services.user_service import user_service

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/users", tags=["users"])


@router.post("/", response_model=UserData, status_code=status.HTTP_201_CREATED)
async def create_user(profile_data: UserProfileCreate):
    """
    Create a new user with profile and default notification preferences
    
    Example:
    ```json
    {
        "name": "John Doe",
        "email": "john@example.com",
        "phone": "+19876543210"
    }
    ```
    """
    try:
        # Check if user already exists
        existing_user = user_service.get_user_by_email(profile_data.email)
        if existing_user:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"User with email {profile_data.email} already exists"
            )
        
        user = user_service.create_user(profile_data)
        logger.info(f"Created user: {user.profile.user_id}")
        return user
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error creating user: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


@router.get("/{user_id}", response_model=UserData)
async def get_user(user_id: str):
    """Get user by ID"""
    user = user_service.get_user(user_id)
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"User {user_id} not found"
        )
    
    return user


@router.get("/email/{email}", response_model=UserData)
async def get_user_by_email(email: str):
    """Get user by email address"""
    user = user_service.get_user_by_email(email)
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"User with email {email} not found"
        )
    
    return user


@router.get("/phone/{phone}", response_model=UserData)
async def get_user_by_phone(phone: str):
    """Get user by phone number"""
    user = user_service.get_user_by_phone(phone)
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"User with phone {phone} not found"
        )
    
    return user


@router.put("/{user_id}/profile", response_model=UserData)
async def update_user_profile(user_id: str, profile_update: UserProfileUpdate):
    """
    Update user profile
    
    Example:
    ```json
    {
        "name": "Jane Doe",
        "email": "jane@example.com"
    }
    ```
    """
    user = user_service.update_user_profile(user_id, profile_update)
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"User {user_id} not found"
        )
    
    logger.info(f"Updated profile for user: {user_id}")
    return user


@router.put("/{user_id}/preferences", response_model=UserData)
async def update_notification_preferences(
    user_id: str,
    preferences_update: NotificationPreferencesUpdate
):
    """
    Update user notification preferences
    
    Example:
    ```json
    {
        "enabled": true,
        "email_alerts": true,
        "sms_alerts": false,
        "severity_threshold": "medium",
        "quiet_hours_enabled": true,
        "quiet_hours_start": "22:00",
        "quiet_hours_end": "07:00"
    }
    ```
    """
    user = user_service.update_notification_preferences(user_id, preferences_update)
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"User {user_id} not found"
        )
    
    logger.info(f"Updated preferences for user: {user_id}")
    return user


@router.delete("/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_user(user_id: str):
    """Delete user"""
    success = user_service.delete_user(user_id)
    
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"User {user_id} not found"
        )
    
    logger.info(f"Deleted user: {user_id}")


@router.get("/", response_model=List[UserData])
async def get_all_users():
    """Get all users (admin only in production)"""
    return user_service.get_all_users()


@router.post("/save-contact", response_model=UserData, status_code=status.HTTP_200_OK)
async def save_contact_info(profile_data: UserProfileCreate):
    """
    Save or update contact information from frontend
    This endpoint is user-friendly for the Settings page
    
    - If user exists (by email), update their info
    - If user doesn't exist, create new user
    """
    try:
        # Check if user already exists
        existing_user = user_service.get_user_by_email(profile_data.email)
        
        if existing_user:
            # Update existing user
            update_data = UserProfileUpdate(
                name=profile_data.name,
                phone=profile_data.phone
            )
            user = user_service.update_user_profile(existing_user.profile.user_id, update_data)
            logger.info(f"Updated existing user: {existing_user.profile.user_id}")
        else:
            # Create new user
            user = user_service.create_user(profile_data)
            logger.info(f"Created new user: {user.profile.user_id}")
        
        return user
        
    except Exception as e:
        logger.error(f"Error saving contact info: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )

