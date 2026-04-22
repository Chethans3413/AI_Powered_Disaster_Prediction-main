"""
User Service for managing user profiles and notification preferences
Uses JSON file storage for simplicity (can be replaced with database)
"""
import json
import os
from typing import Optional, Dict, List
from datetime import datetime
import uuid
import logging

from backend.app.models.user import (
    UserProfile,
    NotificationPreferences,
    UserData,
    UserProfileCreate,
    UserProfileUpdate,
    NotificationPreferencesUpdate
)

logger = logging.getLogger(__name__)


class UserService:
    """Service for managing user data"""
    
    def __init__(self, data_file: str = "users_data.json"):
        """Initialize user service with data file path"""
        self.data_dir = os.path.join(os.path.dirname(__file__), '..', '..', 'data')
        os.makedirs(self.data_dir, exist_ok=True)
        self.data_file = os.path.join(self.data_dir, data_file)
        self._ensure_data_file()
    
    def _ensure_data_file(self):
        """Create data file if it doesn't exist"""
        if not os.path.exists(self.data_file):
            self._save_data({})
            logger.info(f"Created new user data file: {self.data_file}")
    
    def _load_data(self) -> Dict:
        """Load all user data from JSON file"""
        try:
            with open(self.data_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            logger.error(f"Error loading user data: {e}")
            return {}
    
    def _save_data(self, data: Dict):
        """Save all user data to JSON file"""
        try:
            with open(self.data_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, default=str)
            logger.info("User data saved successfully")
        except Exception as e:
            logger.error(f"Error saving user data: {e}")
            raise
    
    def create_user(self, profile_data: UserProfileCreate) -> UserData:
        """Create a new user with profile and default preferences"""
        data = self._load_data()
        
        # Generate unique user ID
        user_id = str(uuid.uuid4())
        
        # Create profile
        profile = UserProfile(
            user_id=user_id,
            name=profile_data.name,
            email=profile_data.email,
            phone=profile_data.phone,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow()
        )
        
        # Create default preferences
        preferences = NotificationPreferences(
            user_id=user_id,
            updated_at=datetime.utcnow()
        )
        
        # Save to data store
        data[user_id] = {
            "profile": profile.dict(),
            "preferences": preferences.dict()
        }
        self._save_data(data)
        
        logger.info(f"Created new user: {user_id} ({profile.email})")
        
        return UserData(profile=profile, preferences=preferences)
    
    def get_user(self, user_id: str) -> Optional[UserData]:
        """Get user by ID"""
        data = self._load_data()
        
        if user_id not in data:
            return None
        
        user_data = data[user_id]
        profile = UserProfile(**user_data["profile"])
        preferences = NotificationPreferences(**user_data["preferences"])
        
        return UserData(profile=profile, preferences=preferences)
    
    def get_user_by_email(self, email: str) -> Optional[UserData]:
        """Get user by email"""
        data = self._load_data()
        
        for user_id, user_data in data.items():
            if user_data["profile"]["email"] == email:
                profile = UserProfile(**user_data["profile"])
                preferences = NotificationPreferences(**user_data["preferences"])
                return UserData(profile=profile, preferences=preferences)
        
        return None
    
    def get_user_by_phone(self, phone: str) -> Optional[UserData]:
        """Get user by phone number"""
        data = self._load_data()
        
        for user_id, user_data in data.items():
            if user_data["profile"]["phone"] == phone:
                profile = UserProfile(**user_data["profile"])
                preferences = NotificationPreferences(**user_data["preferences"])
                return UserData(profile=profile, preferences=preferences)
        
        return None
    
    def update_user_profile(self, user_id: str, profile_update: UserProfileUpdate) -> Optional[UserData]:
        """Update user profile"""
        data = self._load_data()
        
        if user_id not in data:
            return None
        
        # Update profile fields
        profile_data = data[user_id]["profile"]
        update_dict = profile_update.dict(exclude_unset=True)
        
        for key, value in update_dict.items():
            profile_data[key] = value
        
        profile_data["updated_at"] = datetime.utcnow().isoformat()
        
        data[user_id]["profile"] = profile_data
        self._save_data(data)
        
        logger.info(f"Updated user profile: {user_id}")
        
        return self.get_user(user_id)
    
    def update_notification_preferences(
        self,
        user_id: str,
        preferences_update: NotificationPreferencesUpdate
    ) -> Optional[UserData]:
        """Update user notification preferences"""
        data = self._load_data()
        
        if user_id not in data:
            return None
        
        # Update preferences fields
        preferences_data = data[user_id]["preferences"]
        update_dict = preferences_update.dict(exclude_unset=True)
        
        for key, value in update_dict.items():
            preferences_data[key] = value
        
        preferences_data["updated_at"] = datetime.utcnow().isoformat()
        
        data[user_id]["preferences"] = preferences_data
        self._save_data(data)
        
        logger.info(f"Updated notification preferences: {user_id}")
        
        return self.get_user(user_id)
    
    def delete_user(self, user_id: str) -> bool:
        """Delete user"""
        data = self._load_data()
        
        if user_id not in data:
            return False
        
        del data[user_id]
        self._save_data(data)
        
        logger.info(f"Deleted user: {user_id}")
        return True
    
    def get_all_users(self) -> List[UserData]:
        """Get all users"""
        data = self._load_data()
        users = []
        
        for user_id, user_data in data.items():
            try:
                profile = UserProfile(**user_data["profile"])
                preferences = NotificationPreferences(**user_data["preferences"])
                users.append(UserData(profile=profile, preferences=preferences))
            except Exception as e:
                logger.error(f"Error loading user {user_id}: {e}")
                continue
        
        return users
    
    def get_users_with_notifications_enabled(self) -> List[UserData]:
        """Get all users who have notifications enabled"""
        all_users = self.get_all_users()
        return [user for user in all_users if user.preferences.enabled]
    
    def get_users_for_severity(self, severity: str) -> List[UserData]:
        """Get users who should receive notifications for given severity"""
        severity_levels = {"low": 1, "medium": 2, "high": 3, "critical": 4}
        severity_value = severity_levels.get(severity.lower(), 2)
        
        all_users = self.get_users_with_notifications_enabled()
        
        return [
            user for user in all_users
            if severity_value >= severity_levels.get(user.preferences.severity_threshold.lower(), 2)
        ]


# Singleton instance
user_service = UserService()

