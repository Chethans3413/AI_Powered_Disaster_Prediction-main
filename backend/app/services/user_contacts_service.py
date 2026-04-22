"""
User Contacts Service
Manages user contact information for disaster notifications
"""

import os
import json
import logging
from typing import List, Optional, Dict
from datetime import datetime
from pydantic import BaseModel, EmailStr

logger = logging.getLogger(__name__)

# In-memory storage (replace with database in production)
USER_CONTACTS_DB: Dict[str, dict] = {}
USER_CONTACTS_FILE = "user_contacts.json"


class UserContact(BaseModel):
    """User contact information model"""
    user_id: str
    name: str
    email: Optional[EmailStr] = None
    phone: Optional[str] = None
    enable_email: bool = True
    enable_sms: bool = True
    severity_threshold: str = "moderate"  # low, moderate, high, critical
    created_at: str = None
    updated_at: str = None
    last_notified: Optional[str] = None


class UserContactsService:
    """Service for managing user contacts"""
    
    def __init__(self):
        self.load_contacts()
    
    def load_contacts(self):
        """Load contacts from file"""
        try:
            if os.path.exists(USER_CONTACTS_FILE):
                with open(USER_CONTACTS_FILE, 'r') as f:
                    data = json.load(f)
                    USER_CONTACTS_DB.update(data)
                logger.info(f"Loaded {len(USER_CONTACTS_DB)} user contacts")
        except Exception as e:
            logger.error(f"Error loading contacts: {e}")
    
    def save_contacts(self):
        """Save contacts to file"""
        try:
            with open(USER_CONTACTS_FILE, 'w') as f:
                json.dump(USER_CONTACTS_DB, f, indent=2)
            logger.info(f"Saved {len(USER_CONTACTS_DB)} user contacts")
        except Exception as e:
            logger.error(f"Error saving contacts: {e}")
    
    def register_user(self, user_data: dict) -> dict:
        """
        Register or update user contact information
        
        Args:
            user_data: Dictionary with user information
            
        Returns:
            dict: Registration status and user info
        """
        try:
            # Generate user ID from email or phone
            user_id = user_data.get('email', user_data.get('phone', str(datetime.utcnow().timestamp())))
            
            # Check if user exists
            is_new = user_id not in USER_CONTACTS_DB
            
            # Create or update user contact
            contact_data = {
                "user_id": user_id,
                "name": user_data.get('name', 'User'),
                "email": user_data.get('email'),
                "phone": user_data.get('phone'),
                "enable_email": user_data.get('enable_email', True),
                "enable_sms": user_data.get('enable_sms', True),
                "severity_threshold": user_data.get('severity_threshold', 'moderate'),
                "created_at": USER_CONTACTS_DB.get(user_id, {}).get('created_at', datetime.utcnow().isoformat()),
                "updated_at": datetime.utcnow().isoformat(),
                "last_notified": USER_CONTACTS_DB.get(user_id, {}).get('last_notified'),
            }
            
            USER_CONTACTS_DB[user_id] = contact_data
            self.save_contacts()
            
            logger.info(f"{'Registered new' if is_new else 'Updated'} user: {user_id}")
            
            return {
                "success": True,
                "message": f"User {'registered' if is_new else 'updated'} successfully",
                "user_id": user_id,
                "is_new": is_new,
                "contact": contact_data
            }
            
        except Exception as e:
            logger.error(f"Error registering user: {e}")
            return {
                "success": False,
                "error": str(e)
            }
    
    def get_user(self, user_id: str) -> Optional[dict]:
        """Get user contact information"""
        return USER_CONTACTS_DB.get(user_id)
    
    def get_all_users(self, active_only: bool = True) -> List[dict]:
        """
        Get all registered users
        
        Args:
            active_only: Only return users with notifications enabled
            
        Returns:
            List of user contacts
        """
        users = list(USER_CONTACTS_DB.values())
        
        if active_only:
            users = [
                u for u in users 
                if u.get('enable_email') or u.get('enable_sms')
            ]
        
        return users
    
    def get_users_for_alert(self, severity: str) -> List[dict]:
        """
        Get users who should receive an alert based on severity
        
        Args:
            severity: Alert severity (low, moderate, high, critical)
            
        Returns:
            List of users matching the severity threshold
        """
        severity_levels = {"low": 1, "moderate": 2, "high": 3, "critical": 4}
        alert_level = severity_levels.get(severity.lower(), 2)
        
        eligible_users = []
        for user in USER_CONTACTS_DB.values():
            threshold = severity_levels.get(user.get('severity_threshold', 'moderate').lower(), 2)
            
            # Only include if alert severity meets or exceeds user's threshold
            if alert_level >= threshold:
                # Check if user has email or SMS enabled
                if user.get('enable_email') or user.get('enable_sms'):
                    eligible_users.append(user)
        
        logger.info(f"Found {len(eligible_users)} users for {severity} alert")
        return eligible_users
    
    def update_last_notified(self, user_id: str):
        """Update the last notification timestamp for a user"""
        if user_id in USER_CONTACTS_DB:
            USER_CONTACTS_DB[user_id]['last_notified'] = datetime.utcnow().isoformat()
            self.save_contacts()
    
    def delete_user(self, user_id: str) -> bool:
        """Delete user contact"""
        if user_id in USER_CONTACTS_DB:
            del USER_CONTACTS_DB[user_id]
            self.save_contacts()
            logger.info(f"Deleted user: {user_id}")
            return True
        return False
    
    def get_stats(self) -> dict:
        """Get statistics about registered users"""
        total = len(USER_CONTACTS_DB)
        with_email = sum(1 for u in USER_CONTACTS_DB.values() if u.get('email'))
        with_phone = sum(1 for u in USER_CONTACTS_DB.values() if u.get('phone'))
        email_enabled = sum(1 for u in USER_CONTACTS_DB.values() if u.get('enable_email'))
        sms_enabled = sum(1 for u in USER_CONTACTS_DB.values() if u.get('enable_sms'))
        
        return {
            "total_users": total,
            "users_with_email": with_email,
            "users_with_phone": with_phone,
            "email_notifications_enabled": email_enabled,
            "sms_notifications_enabled": sms_enabled,
            "timestamp": datetime.utcnow().isoformat()
        }


# Singleton instance
user_contacts_service = UserContactsService()

